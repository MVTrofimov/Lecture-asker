from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas import UserStats
from app.services import stats as stats_service

router = APIRouter(tags=["stats"])


@router.get("/stats", response_model=UserStats)
async def get_stats(user_id: int, db: AsyncSession = Depends(get_db)) -> UserStats:
    return await stats_service.get_user_stats(db, user_id)
