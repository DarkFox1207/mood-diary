
"""
Модуль проверки корректности данных.

Содержит функции для проверки оценки настроения,
текстового комментария, даты записи и времени напоминания.
"""

from datetime import date, datetime


# Максимально допустимая длина комментария пользователя
MAX_COMMENT_LENGTH = 300


def validate_mood(mood: int) -> None:
    """Проверяет корректность оценки настроения."""

    if isinstance(mood, bool) or not isinstance(mood, int):
        raise ValueError("Оценка настроения должна быть целым числом.")

    if not 1 <= mood <= 5:
        raise ValueError("Оценка настроения должна быть от 1 до 5.")


def validate_comment(comment: str) -> None:
    """Проверяет корректность комментария пользователя."""

    if not isinstance(comment, str):
        raise ValueError("Комментарий должен быть текстом.")

    if len(comment) > MAX_COMMENT_LENGTH:
        raise ValueError(
            f"Комментарий не должен превышать "
            f"{MAX_COMMENT_LENGTH} символов."
        )


def validate_date(date_value: str) -> None:
    """Проверяет дату в формате ГГГГ-ММ-ДД."""

    if not isinstance(date_value, str):
        raise ValueError("Дата должна быть строкой.")

    try:
        parsed_date = date.fromisoformat(date_value)
    except ValueError:
        raise ValueError(
            "Некорректная дата. Используйте формат ГГГГ-ММ-ДД."
        ) from None

    if parsed_date.isoformat() != date_value:
        raise ValueError("Дата должна быть в формате ГГГГ-ММ-ДД.")


def validate_time(time_value: str) -> None:
    """Проверяет время в формате ЧЧ:ММ."""

    if not isinstance(time_value, str):
        raise ValueError("Время должно быть строкой.")

    try:
        parsed_time = datetime.strptime(time_value, "%H:%M")
    except ValueError:
        raise ValueError(
            "Некорректное время. Используйте формат ЧЧ:ММ."
        ) from None

    if parsed_time.strftime("%H:%M") != time_value:
        raise ValueError("Время должно быть в формате ЧЧ:ММ.")


def validate_timestamp(timestamp: str) -> None:
    """Проверяет временную метку в формате ISO 8601."""

    if not isinstance(timestamp, str) or not timestamp:
        raise ValueError("Временная метка должна быть непустой строкой.")

    try:
        datetime.fromisoformat(timestamp)
    except ValueError:
        raise ValueError(
            "Некорректная временная метка."
        ) from None
