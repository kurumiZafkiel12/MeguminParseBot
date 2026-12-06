import asyncio

from pyrogram import ContinuePropagation, StopPropagation, enums, handlers, types
from pyrogram.errors import FloodWait

from log import logger

from . import models
from .client import BotAPIError, HttpClient

UPDATE_HANDLERS = {
    "message": handlers.MessageHandler,
    "channel_post": handlers.MessageHandler,
    "inline_query": handlers.InlineQueryHandler,
    "chosen_inline_result": handlers.ChosenInlineResultHandler,
    "callback_query": handlers.CallbackQueryHandler,
    "guest_message": handlers.GuestMessageHandler,
}


def parse_update(client: HttpClient, name: str, data: dict):
    if name in {"message", "channel_post", "guest_message"}:
        return client.message(data)
    sender = models.user(data["from"], client.bot_id)
    if name == "inline_query":
        chat_type = data.get("chat_type")
        return types.InlineQuery(
            client=client,
            id=data["id"],
            from_user=sender,
            query=data["query"],
            offset=data["offset"],
            chat_type=enums.ChatType(chat_type) if chat_type and chat_type != "sender" else enums.ChatType.PRIVATE,
        )
    if name == "chosen_inline_result":
        return types.ChosenInlineResult(
            client=client,
            result_id=data["result_id"],
            from_user=sender,
            query=data["query"],
            inline_message_id=data.get("inline_message_id"),
        )
    return types.CallbackQuery(
        client=client,
        id=data["id"],
        from_user=sender,
        chat_instance=data.get("chat_instance"),
        message=client.message(data["message"]) if data.get("message") else None,
        inline_message_id=data.get("inline_message_id"),
        data=data.get("data"),
    )


async def dispatch_update(client: HttpClient, packet: dict) -> None:
    for name, handler_class in UPDATE_HANDLERS.items():
        if name not in packet:
            continue
        update = parse_update(client, name, packet[name])
        for group in client.dispatcher.groups.values():
            for handler in group:
                if not isinstance(handler, handler_class):
                    continue
                try:
                    if handler.filters and not await handler.check(client, update):
                        continue
                    await handler.callback(client, update)
                except ContinuePropagation:
                    continue
                except StopPropagation:
                    return
                break
        return


async def _worker(client: HttpClient, queue: asyncio.Queue) -> None:
    while True:
        update = await queue.get()
        try:
            await dispatch_update(client, update)
        except Exception as exc:
            logger.opt(exception=exc).error(f"Telegram Bot API 更新处理失败，update_id={update.get('update_id')}")
        finally:
            queue.task_done()


async def poll(client: HttpClient) -> None:
    queue = asyncio.Queue(maxsize=64)
    workers = [asyncio.create_task(_worker(client, queue)) for _ in range(4)]
    offset = None
    try:
        while True:
            try:
                updates = await client.call(
                    "getUpdates", offset=offset, timeout=30, allowed_updates=list(UPDATE_HANDLERS)
                )
            except FloodWait as exc:
                await asyncio.sleep(exc.seconds or 1)
                continue
            except (BotAPIError, ConnectionError) as exc:
                if isinstance(exc, BotAPIError) and exc.code < 500:
                    raise
                logger.warning(f"Telegram 轮询暂时失败，5 秒后重试: {exc}")
                await asyncio.sleep(5)
                continue
            for update in updates:
                await queue.put(update)
                offset = update["update_id"] + 1
    finally:
        for worker in workers:
            worker.cancel()
        await asyncio.gather(*workers, return_exceptions=True)
