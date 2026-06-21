import logging
from zoneinfo import ZoneInfo

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from app.config import settings
from app.database import async_session
from app.services.attempts import get_failed_attempts_for_review, mark_reviewed
from app.services.telegram_bot import send_review_question

logger = logging.getLogger(__name__)
scheduler = AsyncIOScheduler(timezone=ZoneInfo(settings.tz))


async def morning_review_job() -> None:
    logger.info("Запуск утреннего повторения")
    async with async_session() as session:
        attempts = await get_failed_attempts_for_review(session)
        sent_users: set[int] = set()

        for attempt in attempts:
            if attempt.user_id in sent_users:
                await mark_reviewed(session, attempt)
                continue
            try:
                await send_review_question(attempt.user_id, attempt.question, attempt.id)
                sent_users.add(attempt.user_id)
                await mark_reviewed(session, attempt)
            except Exception:
                logger.exception("Не удалось отправить повторение user_id=%s", attempt.user_id)

    logger.info("Утреннее повторение завершено, отправлено: %d", len(sent_users))


def start_scheduler() -> None:
    scheduler.add_job(
        morning_review_job,
        CronTrigger(
            hour=settings.review_cron_hour,
            minute=settings.review_cron_minute,
            timezone=ZoneInfo(settings.tz),
        ),
        id="morning_review",
        replace_existing=True,
    )
    scheduler.start()
    logger.info(
        "Планировщик: повторение в %02d:%02d (%s)",
        settings.review_cron_hour,
        settings.review_cron_minute,
        settings.tz,
    )


def stop_scheduler() -> None:
    if scheduler.running:
        scheduler.shutdown(wait=False)
