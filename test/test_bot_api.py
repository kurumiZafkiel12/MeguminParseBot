import asyncio
import json
from contextlib import asynccontextmanager
from types import SimpleNamespace

import httpx
import pytest
from pyrogram import types
from pyrogram.errors import FloodWait, Forbidden

import bot
from core.config import BotSettings
from plugins import filters as bot_filters
from plugins import lang, start
from plugins.megumin import pending_spells
from plugins.parse import guest, inline
from plugins.parse import handlers as parsing
from plugins.parse.sender import MessageSender
from plugins.settings import handlers as settings
from repo.settings import ParseMode, SettingsConfig
from telegram_http.client import BotAPIError, HttpClient
from telegram_http.updates import dispatch_update

BOT = {"id": 12345, "is_bot": True, "first_name": "慧慧", "username": "megumin_test_bot"}
USER = {"id": 42, "is_bot": False, "first_name": "Test"}
CHAT = {"id": 42, "type": "private"}


def message(text: str | None = None, **fields) -> dict:
    return {"message_id": 10, "date": 1, "chat": CHAT, "from": USER, "text": text, **fields}


def ok(result):
    return httpx.Response(200, json={"ok": True, "result": result})


@asynccontextmanager
async def fake_session():
    yield object()


class FakeUserService:
    def __init__(self, session):
        pass

    async def get_lang(self, user_id):
        return "zh-hans"

    async def set_lang(self, user_id, selected):
        assert user_id == USER["id"]
        return SimpleNamespace(language_code=selected)


class FakeSettingsService:
    def __init__(self, session):
        pass

    async def get_config(self, target):
        return SettingsConfig()

    async def get_config_by_user(self, user_id):
        return SettingsConfig()


def test_token_only_settings(tmp_path):
    config = BotSettings(_env_file=None, bot_token="12345:offline-test", data_path=tmp_path, api_id=None, api_hash=None)
    assert not config.use_mtproto
    legacy = BotSettings(
        _env_file=None, bot_token="12345:offline-test", data_path=tmp_path, api_id="1", api_hash="offline-test"
    )
    assert legacy.use_mtproto


def test_http_bot_starts_and_polls_with_token_only(monkeypatch):
    events = []

    async def init(client):
        assert client.me.username == BOT["username"]
        events.append("ready")

    async def poll(client):
        updates = await client.call("getUpdates", timeout=0)
        assert updates == []
        events.append("polled")

    async def idle():
        await asyncio.Future()

    async def close():
        events.append("closed")

    def request(req):
        method = req.url.path.rsplit("/", 1)[-1]
        if method == "getMe":
            return ok(BOT)
        return ok([])

    async def run():
        client = bot.HttpBot("12345:offline-test", transport=httpx.MockTransport(request))
        await client.serve()
        assert client.http.is_closed

    async def menus(self):
        await self.get_bot_commands()

    monkeypatch.setattr(bot, "init_services", init)
    monkeypatch.setattr(bot, "close_services", close)
    monkeypatch.setattr(bot, "poll", poll)
    monkeypatch.setattr(bot, "idle", idle)
    monkeypatch.setattr(bot.HttpBot, "set_menu", menus)
    monkeypatch.setattr(bot.HttpBot, "set_admin_menu", menus)
    asyncio.run(run())
    assert events == ["ready", "polled", "closed"]


