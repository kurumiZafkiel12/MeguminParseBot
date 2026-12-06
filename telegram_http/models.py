from datetime import UTC, datetime
from types import SimpleNamespace
from typing import Any

from pyrogram import Client, enums, types

ENTITY_TYPES = {item.name.lower(): item for item in enums.MessageEntityType}


def user(data: dict | None, bot_id: int) -> types.User | None:
    if not data:
        return None
    return types.User(
        id=data["id"],
        is_self=data["id"] == bot_id,
        is_bot=data.get("is_bot"),
        first_name=data.get("first_name"),
        last_name=data.get("last_name"),
        username=data.get("username"),
        language_code=data.get("language_code"),
        supports_guest_queries=data.get("supports_guest_queries"),
    )


def chat(data: dict | None) -> types.Chat | None:
    if not data:
        return None
    return types.Chat(
        id=data["id"],
        type=enums.ChatType(data["type"]),
        is_forum=data.get("is_forum"),
        title=data.get("title"),
        username=data.get("username"),
        linked_chat_id=data.get("linked_chat_id"),
    )


def entities(data: list[dict] | None, bot_id: int) -> list[types.MessageEntity]:
    result = []
    for item in data or []:
        name = item["type"]
        kind = ENTITY_TYPES.get("blockquote" if name == "expandable_blockquote" else name)
        if kind is not None:
            result.append(
                types.MessageEntity(
                    type=kind,
                    offset=item["offset"],
                    length=item["length"],
                    url=item.get("url"),
                    user=user(item.get("user"), bot_id),
                    language=item.get("language"),
                    custom_emoji_id=item.get("custom_emoji_id"),
                    expandable=name == "expandable_blockquote",
                )
            )
    return result


def _origin(data: dict | None, bot_id: int) -> types.MessageOrigin | None:
    if data and data["type"] == "user":
        return types.MessageOriginUser(sender_user=user(data.get("sender_user"), bot_id))
    if data and data["type"] == "channel":
        return types.MessageOriginChannel(chat=chat(data.get("chat")), message_id=data.get("message_id"))
    return None


def _file(data: dict | list | None) -> Any:
    if isinstance(data, list):
        data = data[-1] if data else None
    if not data:
        return None
    return SimpleNamespace(
        file_id=data["file_id"],
        file_size=data.get("file_size"),
        file_name=data.get("file_name"),
        video_cover=_file(data.get("cover")),
    )


def _received_block(data: dict) -> SimpleNamespace:
    return SimpleNamespace(
        blocks=[_received_block(item) for item in data.get("blocks", [])],
        **{key: _file(data.get(key)) for key in ("photo", "video", "document", "animation")},
    )


def message(data: dict, client: Client, bot_id: int) -> types.Message:
    reply = data.get("reply_to_message")
    rich = data.get("rich_message")
    sender = user(data.get("from"), bot_id)
    parsed = types.Message(
        client=client,
        id=data["message_id"],
        from_user=sender,
        chat=chat(data.get("chat")),
        sender_chat=chat(data.get("sender_chat")),
        date=datetime.fromtimestamp(data["date"], UTC) if data.get("date") else None,
        text=data.get("text"),
        caption=data.get("caption"),
        entities=entities(data.get("entities"), bot_id),
        caption_entities=entities(data.get("caption_entities"), bot_id),
        via_bot=user(data.get("via_bot"), bot_id),
        outgoing=bool(sender and sender.is_self),
        guest_query_id=data.get("guest_query_id"),
        automatic_forward=data.get("is_automatic_forward"),
        forward_origin=_origin(data.get("forward_origin"), bot_id),
        message_thread_id=data.get("message_thread_id"),
        topic_message=data.get("is_topic_message"),
        reply_to_message=message(reply, client, bot_id) if reply else None,
        reply_to_message_id=reply["message_id"] if reply else None,
        rich_message=SimpleNamespace(blocks=[_received_block(item) for item in rich.get("blocks", [])])
        if rich
        else None,
        photo=_file(data.get("photo")),
        video=_file(data.get("video")),
        animation=_file(data.get("animation")),
        audio=_file(data.get("audio")),
        document=_file(data.get("document")),
    )
    return parsed
