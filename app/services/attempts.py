from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Attempt
from app.schemas import CheckRequest, CheckResponse
from app.services.answers import is_answer_correct


async def save_attempt(session: AsyncSession, payload: CheckRequest) -> CheckResponse:
    correct = payload.correct_answer or ""
    is_correct = is_answer_correct(payload.user_answer, correct)

    attempt = Attempt(
        user_id=payload.user_id,
        question=payload.question,
        correct_answer=correct,
        user_answer=payload.user_answer,
        is_correct=is_correct,
    )
    session.add(attempt)
    await session.commit()
    await session.refresh(attempt)

    return CheckResponse(
        is_correct=is_correct,
        correct_answer=correct,
        attempt_id=attempt.id,
    )


async def get_failed_attempts_for_review(session: AsyncSession) -> list[Attempt]:
    stmt = (
        select(Attempt)
        .where(Attempt.is_correct.is_(False))
        .where(Attempt.reviewed_at.is_(None))
        .order_by(Attempt.created_at.asc())
    )
    result = await session.execute(stmt)
    return list(result.scalars().all())


async def mark_reviewed(session: AsyncSession, attempt: Attempt) -> None:
    attempt.reviewed_at = datetime.now(UTC)
    await session.commit()
