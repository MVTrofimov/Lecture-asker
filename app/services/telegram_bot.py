from aiogram import Bot, Dispatcher, F
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import Message

from app.config import settings
from app.database import async_session
from app.schemas import CheckRequest
from app.services import attempts as attempts_service
from app.services.llm import generate_questions
from app.services import stats as stats_service

def _create_bot() -> Bot:
    kwargs: dict = {"token": settings.telegram_bot_token}
    if settings.telegram_proxy:
        kwargs["session"] = AiohttpSession(proxy=settings.telegram_proxy)
    return Bot(**kwargs)


bot = _create_bot()
dp = Dispatcher(storage=MemoryStorage())


class QuizStates(StatesGroup):
    waiting_lecture = State()
    answering = State()


_pending_quizzes: dict[int, list[dict]] = {}


@dp.message(Command("start"))
async def cmd_start(message: Message) -> None:
    await message.answer(
        "Привет! Я Lecture Asker — бот для интервального повторения.\n\n"
        "/quiz — отправить текст лекции и получить 5 вопросов\n"
        "/stats — статистика по тестам\n"
        "/help — справка"
    )


@dp.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.answer(
        "Команды:\n"
        "/quiz — пришлите текст лекции следующим сообщением\n"
        "/stats — статистика: верные/неверные ответы, точность\n"
        "Отвечайте на вопросы по одному. Неверные ответы придут на повторение в 9:00."
    )


@dp.message(Command("stats"))
async def cmd_stats(message: Message) -> None:
    user_id = message.from_user.id
    async with async_session() as session:
        user_stats = await stats_service.get_user_stats(session, user_id)
    await message.answer(stats_service.format_stats_message(user_stats))


@dp.message(Command("quiz"))
async def cmd_quiz(message: Message, state: FSMContext) -> None:
    await state.set_state(QuizStates.waiting_lecture)
    await message.answer("Пришлите текст лекции (не короче 10 символов):")


@dp.message(QuizStates.waiting_lecture, F.text)
async def process_lecture(message: Message, state: FSMContext) -> None:
    text = message.text or ""
    if len(text) < 10:
        await message.answer("Текст слишком короткий. Пришлите полноценную лекцию.")
        return

    await message.answer("Генерирую вопросы, подождите...")
    try:
        questions = await generate_questions(text)
    except Exception as exc:
        await message.answer(f"Ошибка генерации: {exc}")
        await state.clear()
        return

    user_id = message.from_user.id
    _pending_quizzes[user_id] = [{"question": q.question, "answer": q.answer} for q in questions]
    await state.set_state(QuizStates.answering)
    await state.update_data(index=0)
    await message.answer(f"Вопрос 1/5:\n{questions[0].question}")


@dp.message(QuizStates.answering, F.text)
async def process_answer(message: Message, state: FSMContext) -> None:
    user_id = message.from_user.id
    quiz = _pending_quizzes.get(user_id)
    if not quiz:
        await state.clear()
        await message.answer("Сессия истекла. Начните с /quiz")
        return

    data = await state.get_data()
    index: int = data.get("index", 0)
    item = quiz[index]
    user_answer = message.text or ""

    async with async_session() as session:
        result = await attempts_service.save_attempt(
            session,
            CheckRequest(
                user_id=user_id,
                question=item["question"],
                user_answer=user_answer,
                correct_answer=item["answer"],
            ),
        )

    if result.is_correct:
        feedback = "Верно!"
    else:
        feedback = f"Неверно. Правильный ответ: {result.correct_answer}"

    index += 1
    if index >= len(quiz):
        del _pending_quizzes[user_id]
        await state.clear()
        await message.answer(f"{feedback}\n\nКвиз завершён. /quiz — новая лекция.\n/stats — посмотреть статистику.")
        return

    await state.update_data(index=index)
    await message.answer(f"{feedback}\n\nВопрос {index + 1}/5:\n{quiz[index]['question']}")


async def send_review_question(user_id: int, question: str, attempt_id: int) -> None:
    await bot.send_message(
        user_id,
        f"Повторение (ошибка #{attempt_id}):\n{question}\n\nОтветьте на это сообщение.",
    )
