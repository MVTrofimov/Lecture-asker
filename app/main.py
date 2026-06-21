import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import init_db
from app.routers import check, quiz, stats
from app.services.scheduler import start_scheduler, stop_scheduler
from app.services.telegram_bot import bot, dp

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def run_bot_polling() -> None:
    try:
        await dp.start_polling(bot, handle_signals=False)
    except Exception:
        logger.exception("Бот остановился из-за ошибки")
        raise


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    start_scheduler()
    poll_task = asyncio.create_task(run_bot_polling())

    def _on_poll_done(task: asyncio.Task) -> None:
        if task.cancelled():
            return
        if exc := task.exception():
            logger.error("Polling завершился с ошибкой: %s", exc)

    poll_task.add_done_callback(_on_poll_done)
    logger.info("Приложение запущено")
    yield
    poll_task.cancel()
    try:
        await poll_task
    except asyncio.CancelledError:
        pass
    stop_scheduler()
    await bot.session.close()


app = FastAPI(title="Lecture Asker", lifespan=lifespan)
app.include_router(quiz.router)
app.include_router(check.router)
app.include_router(stats.router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
