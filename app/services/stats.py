from sqlalchemy import case, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Attempt
from app.schemas import UserStats


async def get_user_stats(session: AsyncSession, user_id: int) -> UserStats:
    stmt = select(
        func.count(Attempt.id),
        func.coalesce(func.sum(case((Attempt.is_correct.is_(True), 1), else_=0)), 0),
        func.max(Attempt.created_at),
        func.coalesce(
            func.sum(
                case(
                    (Attempt.is_correct.is_(False) & Attempt.reviewed_at.is_(None), 1),
                    else_=0,
                )
            ),
            0,
        ),
    ).where(Attempt.user_id == user_id)

    row = (await session.execute(stmt)).one()
    total, correct, last_activity, pending_review = row
    total = int(total)
    correct = int(correct)
    incorrect = total - correct
    accuracy = round(correct / total * 100, 1) if total else 0.0

    return UserStats(
        user_id=user_id,
        total_answers=total,
        correct_answers=correct,
        incorrect_answers=incorrect,
        accuracy_percent=accuracy,
        quizzes_completed=total // 5,
        last_activity_at=last_activity,
        pending_review=int(pending_review),
    )


def format_stats_message(stats: UserStats) -> str:
    if stats.total_answers == 0:
        return (
            "Статистика пуста.\n\n"
            "Пройдите первый тест: /quiz"
        )

    last = (
        stats.last_activity_at.astimezone().strftime("%d.%m.%Y %H:%M")
        if stats.last_activity_at
        else "—"
    )

    return (
        "📊 Ваша статистика\n\n"
        f"Квизов пройдено: {stats.quizzes_completed}\n"
        f"Всего ответов: {stats.total_answers}\n"
        f"✅ Верных: {stats.correct_answers}\n"
        f"❌ Неверных: {stats.incorrect_answers}\n"
        f"Точность: {stats.accuracy_percent}%\n"
        f"На повторение утром: {stats.pending_review}\n"
        f"Последняя активность: {last}"
    )
