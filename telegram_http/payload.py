import re
from enum import Enum
from io import IOBase
from pathlib import Path
from typing import Any

from pyrogram import types

BLOCK_NAMES = {
    "SectionHeading": "heading",
    "Preformatted": "pre",
    "BlockQuotation": "blockquote",
    "ExpandableBlockQuotation": "expandable_blockquote",
    "PullQuotation": "pullquote",
}
FIELD_NAMES = {
    "thumb": "thumbnail",
    "thumb_url": "thumbnail_url",
    "thumb_width": "thumbnail_width",
    "thumb_height": "thumbnail_height",
    "thumb_mime_type": "thumbnail_mime_type",
    "video_cover": "cover",
    "video_start_timestamp": "start_timestamp",
    "force_document": "disable_content_type_detection",
}
UPLOAD_FIELDS = {"media", "animation", "audio", "cover", "document", "photo", "thumbnail", "video"}


def object_fields(value: Any) -> dict:
    return {key: item for key, item in vars(value).items() if not key.startswith("_") and item is not None}


def local_file(value: Any) -> Path | IOBase | None:
    if isinstance(value, IOBase):
        return value
    if isinstance(value, Path):
        return value
    if isinstance(value, str) and "://" not in value and len(value) < 1024:
        path = Path(value)
        try:
            if path.is_file():
                return path
        except OSError:
            return None
    return None


def serialize(value: Any, files: dict[str, Path | IOBase], field: str = "") -> Any:
    if field in UPLOAD_FIELDS and (upload := local_file(value)) is not None:
        name = f"file{len(files)}"
        files[name] = upload
        return f"attach://{name}"

    if isinstance(value, Enum):
        return value.name.lower()
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    if isinstance(value, bytes):
        return value.decode("utf-8")
    if isinstance(value, (list, tuple)):
        return [serialize(item, files) for item in value]

    fields = value if isinstance(value, dict) else object_fields(value)
    button_types = (types.KeyboardButton, types.InlineKeyboardButton, types.RichMessageButton)
    if isinstance(value, button_types) and value.style.name == "DEFAULT":
        fields.pop("style", None)
    if isinstance(value, types.InlineKeyboardMarkup) and value.force_reply:
        return {"force_reply": True, "selective": True}
    if isinstance(value, types.InputMedia):
        for unsupported in ("file_name", "no_sound"):
            fields.pop(unsupported, None)

    data = {}
    for key, item in fields.items():
        if item is None:
            continue
        name = FIELD_NAMES.get(key, key)
        data[name] = serialize(item, files, name)

    class_name = type(value).__name__
    if isinstance(value, types.InputRichBlock) and not isinstance(value, types.InputRichBlockListItem):
        name = class_name.removeprefix("InputRichBlock")
        data["type"] = BLOCK_NAMES.get(name, re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower())
        if isinstance(value, (types.InputRichBlockBlockQuotation, types.InputRichBlockExpandableBlockQuotation)):
            data["blocks"] = [{"type": "paragraph", "text": data.pop("text")}]
    if isinstance(value, types.RichText):
        name = class_name.removeprefix("RichText")
        data["type"] = re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()
    if isinstance(value, types.InputMedia):
        data["type"] = class_name.removeprefix("InputMedia").lower()
    if isinstance(value, types.InlineQueryResultAnimation):
        data["type"] = "gif"
        for name in ("url", "width", "height", "duration"):
            if f"animation_{name}" in data:
                data[f"gif_{name}"] = data.pop(f"animation_{name}")
        data.pop("description", None)
    if isinstance(value, types.InlineQueryResultCachedAnimation):
        data["type"] = "gif"
        data["gif_file_id"] = data.pop("animation_file_id")
    if isinstance(value, types.InlineQueryResultCachedAudio):
        data.pop("title", None)
    return data


def api_entities(raw_entities: list) -> list[dict]:
    result = []
    for entity in raw_entities:
        name = type(entity).__name__.removeprefix("MessageEntity")
        if name in {"Unknown", "MentionName"}:
            continue
        kind = {"TextUrl": "text_link", "BankCard": "bank_card", "Phone": "phone_number"}.get(
            name, re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()
        )
        if name.lower() == "blockquote":
            kind = "expandable_blockquote" if getattr(entity, "collapsed", False) else "blockquote"
        data = {"type": kind, "offset": entity.offset, "length": entity.length}
        for name in ("url", "language"):
            if (value := getattr(entity, name, None)) is not None:
                data[name] = value
        if kind == "custom_emoji":
            data["custom_emoji_id"] = str(entity.document_id)
        result.append(data)
    return result
