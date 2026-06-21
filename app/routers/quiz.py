from fastapi import APIRouter, HTTPException

from app.schemas import QuizRequest, QuizResponse
from app.services.llm import generate_questions

router = APIRouter(tags=["quiz"])


@router.post("/quiz", response_model=QuizResponse)
async def create_quiz(payload: QuizRequest) -> QuizResponse:
    try:
        questions = await generate_questions(payload.text)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Ошибка LLM: {exc}") from exc
    return QuizResponse(questions=questions)
