import asyncio
import shutil
from functools import partial
from typing import Any

import pillow_heif
from pyrogram import Client, idle
from pyrogram.errors import RPCError
from pyrogram.types import BotCommand, BotCommandScopeChat

from core import bs
from db.engine import close_db
from db.init import init_db
from i18n import ISO639_MAP
from log import logger, setup_logging
from plugins.admin.alert import send_cookie_alert
from plugins.helpers import ADMIN_COMMANDS, COMMANDS
from services import cookie_health, parse_cache
from telegram_http.client import HttpClient
from telegram_http.updates import poll

pillow_heif.register_heif_opener()

setup_logging(debug=bs.debug)
if bs.debug:
    logger.enable("parsehub")


class BotMenus(Client):
    async def set_menu(self) -> None:
        commands = await self.get_bot_commands()
        if len(commands) == len(COMMANDS) and all(c.description in str(COMMANDS.values()) for c in commands):
            logger.debug("菜单无变化, 跳过设置")
            return

        for iso639, bcp47 in ISO639_MAP.items():
            tc = {k: v[bcp47] for k, v in COMMANDS.items()}
            await self.set_bot_commands(
                [BotCommand(command=k, description=v) for k, v in tc.items()],
                language_code=iso639,
            )
            logger.debug(f"{iso639 or '默认'} 菜单已设置: {tc}")
            await asyncio.sleep(0.5)

    async def set_admin_menu(self) -> None:
        """管理员的命令菜单额外带上管理命令"""
        lang = bs.language
        commands = [BotCommand(command=k, description=v[lang]) for k, v in {**COMMANDS, **ADMIN_COMMANDS}.items()]
        expected = [(c.command, c.description) for c in commands]
        for uid in bs.admin_ids:
            scope = BotCommandScopeChat(chat_id=uid)
            try:
                current = await self.get_bot_commands(scope=scope)
                if [(c.command, c.description) for c in current] == expected:
                    continue
                await self.set_bot_commands(commands, scope=scope)
                logger.debug(f"管理员 {uid} 菜单已设置")
            except RPCError as e:
                logger.warning(f"设置管理员 {uid} 菜单失败: {e}")


async def init_services(client: Client) -> None:
    await init_db()
    logger.success("数据库初始化完成")
    parse_cache.start_cleanup()
    cookie_health.set_notifier(partial(send_cookie_alert, client))


async def close_services() -> None:
    await close_db()
    if bs.download_dir.exists() and not bs.debug_skip_cleanup:
        shutil.rmtree(bs.download_dir)


class Bot(BotMenus):
    def __init__(self) -> None:
        self.cfg = bs

        super().__init__(
            self.cfg.bot_session_name,
            api_id=self.cfg.api_id,
            api_hash=self.cfg.api_hash,
            bot_token=self.cfg.bot_token,
            plugins={"root": "plugins"},
            proxy=self.cfg.bot_proxy,
            workdir=self.cfg.sessions_path,
        )

    async def start(self, *args: Any, **kwargs: Any) -> "Bot":
        await init_services(self)
        await super().start(*args, **kwargs)
        await self.set_menu()
        await self.set_admin_menu()
        return self

    async def stop(self, *args: Any, **kwargs: Any) -> Client:
        await super().stop(*args, **kwargs)
        await close_services()
        return self


class HttpBot(BotMenus, HttpClient):
    async def serve(self) -> None:
        try:
            me = await self.get_me()
            await init_services(self)
            self.load_plugins()
            await self.set_menu()
            await self.set_admin_menu()
            logger.success(f"慧慧已连接 Telegram HTTP Bot API: @{me.username}")
            tasks = (asyncio.create_task(poll(self)), asyncio.create_task(idle()))
            try:
                done, _ = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
                for task in done:
                    task.result()
            finally:
                for task in tasks:
                    task.cancel()
                await asyncio.gather(*tasks, return_exceptions=True)
        finally:
            await self.http.aclose()
            await close_services()


async def run_http_bot() -> None:
    await HttpBot(bs.bot_token, bs.bot_proxy).serve()


if __name__ == "__main__":
    if bs.use_mtproto:
        Bot().run()
    else:
        asyncio.run(run_http_bot())
