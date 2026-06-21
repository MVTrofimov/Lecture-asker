from datetime import datetime

from pydantic import BaseModel, Field


class QuizRequest(BaseModel):
    text: str = Field(..., min_length=10, description="Текст лекции")


class QuestionItem(BaseModel):
    question: str
    answer: str


class QuizResponse(BaseModel):
    questions: list[QuestionItem]


class CheckRequest(BaseModel):
    user_id: int
    question: str
    user_answer: str
    correct_answer: str | None = None


class CheckResponse(BaseModel):
    is_correct: bool
    correct_answer: str
    attempt_id: int


class UserStats(BaseModel):
    user_id: int
    total_answers: int
    correct_answers: int
    incorrect_answers: int
    accuracy_percent: float
    quizzes_completed: int
    last_activity_at: datetime | None
    pending_review: int
