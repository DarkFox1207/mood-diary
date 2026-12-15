
"""
Модуль модели данных дневника настроения.

Содержит класс MoodEntry, представляющий отдельную запись
дневника, а также методы создания, изменения и преобразования
записей в формат, пригодный для сохранения в JSON.
"""

from dataclasses import dataclass
from datetime import date, datetime
from uuid import uuid4

from validation import (
    validate_comment,
    validate_date,
    validate_mood,
    validate_timestamp,
)


@dataclass
class MoodEntry:
    """Представляет одну запись дневника настроения."""

    id: str
    date: str
    mood: int
    comment: str
    created_at: str
    updated_at: str

    @classmethod
    def create(
        cls,
        mood: int,
        comment: str = "",
        entry_date: str | None = None,
    ) -> "MoodEntry":
        """Создаёт новую запись дневника."""

        # При отсутствии даты используем текущую календарную дату
        if entry_date is None:
            entry_date = date.today().isoformat()

        # Проверяем входные данные
        validate_date(entry_date)
        validate_mood(mood)
        validate_comment(comment)

        # Получаем текущее время с указанием часового пояса
        current_time = datetime.now().astimezone().isoformat(
            timespec="seconds"
        )

        return cls(
            id=str(uuid4()),
            date=entry_date,
            mood=mood,
            comment=comment,
            created_at=current_time,
            updated_at=current_time,
        )

    def update(self, mood: int, comment: str = "") -> None:
        """Изменяет оценку и комментарий существующей записи."""

        # Проверяем новые значения до изменения объекта
        validate_mood(mood)
        validate_comment(comment)

        # Обновляем содержимое записи
        self.mood = mood
        self.comment = comment

        # Фиксируем время последнего изменения
        self.updated_at = datetime.now().astimezone().isoformat(
            timespec="seconds"
        )

    def to_dict(self) -> dict:
        """Преобразует запись в словарь для сохранения в JSON."""

        return {
            "id": self.id,
            "date": self.date,
            "mood": self.mood,
            "comment": self.comment,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "MoodEntry":
        """Создаёт и проверяет запись на основе словаря."""

        # Проверяем тип исходных данных
        if not isinstance(data, dict):
            raise ValueError("Данные записи должны быть словарём.")

        required_fields = (
            "id",
            "date",
            "mood",
            "comment",
            "created_at",
            "updated_at",
        )

        # Проверяем наличие всех обязательных полей
        if not all(field in data for field in required_fields):
            raise ValueError("В записи отсутствуют обязательные поля.")

        # Проверяем идентификатор
        entry_id = data["id"]

        if not isinstance(entry_id, str) or not entry_id.strip():
            raise ValueError("Некорректный идентификатор записи.")

        # Проверяем остальные поля
        validate_date(data["date"])
        validate_mood(data["mood"])
        validate_comment(data["comment"])
        validate_timestamp(data["created_at"])
        validate_timestamp(data["updated_at"])

        return cls(
            id=entry_id,
            date=data["date"],
            mood=data["mood"],
            comment=data["comment"],
            created_at=data["created_at"],
            updated_at=data["updated_at"],
        )
