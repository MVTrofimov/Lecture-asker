from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas import CheckRequest, CheckResponse
from app.services import attempts as attempts_service

router = APIRouter(tags=["check"])


@router.post("/check", response_model=CheckResponse)
async def check_answer(payload: CheckRequest, db: AsyncSession = Depends(get_db)) -> CheckResponse:
    if not payload.correct_answer:
        raise HTTPException(
            status_code=400,
            detail="correct_answer обязателен для проверки ответа",
        )
    return await attempts_service.save_attempt(db, payload)
