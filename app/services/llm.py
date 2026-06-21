import json
import re

from openai import AsyncOpenAI

from app.config import settings
from app.schemas import QuestionItem

TUTOR_PROMPT = "Ты репетитор, сгенерируй вопросы с ответами по тексту"

JSON_INSTRUCTION = """
Верни строго JSON-массив из 5 объектов без markdown:
[{"question": "...", "answer": "..."}, ...]
Вопросы должны проверять понимание материала, ответы — краткие и точные.
"""

_client: AsyncOpenAI | None = None


def _get_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        _client = AsyncOpenAI(
            api_key=settings.cloud_ru_api_key,
            base_url=settings.cloud_ru_base_url,
        )
    return _client


def _extract_json(raw: str) -> list[dict]:
    text = raw.strip()
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if fence:
        text = fence.group(1).strip()
    start, end = text.find("["), text.rfind("]")
    if start != -1 and end != -1:
        text = text[start : end + 1]
    return json.loads(text)


async def generate_questions(lecture_text: str) -> list[QuestionItem]:
    client = _get_client()
    response = await client.chat.completions.create(
        model=settings.cloud_ru_model,
        messages=[
            {"role": "system", "content": TUTOR_PROMPT},
            {"role": "user", "content": f"{lecture_text}\n\n{JSON_INSTRUCTION}"},
        ],
        temperature=0.5,
        max_tokens=2500,
    )

    raw = response.choices[0].message.content or ""
    data = _extract_json(raw)

    items = [QuestionItem(question=item["question"], answer=item["answer"]) for item in data[:5]]
    if len(items) < 5:
        raise ValueError(f"Модель вернула {len(items)} вопросов, ожидалось 5")
    return items
