
"""
Подготовка тестовых данных для проверки статистики.

Создаёт записи за текущую и предыдущую календарные недели,
а также обеспечивает наличие семи заполненных дней.
"""

import json
from datetime import date, timedelta
from pathlib import Path
import sys
from pathlib import Path

# Добавляем корневую папку проекта в пути поиска модулей
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
from models import MoodEntry


# Определяем расположение файлов проекта
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MOODS_FILE = DATA_DIR / "moods.json"

# Оценки настроения для текущей недели
CURRENT_WEEK_MOODS = (2, 3, 4, 2, 3, 4, 5)

# Тестовые оценки предыдущей недели
PREVIOUS_WEEK_MOODS = {
    0: 1,
    2: 4,
    4: 5,
}


def prepare_entries() -> list[MoodEntry]:
    """Создаёт набор тестовых записей."""

    today = date.today()

    # Определяем понедельник текущей недели
    current_week_start = today - timedelta(
        days=today.weekday()
    )

    # Определяем понедельник предыдущей недели
    previous_week_start = (
        current_week_start - timedelta(days=7)
    )

    entries = []

    # Создаём записи за каждый прошедший день текущей недели
    for day_offset in range(today.weekday() + 1):
        entry_date = current_week_start + timedelta(
            days=day_offset
        )

        entry = MoodEntry.create(
            mood=CURRENT_WEEK_MOODS[day_offset],
            comment=f"Тестовая запись текущей недели",
            entry_date=entry_date.isoformat(),
        )

        entries.append(entry)

    # Создаём три записи предыдущей недели
    for day_offset, mood in PREVIOUS_WEEK_MOODS.items():
        entry_date = previous_week_start + timedelta(
            days=day_offset
        )

        entry = MoodEntry.create(
            mood=mood,
            comment="Тестовая запись предыдущей недели",
            entry_date=entry_date.isoformat(),
        )

        entries.append(entry)

    # Добавляем более ранние записи, если их меньше семи
    offset = 1

    while len(entries) < 7:
        entry_date = previous_week_start - timedelta(
            days=offset
        )

        entry = MoodEntry.create(
            mood=3,
            comment="Дополнительная тестовая запись",
            entry_date=entry_date.isoformat(),
        )

        entries.append(entry)
        offset += 1

    return sorted(
        entries,
        key=lambda entry: entry.date,
    )


def save_entries(entries: list[MoodEntry]) -> None:
    """Сохраняет тестовые записи в JSON."""

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    temporary_file = MOODS_FILE.with_suffix(".json.tmp")

    data = [
        entry.to_dict()
        for entry in entries
    ]

    with temporary_file.open("w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            ensure_ascii=False,
            indent=4,
        )

    temporary_file.replace(MOODS_FILE)


def main() -> None:
    """Запускает подготовку тестовых данных."""

    entries = prepare_entries()
    save_entries(entries)

    print("Тестовые данные успешно подготовлены")
    print(f"Всего записей: {len(entries)}")
    print()

    for entry in entries:
        print(
            f"{entry.date} | "
            f"Настроение: {entry.mood} | "
            f"{entry.comment}"
        )

    print()
    print(f"Файл: {MOODS_FILE}")


if __name__ == "__main__":
    main()
