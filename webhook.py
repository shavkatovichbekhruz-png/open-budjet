import asyncio
import os
import re
from secrets import compare_digest

from aiohttp import web
from aiogram.types import Update
from aiogram.webhook.aiohttp_server import setup_application
from psycopg import AsyncConnection

from bot import bot, dp
from database import init_db


WEBHOOK_PATH = "/telegram/webhook"


async def health(request: web.Request) -> web.Response:
    return web.Response(text="ok")


def make_app() -> web.Application:
    public_url = os.environ["RENDER_EXTERNAL_URL"].rstrip("/")
    secret = os.environ["WEBHOOK_SECRET"]
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,256}", secret):
        raise ValueError("Invalid WEBHOOK_SECRET")
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL is required for the webhook")

    async def register_webhook(app: web.Application):
        await asyncio.to_thread(init_db)
        async with await AsyncConnection.connect(database_url, connect_timeout=10) as connection:
            await connection.execute("""
                CREATE TABLE IF NOT EXISTS telegram_updates (
                    bot_id BIGINT NOT NULL,
                    update_id BIGINT NOT NULL,
                    PRIMARY KEY (bot_id, update_id)
                )
            """)
        await bot.set_webhook(
            url=public_url + WEBHOOK_PATH,
            secret_token=secret,
            allowed_updates=dp.resolve_used_update_types(),
            drop_pending_updates=False,
        )

    async def receive_update(request: web.Request) -> web.Response:
        supplied_secret = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
        if not compare_digest(supplied_secret.encode(), secret.encode()):
            raise web.HTTPUnauthorized()

        update = Update.model_validate(await request.json(), context={"bot": bot})
        async with await AsyncConnection.connect(database_url, connect_timeout=10) as connection:
            cursor = await connection.execute("""
                INSERT INTO telegram_updates (bot_id, update_id) VALUES (%s, %s)
                ON CONFLICT DO NOTHING
                RETURNING update_id
            """, (bot.id, update.update_id))
            if await cursor.fetchone():
                await dp.feed_update(bot, update)

        return web.Response(text="ok")

    async def close_bot_session(app: web.Application):
        await bot.session.close()

    app = web.Application()
    app.on_startup.append(register_webhook)
    app.on_cleanup.append(close_bot_session)
    app.router.add_get("/health", health)
    app.router.add_post(WEBHOOK_PATH, receive_update)
    setup_application(app, dp, bot=bot)
    return app


if __name__ == "__main__":
    web.run_app(make_app(), host="0.0.0.0", port=int(os.getenv("PORT", "10000")))