def test_http_plugin_dispatch_rich_help_languages_and_settings(monkeypatch):
    for module in (start, lang, settings):
        monkeypatch.setattr(module, "get_session", fake_session)
        monkeypatch.setattr(module, "UserService", FakeUserService)
    monkeypatch.setattr(settings, "SettingsService", FakeSettingsService)
    calls = []

    def request(req):
        method = req.url.path.rsplit("/", 1)[-1]
        data = json.loads(req.content)
        calls.append((method, data))
        if method == "getMe":
            return ok(BOT)
        if method == "answerCallbackQuery":
            return ok(True)
        return ok(message(data.get("text"), rich_message=data.get("rich_message")))

    async def run():
        client = HttpClient("12345:offline-test", transport=httpx.MockTransport(request))
        async with client.http:
            await client.get_me()
            client.load_plugins()
            await dispatch_update(client, {"message": message("/start")})
            await dispatch_update(
                client,
                {
                    "callback_query": {
                        "id": "open-language",
                        "from": USER,
                        "message": message(**{"from": BOT}),
                        "data": "book|language",
                    }
                },
            )
            await dispatch_update(
                client,
                {
                    "callback_query": {
                        "id": "language",
                        "from": USER,
                        "message": message("Languages"),
                        "data": "lang|42|en-us",
                    }
                },
            )
            await dispatch_update(
                client,
                {
                    "callback_query": {
                        "id": "open-settings",
                        "from": USER,
                        "message": message(**{"from": BOT}),
                        "data": "book|settings",
                    }
                },
            )
            await dispatch_update(
                client,
                {
                    "inline_query": {
                        "id": "inline",
                        "from": USER,
                        "offset": "",
                        "chat_type": "sender",
                        "query": "",
                    }
                },
            )

    monkeypatch.setattr(inline, "get_session", fake_session)
    monkeypatch.setattr(inline, "UserService", FakeUserService)
    asyncio.run(run())
    methods = [method for method, _ in calls]
    assert methods == [
        "getMe",
        "sendRichMessage",
        "answerCallbackQuery",
        "sendMessage",
        "editMessageText",
        "answerCallbackQuery",
        "sendRichMessage",
        "answerInlineQuery",
    ]
    assert calls[1][1]["rich_message"]["blocks"][0]["text"]["text"] == "慧慧"
    assert "哼哼" in calls[1][1]["rich_message"]["blocks"][1]["text"]
    assert calls[1][1]["rich_message"]["blocks"][2]["buttons"][0]["callback_data"] == "book|preview"
    assert calls[1][1]["rich_message"]["blocks"][2]["buttons"][0]["style"] == "primary"
    assert calls[1][1]["reply_markup"]["keyboard"] == [[{"text": "慧慧的魔法书"}]]
    language_button = calls[3][1]["reply_markup"]["inline_keyboard"][0][0]
    assert language_button["callback_data"].startswith("lang|42|")
    assert "English" in calls[4][1]["text"]
    assert calls[6][1]["reply_parameters"]["message_id"] == 10
    assert calls[7][1]["results"][0]["type"] == "article"


def test_spellbook_buttons_apply_only_to_next_supported_link(monkeypatch):
    for module in (start, parsing, bot_filters):
        monkeypatch.setattr(module, "get_session", fake_session)
    for module in (start, parsing):
        monkeypatch.setattr(module, "UserService", FakeUserService)
    for module in (parsing, bot_filters):
        monkeypatch.setattr(module, "SettingsService", FakeSettingsService)
    sent = []
    url = "https://www.bilibili.com/video/BV1xx411c7mD"

    def request(req):
        method = req.url.path.rsplit("/", 1)[-1]
        data = json.loads(req.content)
        sent.append((method, data))
        if method == "answerCallbackQuery":
            return ok(True)
        return ok(message(data.get("text"), rich_message=data.get("rich_message")))

    async def run():
        choices = asyncio.Queue()

        async def deliver(req):
            await choices.put((req.mode, req.bypass_cache))

        monkeypatch.setattr(parsing, "_handle_parse_request", deliver)
        client = HttpClient("12345:offline-test", transport=httpx.MockTransport(request))
        async with client.http:
            client.me = types.User(id=BOT["id"], username=BOT["username"])
            client.load_plugins()

            async def click(action, user=USER):
                await dispatch_update(
                    client,
                    {
                        "callback_query": {
                            "id": action,
                            "from": user,
                            "data": f"book|{action}",
                            "message": message(**{"from": BOT}),
                        }
                    },
                )

            async def links(text):
                await dispatch_update(client, {"message": message(text)})

            await pending_spells.pop("42:0:42")
            await click("zip")
            await links("这不是链接")
            assert choices.empty()
            assert "施不了法" in sent[-1][1]["text"]
            await click("cancel:42", user={**USER, "id": 43})
            assert sent[-1][1]["show_alert"]
            await links(url)
            assert await asyncio.wait_for(choices.get(), timeout=2) == (ParseMode.ZIP, False)
            await links(url)
            assert await asyncio.wait_for(choices.get(), timeout=2) == (ParseMode.PREVIEW, False)
            await click("recast")
            await click("cancel:42")
            await links(url)
            assert await asyncio.wait_for(choices.get(), timeout=2) == (ParseMode.PREVIEW, False)
            await click("recast")
            await links(url)
            assert await asyncio.wait_for(choices.get(), timeout=2) == (ParseMode.PREVIEW, True)
            await click("zip")
            await links("魔法书")
            assert sent[-1][0] == "sendRichMessage"
            await links(url)
            assert await asyncio.wait_for(choices.get(), timeout=2) == (ParseMode.PREVIEW, False)

    asyncio.run(run())


