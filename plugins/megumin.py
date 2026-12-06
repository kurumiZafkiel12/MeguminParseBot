import re
from dataclasses import dataclass

from pyrogram.types import Message

from repo.settings import ParseMode
from services.cache import TTLCache

BOOK_LABELS = ("慧慧的魔法书", "慧慧的魔法書", "Megumin's spellbook")
BOOK_TRIGGERS = (*BOOK_LABELS, "魔法书", "魔法書", "spellbook")
BOOK_TEXT = re.compile("^(?:" + "|".join(map(re.escape, BOOK_TRIGGERS)) + ")$", re.IGNORECASE)


def voice(lang: str | None, chinese: str, traditional: str, english: str) -> str:
    if lang == "zh-hant":
        return traditional
    return chinese if lang in (None, "zh-hans") else english


MODE_LABELS = {
    ParseMode.PREVIEW: ("预览", "預覽", "Preview"),
    ParseMode.RAW: ("原文件", "原始檔案", "Original file"),
    ParseMode.ZIP: ("打包", "打包", "ZIP archive"),
}


def mode_label(mode: ParseMode, lang: str) -> str:
    return voice(lang, *MODE_LABELS[mode])


@dataclass(frozen=True, slots=True)
class Spell:
    mode: ParseMode
    bypass_cache: bool = False


SPELLS = {mode.value: Spell(mode) for mode in ParseMode} | {"recast": Spell(ParseMode.PREVIEW, bypass_cache=True)}
pending_spells = TTLCache(ttl=300, maxsize=1000)


def spell_key(message: Message, user_id: int) -> str:
    return f"{message.chat.id if message.chat else 0}:{message.message_thread_id or 0}:{user_id}"
