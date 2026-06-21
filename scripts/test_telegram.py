import asyncio
import sys

from app.config import settings
from aiogram import Bot
from aiogram.client.session.aiohttp import AiohttpSession


async def main() -> None:
    kwargs: dict = {"token": settings.telegram_bot_token}
    if settings.telegram_proxy:
        print(f"proxy: {settings.telegram_proxy}")
        kwargs["session"] = AiohttpSession(proxy=settings.telegram_proxy)
    bot = Bot(**kwargs)
    try:
        me = await bot.get_me()
        print(f"OK: @{me.username}")
    except Exception as exc:
        print(f"FAIL: {type(exc).__name__}: {exc}", file=sys.stderr)
        sys.exit(1)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