def test_http_parse_command_passes_local_file_to_sender(monkeypatch, tmp_path):
    monkeypatch.setattr(parsing, "get_session", fake_session)
    monkeypatch.setattr(parsing, "UserService", FakeUserService)
    monkeypatch.setattr(parsing, "SettingsService", FakeSettingsService)
    file = tmp_path / "media.mp4"
    file.write_bytes(b"fixture")
    sent = []

    def request(req):
        assert req.url.path.endswith("/sendDocument")
        assert b"fixture" in req.content
        assert b'filename="media.mp4"' in req.content
        sent.append(req)
        return ok(message(document={"file_id": "doc-id"}))

    async def run():
        completed = asyncio.Event()

        async def deliver(request):
            assert request.url == "https://www.bilibili.com/video/BV1xx411c7mD"
            await MessageSender(request.cli, request.msg, request.config).document(file)
            completed.set()

        monkeypatch.setattr(parsing, "_handle_parse_request", deliver)
        client = HttpClient("12345:offline-test", transport=httpx.MockTransport(request))
        async with client.http:
            client.me = types.User(id=12345, username=BOT["username"])
            client.load_plugins()
            await dispatch_update(client, {"message": message("/raw https://www.bilibili.com/video/BV1xx411c7mD")})
            await asyncio.wait_for(completed.wait(), timeout=3)

    asyncio.run(run())
    assert len(sent) == 1


def test_http_guest_dispatch_and_inline_upload(monkeypatch, tmp_path):
    monkeypatch.setattr(guest, "get_session", fake_session)
    monkeypatch.setattr(guest, "UserService", FakeUserService)
    monkeypatch.setattr(guest, "SettingsService", FakeSettingsService)
    file = tmp_path / "inline.mp4"
    file.write_bytes(b"example")
    calls = []

    def request(req):
        method = req.url.path.rsplit("/", 1)[-1]
        calls.append(method)
        if method == "sendVideo":
            assert b"example" in req.content
            return ok(message(video={"file_id": "video-id"}))
        data = json.loads(req.content)
        if method == "answerGuestQuery":
            assert data["guest_query_id"] == "guest"
            assert data["result"]["type"] == "article"
        if method == "editMessageMedia":
            assert data["media"]["media"] == "video-id"
            assert data["inline_message_id"] == "inline"
        return ok(True)

    async def run():
        client = HttpClient("12345:offline-test", transport=httpx.MockTransport(request))
        async with client.http:
            client.me = types.User(id=12345, username=BOT["username"])
            client.load_plugins()
            await dispatch_update(
                client,
                {
                    "guest_message": message(
                        "@megumin_test_bot",
                        guest_query_id="guest",
                        entities=[{"type": "mention", "offset": 0, "length": 17}],
                    )
                },
            )
            await client.edit_inline_upload("inline", types.InputMediaVideo(file), USER["id"])

    asyncio.run(run())
    assert calls == ["answerGuestQuery", "sendVideo", "editMessageMedia", "deleteMessages"]


def test_guest_media_without_private_chat_sends_text_fallback(tmp_path):
    local = tmp_path / "guest.mp4"
    local.write_bytes(b"guest video")
    results = []

    def request(req):
        method = req.url.path.rsplit("/", 1)[-1]
        if method == "sendVideo":
            return httpx.Response(403, json={"ok": False, "description": "bot can't initiate conversation"})
        assert method == "answerGuestQuery"
        results.append(json.loads(req.content)["result"]["input_message_content"]["message_text"])
        return ok(True)

    async def run():
        client = HttpClient("12345:offline-test", transport=httpx.MockTransport(request))
        block = types.InputRichBlockVideo(types.InputMediaVideo(local))
        rich = types.InlineQueryResultArticle("Video", types.InputRichMessageContent(types.InputRichMessage([block])))
        fallback = types.InlineQueryResultArticle("Source", types.InputTextMessageContent("Source link"))
        async with client.http:
            await client.answer_guest_result("guest", rich, USER["id"], fallback)

    asyncio.run(run())
    assert results == ["Source link"]


def test_http_errors_redact_token():
    async def run():
        token = "12345:offline-test"

        def request(req):
            method = req.url.path.rsplit("/", 1)[-1]
            if method == "retry":
                return httpx.Response(429, json={"ok": False, "parameters": {"retry_after": 2}})
            if method == "forbidden":
                return httpx.Response(403, json={"ok": False, "description": token})
            return httpx.Response(400, json={"ok": False, "description": token})

        client = HttpClient(token, transport=httpx.MockTransport(request))
        async with client.http:
            with pytest.raises(FloodWait) as exc:
                await client.call("retry")
            assert exc.value.seconds == 2
            with pytest.raises(Forbidden) as exc:
                await client.call("forbidden")
            assert token not in str(exc.value)
            with pytest.raises(BotAPIError, match=r"\[redacted\]"):
                await client.call("invalid")

    asyncio.run(run())
