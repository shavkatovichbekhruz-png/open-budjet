import asyncio
import os
import re

from aiohttp import web
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application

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
    if not os.getenv("DATABASE_URL"):
        raise RuntimeError("DATABASE_URL is required for the webhook")

    async def register_webhook(app: web.Application):
        await asyncio.to_thread(init_db)
        await bot.set_webhook(
            url=public_url + WEBHOOK_PATH,
            secret_token=secret,
            allowed_updates=dp.resolve_used_update_types(),
            drop_pending_updates=False,
        )

    app = web.Application()
    app.on_startup.append(register_webhook)
    app.router.add_get("/health", health)
    SimpleRequestHandler(
        dispatcher=dp, bot=bot, secret_token=secret, handle_in_background=False
    ).register(app, path=WEBHOOK_PATH)
    setup_application(app, dp, bot=bot)
    return app


if __name__ == "__main__":
    web.run_app(make_app(), host="0.0.0.0", port=int(os.getenv("PORT", "10000")))
