import re


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def is_answer_correct(user_answer: str, correct_answer: str) -> bool:
    user = normalize(user_answer)
    correct = normalize(correct_answer)
    if not user:
        return False
    if user == correct:
        return True
    return user in correct or correct in user
