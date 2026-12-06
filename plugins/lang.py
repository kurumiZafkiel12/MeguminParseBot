from pyrogram import Client, filters
from pyrogram.enums import ButtonStyle
from pyrogram.types import CallbackQuery, Message
from pyrogram.types import InlineKeyboardButton as Ikb
from pyrogram.types import InlineKeyboardMarkup as Ikm

from db import get_session
from i18n import LANG_MAP, t_
from plugins.helpers import format_label
from plugins.megumin import voice
from services import UserService


@Client.on_message(filters.command("lang"))
async def select_lang(_: Client, msg: Message) -> None:
    if not msg.from_user:
        return
    await send_language_menu(msg, msg.from_user.id)


async def send_language_menu(msg: Message, user_id: int) -> None:
    async with get_session() as session:
        lang = await UserService(session).get_lang(user_id)

    ikbs = [
        Ikb(
            v,
            callback_data=f"lang|{user_id}|{k}",
            style=ButtonStyle.PRIMARY if k == lang else ButtonStyle.DEFAULT,
        )
        for k, v in LANG_MAP.items()
    ]

    reply_markup = Ikm([ikbs[i : i + 2] for i in range(0, len(ikbs), 2)])
    await msg.reply_text(format_label("选择语言 / Select Language"), reply_markup=reply_markup)


@Client.on_callback_query(filters.regex(r"^lang"))
async def selected_lang(_: Client, cq: CallbackQuery) -> None:
    if not cq.data:
        return
    if not cq.message:
        return

    _key, uid, selected = str(cq.data).split("|", 2)
    if cq.from_user.id != int(uid):
        async with get_session() as session:
            lang = await UserService(session).get_lang(cq.from_user.id)
        await cq.answer(t_[lang]("这不是你的操作"), show_alert=True)
        return

    async with get_session() as session:
        user = await UserService(session).set_lang(cq.from_user.id, selected)

    label = LANG_MAP[selected]
    text = voice(
        user.language_code, f"语言切换完成！接下来用{label}咏唱。", f"語言切換完成！接下來用{label}詠唱。",
        f"Language set to {label}. Now, where were we with that spell?",
    )
    await cq.message.edit(format_label(text))
