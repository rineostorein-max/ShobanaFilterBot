"""Run with Python 3.10 and requirements.lock. Never use live credentials."""
import asyncio
import os
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

os.environ.update({
    "API_ID": "123456",
    "API_HASH": "local-test",
    "BOT_TOKEN": "123456:local-test-only",
    "ADMINS": "123456",
    "CHANNELS": "-1001234567890",
    "LOG_CHANNEL": "-1001234567891",
    "DATABASE_URI": "",
    "DATABASE_URL": "mongodb://127.0.0.1:27017/?serverSelectionTimeoutMS=100",
    "KEEP_ALIVE_URL": "",
    "PM_SEARCH_GROUP_LINK": "",
    "PORT": "0",
})
os.environ.pop("FILE_CHANNELS", None)
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from aiohttp.test_utils import TestClient, TestServer
from pyrogram import Client
from pyrogram.enums import ChatType
import bot
import info
from plugins import pm_filter


async def main():
    assert info.DATABASE_URI == os.environ["DATABASE_URL"]
    assert info.KEEP_ALIVE_URL == "" and info.FILE_CHANNELS == []
    app = bot.Bot()
    collected = []
    with patch.object(app, "add_handler", side_effect=lambda h, g: collected.append(h)):
        app.load_plugins()
    assert len(collected) > 10, len(collected)
    assert any(h.callback.__name__ == "give_filter" for h in collected)

    async def idle(*args):
        return None

    with (
        patch.object(bot.db, "get_banned", AsyncMock(return_value=([], []))),
        patch.object(bot.db, "ensure_indexes", AsyncMock()),
        patch.object(bot.Media, "ensure_indexes", AsyncMock()),
        patch.object(bot, "preload_auth_channels", AsyncMock()),
        patch.object(bot, "run_daily_summary", idle),
        patch.object(Client, "start", AsyncMock()),
        patch.object(app, "get_me", AsyncMock(return_value=SimpleNamespace(
            id=123456, username="local_test_bot", first_name="Local test"))),
        patch.object(app, "set_bot_commands", AsyncMock()) as commands,
        patch.object(app, "send_message", AsyncMock()) as send,
        patch.object(app, "kulasthree", idle),
        patch.object(bot.webserver.TCPSite, "start", AsyncMock()),
    ):
        await app.start()
        assert commands.await_count == 1
        assert send.await_count == 2
        assert all(call.kwargs["chat_id"] == info.LOG_CHANNEL for call in send.await_args_list)

    async with TestClient(TestServer(await bot.bot_run())) as client:
        result = await client.get("/")
        assert result.status == 200
    private = SimpleNamespace(chat=SimpleNamespace(type=ChatType.PRIVATE), text="sample", reply_text=AsyncMock())
    await pm_filter.give_filter(app, private)
    private.reply_text.assert_awaited_once()
    group = SimpleNamespace(chat=SimpleNamespace(type=ChatType.SUPERGROUP), text="sample")
    with (
        patch.object(pm_filter, "manual_filters", AsyncMock(return_value=False)),
        patch.object(pm_filter, "auto_filter", AsyncMock()) as search,
    ):
        await pm_filter.give_filter(app, group)
        search.assert_awaited_once_with(app, group)
    print(f"PASS: {len(collected)} handlers, mocked startup, HTTP 200, private/group routing.")


asyncio.run(main())
