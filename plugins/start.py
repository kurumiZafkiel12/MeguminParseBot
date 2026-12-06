from pyrogram import Client, filters
from pyrogram.enums import ChatType
from pyrogram.types import (
    CallbackQuery,
    InputRichBlockButtons,
    InputRichBlockParagraph,
    InputRichMessage,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
)

from core import bs
from db import get_session
from plugins.admin.handlers import send_admin_panel
from plugins.helpers import _r, book_button, build_help_rich_message, build_platforms_rich_message
from plugins.lang import send_language_menu
from plugins.megumin import BOOK_LABELS, BOOK_TEXT, SPELLS, mode_label, pending_spells, spell_key, voice
from plugins.settings.handlers import cfg_command
from services import UserService


@Client.on_message(filters.command(["start", "help"]) | filters.regex(BOOK_TEXT))
async def start(cli: Client, msg: Message) -> None:
    if not msg.from_user or msg.chat is None or msg.chat.id is None:
        return

    user_id = msg.from_user.id
    async with get_session() as session:
        lang = await UserService(session).get_lang(user_id)

    await pending_spells.pop(spell_key(msg, user_id))
    private = msg.chat.type == ChatType.PRIVATE
    keyboard = None
    if private:
        label = voice(lang, *BOOK_LABELS)
        keyboard = ReplyKeyboardMarkup([[KeyboardButton(label)]], is_persistent=True, resize_keyboard=True)

    await cli.send_rich_message(
        chat_id=msg.chat.id,
        message_thread_id=msg.message_thread_id,
        rich_message=build_help_rich_message(lang, can_admin=private and user_id in bs.admin_ids),
        reply_markup=keyboard,
    )


@Client.on_callback_query(filters.regex(r"^book\|"))
async def book_action(cli: Client, cq: CallbackQuery) -> None:
    msg = cq.message
    if not cq.data or not msg or not msg.chat or msg.chat.id is None:
        await cq.answer()
        return

    action = str(cq.data).removeprefix("book|")
    user_id = cq.from_user.id
    can_admin = msg.chat.type == ChatType.PRIVATE and user_id in bs.admin_ids
    if action == "admin" and not can_admin:
        await cq.answer("仅管理员可用 / Admin only", show_alert=True)
        return
    if action.startswith("cancel:") and action != f"cancel:{user_id}":
        await cq.answer("这是别人的咏唱 / This spell belongs to someone else", show_alert=True)
        return
    await cq.answer()

    if action == "settings":
        await cfg_command(cli, msg, legacy=False, user_id=user_id)
        return
    if action == "language":
        await send_language_menu(msg, user_id)
        return
    if action == "admin":
        await send_admin_panel(msg, user_id)
        return

    async with get_session() as session:
        lang = await UserService(session).get_lang(user_id)

    key = spell_key(msg, user_id)
    if action == "platforms":
        await msg.edit_text(rich_message=build_platforms_rich_message(lang))
    elif action == "home" or action.startswith("cancel:"):
        await pending_spells.pop(key)
        await msg.edit_text(rich_message=build_help_rich_message(lang, can_admin=can_admin))
    elif (spell := SPELLS.get(action)) is not None:
        label = mode_label(spell.mode, lang)
        if spell.bypass_cache:
            label = voice(lang, "重新解析", "重新解析", "Parse again")
        prompt = voice(
            lang,
            f"已选「{label}」。咏唱准备完毕，把分享链接交给我！",
            f"已選「{label}」。詠唱準備完畢，把分享連結交給我！",
            f"{label} is ready. Just hand over the link and leave the casting to me!",
        )
        await pending_spells.set(key, spell)
        await msg.reply_rich(
            rich_message=InputRichMessage(
                blocks=[
                    InputRichBlockParagraph(_r(prompt)),
                    InputRichBlockButtons([book_button(voice(lang, "取消", "取消", "Cancel"), f"cancel:{user_id}")]),
                ]
            )
        )
