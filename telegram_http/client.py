import json
import re
from contextlib import ExitStack
from copy import deepcopy
from io import BytesIO, IOBase
from pathlib import Path
from typing import Any

import httpx
from pyrogram import Client, enums, types
from pyrogram.errors import FloodWait, Forbidden, MessageNotModified, RPCError, Unauthorized, WebpageCurlFailed

from . import models
from .payload import api_entities, local_file, object_fields, serialize

UPLOAD_LIMIT = 50_000_000


class BotAPIError(RPCError):
    def __init__(self, code: int, message: str):
        self.code = code
        Exception.__init__(self, message)


class HttpClient(Client):
    """Feed Bot API messages to the existing handlers and send their responses over HTTPS."""

    def __init__(self, token: str, proxy: str | None = None, **http_options: Any):
        if not re.fullmatch(r"[0-9]+:[A-Za-z0-9_-]+", token):
            raise ValueError("请将 BotFather 提供的完整 Bot Token 设为 BOT_TOKEN")
        super().__init__("bot-api", in_memory=True, plugins={"root": "plugins"}, no_updates=True)
        self._token = token
        self.bot_id = int(token.split(":", 1)[0])
        self.http = httpx.AsyncClient(
            base_url="https://api.telegram.org",
            proxy=proxy,
            timeout=httpx.Timeout(180, connect=15, pool=30),
            **http_options,
        )

    async def call(self, method: str, **fields: Any) -> Any:
        files: dict[str, Path | IOBase] = {}
        data = serialize(fields, files)
        try:
            with ExitStack() as stack:
                if files:
                    attachments = {}
                    for name, item in files.items():
                        if isinstance(item, Path):
                            if item.stat().st_size > UPLOAD_LIMIT:
                                raise BotAPIError(413, "Telegram Bot API 单个文件上传上限为 50 MB")
                            handle = stack.enter_context(item.open("rb"))
                            filename = item.name
                        else:
                            handle = item
                            handle.seek(0)
                            filename = getattr(item, "name", "attachment")
                        attachments[name] = (Path(filename).name, handle)
                    multipart = {
                        name: value if isinstance(value, str) else json.dumps(value) for name, value in data.items()
                    }
                    response = await self.http.post(f"/bot{self._token}/{method}", data=multipart, files=attachments)
                else:
                    response = await self.http.post(f"/bot{self._token}/{method}", json=data)
        except (httpx.HTTPError, httpx.InvalidURL) as exc:
            raise ConnectionError(f"Telegram Bot API {method}: {type(exc).__name__}") from None

        try:
            payload = response.json()
        except ValueError:
            raise BotAPIError(response.status_code, f"Telegram Bot API {method}: HTTP {response.status_code}") from None
        if payload.get("ok"):
            return payload["result"]
        code = payload.get("error_code", response.status_code)
        description = payload.get("description", f"HTTP {code}").replace(self._token, "[redacted]")
        if retry := payload.get("parameters", {}).get("retry_after"):
            raise FloodWait(retry)
        if code == 401:
            raise Unauthorized(description)
        if code == 403:
            raise Forbidden(description)
        if "message is not modified" in description.lower():
            raise MessageNotModified(description)
        if method == "sendVideo" and fields.get("video_cover") and code == 400 and "http url" in description.lower():
            raise WebpageCurlFailed(description)
        raise BotAPIError(code, description)

    def message(self, data: dict) -> types.Message:
        return models.message(data, self, self.bot_id)

    async def get_me(self, **_: Any) -> types.User:
        if self.me is None:
            self.me = models.user(await self.call("getMe"), self.bot_id)
        return self.me

    async def get_chat(self, chat_id: int | str, **_: Any) -> types.Chat:
        return models.chat(await self.call("getChat", chat_id=chat_id))

    async def get_chat_member(self, chat_id: int | str, user_id: int | str, **_: Any) -> types.ChatMember:
        result = await self.call("getChatMember", chat_id=chat_id, user_id=self.bot_id if user_id == "me" else user_id)
        status = {"creator": "owner", "kicked": "banned"}.get(result["status"], result["status"])
        privileges = None
        if status in {"owner", "administrator"}:
            privileges = types.ChatAdministratorRights(
                can_delete_messages=status == "owner" or bool(result.get("can_delete_messages")),
            )
        return types.ChatMember(
            status=enums.ChatMemberStatus(status), user=models.user(result["user"], self.bot_id), privileges=privileges
        )

    @staticmethod
    def _command_scope(scope: types.BotCommandScope | None) -> dict | None:
        if isinstance(scope, types.BotCommandScopeChat):
            return {"type": "chat", "chat_id": scope.chat_id}
        return None

    async def get_bot_commands(self, scope=None, language_code=None) -> list[types.BotCommand]:
        result = await self.call("getMyCommands", scope=self._command_scope(scope), language_code=language_code or None)
        return [types.BotCommand(**command) for command in result]

    async def set_bot_commands(self, commands, scope=None, language_code=None) -> bool:
        return await self.call(
            "setMyCommands", commands=commands, scope=self._command_scope(scope), language_code=language_code or None
        )

    async def _format(self, text: str | None, mode=None, entities=None) -> tuple[str, list]:
        if not text or entities:
            return text or "", entities or []
        parsed = await self.parser.parse(text, mode=mode)
        return parsed["message"], api_entities(parsed.get("entities") or [])

    @staticmethod
    def _options(fields: dict) -> dict:
        fields = dict(fields)
        if fields.pop("quote", None) is False:
            fields.pop("reply_parameters", None)
        if reply_id := fields.pop("reply_to_message_id", None):
            fields.setdefault("reply_parameters", {"message_id": reply_id})
        if (thread := fields.pop("message_thread_id", None)) and thread != 1:
            fields["message_thread_id"] = thread
        if effect := fields.pop("effect_id", None):
            fields["message_effect_id"] = str(effect)
        for key in ("disable_web_page_preview", "revoke", "file_name", "progress", "progress_args", "schedule_date"):
            fields.pop(key, None)
        return fields

    async def _text_fields(self, text: str | None, fields: dict) -> dict:
        data = self._options(fields)
        text, entities = await self._format(text, data.pop("parse_mode", None), data.pop("entities", None))
        return {**data, "text": text, "entities": entities or None}

    async def send_message(self, chat_id, text, **fields) -> types.Message:
        return self.message(await self.call("sendMessage", chat_id=chat_id, **await self._text_fields(text, fields)))

    async def send_rich_message(self, chat_id, rich_message, **fields) -> types.Message:
        return self.message(
            await self.call("sendRichMessage", chat_id=chat_id, rich_message=rich_message, **self._options(fields))
        )

    async def _edit_text(self, chat: dict, text=None, rich_message=None, **fields) -> types.Message | bool:
        if rich_message is not None:
            data = {"rich_message": rich_message, **self._options(fields)}
        else:
            data = await self._text_fields(text, fields)
        result = await self.call("editMessageText", **chat, **data)
        return self.message(result) if isinstance(result, dict) else result

    async def edit_message_text(self, chat_id, message_id, text=None, **fields):
        return await self._edit_text({"chat_id": chat_id, "message_id": message_id}, text, **fields)

    async def edit_inline_text(self, inline_message_id, text=None, **fields):
        return await self._edit_text({"inline_message_id": inline_message_id}, text, **fields)

    async def edit_inline_caption(self, inline_message_id: str, text: str, **fields):
        fields.pop("link_preview_options", None)
        return await self.call(
            "editMessageCaption",
            inline_message_id=inline_message_id,
            **await self._media_fields({"caption": text, **fields}),
        )

    async def send_chat_action(self, chat_id, action, **fields):
        return await self.call("sendChatAction", chat_id=chat_id, action=action, **self._options(fields))

    async def delete_messages(self, chat_id, message_ids, **fields):
        if isinstance(message_ids, int):
            return await self.call("deleteMessage", chat_id=chat_id, message_id=message_ids)
        return await self.call("deleteMessages", chat_id=chat_id, message_ids=message_ids)

    async def answer_callback_query(self, callback_query_id, text=None, show_alert=False, url=None, cache_time=0):
        return await self.call(
            "answerCallbackQuery",
            callback_query_id=callback_query_id,
            text=text,
            show_alert=show_alert,
            url=url,
            cache_time=cache_time,
        )

    async def download_media(self, message, in_memory=False, **fields):
        file = message.document if isinstance(message, types.Message) else message
        remote = await self.call("getFile", file_id=file.file_id)
        try:
            response = await self.http.get(f"/file/bot{self._token}/{remote['file_path']}")
        except (httpx.HTTPError, httpx.InvalidURL) as exc:
            raise ConnectionError(f"Telegram getFile: {type(exc).__name__}") from None
        if response.is_error:
            raise BotAPIError(response.status_code, f"Telegram file download: HTTP {response.status_code}")
        return BytesIO(response.content)

    async def _media_fields(self, fields: dict) -> dict:
        fields = self._options(fields)
        caption, entities = await self._format(
            fields.pop("caption", ""), fields.pop("parse_mode", None), fields.pop("caption_entities", None)
        )
        return {**fields, "caption": caption or None, "caption_entities": entities or None}

    async def _send_media(self, kind, chat_id, media, **fields) -> types.Message:
        data = await self._media_fields(fields)
        return self.message(await self.call(f"send{kind.title()}", chat_id=chat_id, **{kind: media}, **data))

    async def send_photo(self, chat_id, photo, **fields):
        return await self._send_media("photo", chat_id, photo, **fields)

    async def send_document(self, chat_id, document, **fields):
        return await self._send_media("document", chat_id, document, **fields)

    async def send_video(self, chat_id, video, **fields):
        return await self._send_media("video", chat_id, video, **fields)

    async def send_audio(self, chat_id, audio, **fields):
        return await self._send_media("audio", chat_id, audio, **fields)

    async def send_animation(self, chat_id, animation, **fields):
        return await self._send_media("animation", chat_id, animation, **fields)

    async def send_live_photo(self, chat_id, photo, video, **fields):
        data = await self._media_fields(fields)
        return self.message(await self.call("sendLivePhoto", chat_id=chat_id, photo=photo, video=video, **data))

    async def _input_media(self, media: types.InputMedia) -> dict:
        data = await self._media_fields(object_fields(media))
        data.pop("no_sound", None)
        data["type"] = type(media).__name__.removeprefix("InputMedia").lower()
        return data

    async def send_media_group(self, chat_id, media, **fields):
        group = [await self._input_media(item) for item in media]
        results = await self.call("sendMediaGroup", chat_id=chat_id, media=group, **self._options(fields))
        return [self.message(item) for item in results]

    async def _inline_result(self, result: types.InlineQueryResult) -> dict:
        files: dict = {}
        data = serialize(result, files)
        if files:
            raise BotAPIError(400, "Telegram 要求先上传内联消息中的本地文件")
        if isinstance(result, types.InlineQueryResultArticle):
            data["title"] = data.get("title") or "-"
        if isinstance(result, types.InlineQueryResultPhoto):
            data["thumbnail_url"] = data.get("thumbnail_url") or data["photo_url"]
        if isinstance(result, types.InlineQueryResultAnimation):
            data["thumbnail_url"] = data.get("thumbnail_url") or data["gif_url"]
        if caption := getattr(result, "caption", None):
            data["caption"], data["caption_entities"] = await self._format(
                caption, result.parse_mode, result.caption_entities
            )
            data.pop("parse_mode", None)
        if isinstance(content := result.input_message_content, types.InputTextMessageContent):
            message_content = data["input_message_content"]
            message_content["message_text"], message_content["entities"] = await self._format(
                content.message_text, content.parse_mode, content.entities
            )
            message_content.pop("parse_mode", None)
            message_content.pop("disable_web_page_preview", None)
        return data

    async def answer_inline_query(
        self, inline_query_id, results, cache_time=300, is_personal=False, next_offset=None, **fields
    ):
        data = [await self._inline_result(result) for result in results]
        return await self.call(
            "answerInlineQuery",
            inline_query_id=inline_query_id,
            results=data,
            cache_time=cache_time,
            is_personal=is_personal,
            next_offset=next_offset,
        )

    async def _stage_media(self, media: types.InputMedia, owner_id: int, staged: list[int]) -> types.InputMedia:
        if local_file(media.media) is None:
            return media
        kind = type(media).__name__.removeprefix("InputMedia").lower()
        options = object_fields(media)
        options.pop("media")
        options.pop("no_sound", None)
        sent = await self._send_media(kind, owner_id, media.media, disable_notification=True, **options)
        staged.append(sent.id)
        file = getattr(sent, kind)
        if file is None:
            raise BotAPIError(400, "Telegram 未返回可复用的文件 ID")
        options.pop("thumb", None)
        options.pop("video_cover", None)
        return type(media)(file.file_id, **options)

    async def _clear_staged(self, owner_id: int, staged: list[int]) -> None:
        if staged:
            try:
                await self.delete_messages(owner_id, staged)
            except (RPCError, ConnectionError):
                pass

    async def edit_inline_upload(self, inline_message_id: str, media: types.InputMedia, owner_id: int):
        staged: list[int] = []
        try:
            try:
                media = await self._stage_media(media, owner_id, staged)
            except Forbidden:
                raise BotAPIError(403, "请先私聊慧慧发送 /start，再重新选择内联结果") from None
            return await self.call(
                "editMessageMedia", inline_message_id=inline_message_id, media=await self._input_media(media)
            )
        finally:
            await self._clear_staged(owner_id, staged)

    async def answer_guest_result(
        self, query_id: str, result: types.InlineQueryResult, owner_id: int, fallback: types.InlineQueryResult | None
    ):
        staged: list[int] = []
        try:
            try:
                if isinstance(result.input_message_content, types.InputRichMessageContent):
                    result = deepcopy(result)
                    await self._stage_rich_blocks(result.input_message_content.rich_message.blocks, owner_id, staged)
                data = await self._inline_result(result)
            except (RPCError, ConnectionError):
                if fallback is None:
                    raise
                data = await self._inline_result(fallback)
            return await self.call("answerGuestQuery", guest_query_id=query_id, result=data)
        finally:
            await self._clear_staged(owner_id, staged)

    async def _stage_rich_blocks(self, blocks: list | None, owner_id: int, staged: list[int]) -> None:
        for block in blocks or []:
            for name in ("photo", "video", "audio", "document", "animation"):
                if isinstance(media := getattr(block, name, None), types.InputMedia):
                    setattr(block, name, await self._stage_media(media, owner_id, staged))
            await self._stage_rich_blocks(getattr(block, "blocks", None), owner_id, staged)
