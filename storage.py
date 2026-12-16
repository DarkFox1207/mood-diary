
"""
Модуль хранения данных дневника настроения.

Обеспечивает загрузку и сохранение записей,
управление историей и хранение настроек приложения.
"""

import json
from pathlib import Path
from typing import Any
from datetime import datetime
from kivy.app import App
from kivy.utils import platform
from models import MoodEntry
from validation import validate_time


# Определяем расположение файлов приложения
BASE_DIR = Path(__file__).resolve().parent

# Значения настроек при первом запуске
DEFAULT_SETTINGS = {
    "reminder_enabled": False,
    "reminder_time": "20:00",
}


class StorageError(Exception):
    """Ошибка чтения или обработки сохранённых данных."""


class MoodStorage:
    """Класс для управления данными приложения."""

    def __init__(self) -> None:
        """Создаёт каталог данных и загружает сохранённую информацию."""

        # Выбираем каталог хранения в зависимости от платформы
        if platform == "android":
            app = App.get_running_app()

            if app is None:
                raise RuntimeError(
                    "Не удалось определить каталог данных приложения."
                )

            self.data_dir = Path(app.user_data_dir)
        else:
            self.data_dir = BASE_DIR / "data"

        self.moods_file = self.data_dir / "moods.json"
        self.settings_file = self.data_dir / "settings.json"

        # Создаём каталог данных, если он отсутствует
        self.data_dir.mkdir(parents=True, exist_ok=True)

                # Загружаем историю записей
        self.history_recovered = False
        self.recovery_backup = None

        try:
            self.entries = self._load_entries()

        except StorageError:
            self.recovery_backup = (
                self._recover_corrupted_history()
            )
            self.entries = []
            self.history_recovered = True

        # Загружаем настройки приложения
        self.settings = self._load_settings()

    def _recover_corrupted_history(self) -> Path:
        """Сохраняет повреждённую историю и создаёт новый файл."""

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = self.data_dir / (
            f"moods_corrupted_{timestamp}.json"
        )

        counter = 1

        while backup_file.exists():
            backup_file = self.data_dir / (
                f"moods_corrupted_{timestamp}_{counter}.json"
            )
            counter += 1

        try:
            self.moods_file.replace(backup_file)
            self._write_json(self.moods_file, [])

        except OSError as error:
            raise StorageError(
                "Не удалось восстановить файл истории. "
                "Исходный файл может находиться в каталоге данных."
            ) from error

        return backup_file

    def _read_json(
        self,
        file_path: Path,
        default: Any,
    ) -> Any:
        """Читает JSON-файл или возвращает значение по умолчанию."""

        if not file_path.exists():
            return default

        try:
            with file_path.open("r", encoding="utf-8") as file:
                return json.load(file)

        except json.JSONDecodeError as error:
            raise StorageError(
                f"Файл {file_path.name} содержит некорректный JSON."
            ) from error

        except OSError as error:
            raise StorageError(
                f"Не удалось прочитать файл {file_path.name}."
            ) from error

    def _write_json(
        self,
        file_path: Path,
        data: Any,
    ) -> None:
        """Безопасно записывает данные в JSON-файл."""

        temporary_file = file_path.with_suffix(
            file_path.suffix + ".tmp"
        )

        try:
            with temporary_file.open("w", encoding="utf-8") as file:
                json.dump(
                    data,
                    file,
                    ensure_ascii=False,
                    indent=4,
                )

            temporary_file.replace(file_path)

        except (OSError, TypeError, ValueError):
            try:
                temporary_file.unlink(missing_ok=True)
            except OSError:
                pass

            raise

    def _load_entries(self) -> list[MoodEntry]:
        """Загружает историю записей из JSON-файла."""

        data = self._read_json(self.moods_file, [])

        if not isinstance(data, list):
            raise StorageError(
                "Файл истории должен содержать список записей."
            )

        entries = []
        used_dates = set()
        used_ids = set()

        for item in data:
            try:
                entry = MoodEntry.from_dict(item)

            except (ValueError, KeyError, TypeError) as error:
                raise StorageError(
                    "В файле истории обнаружена некорректная запись."
                ) from error

            if entry.date in used_dates:
                raise StorageError(
                    f"В истории обнаружены повторяющиеся записи "
                    f"за дату {entry.date}."
                )

            if entry.id in used_ids:
                raise StorageError(
                    "В истории обнаружены повторяющиеся идентификаторы."
                )

            used_dates.add(entry.date)
            used_ids.add(entry.id)
            entries.append(entry)

        return entries

    def _load_settings(self) -> dict:
        """Загружает настройки приложения из JSON-файла."""

        data = self._read_json(self.settings_file, {})

        if not isinstance(data, dict):
            raise StorageError(
                "Файл настроек должен содержать JSON-объект."
            )

        settings = DEFAULT_SETTINGS.copy()
        settings.update(data)

        if not isinstance(settings["reminder_enabled"], bool):
            settings["reminder_enabled"] = (
                DEFAULT_SETTINGS["reminder_enabled"]
            )

        try:
            validate_time(settings["reminder_time"])
        except (ValueError, TypeError):
            settings["reminder_time"] = (
                DEFAULT_SETTINGS["reminder_time"]
            )

        return settings

    def _save_entries(self) -> None:
        """Сохраняет текущую историю в JSON-файл."""

        data = [
            entry.to_dict()
            for entry in self.entries
        ]

        self._write_json(self.moods_file, data)

    def save_entry(
        self,
        mood: int,
        comment: str = "",
        entry_date: str | None = None,
    ) -> MoodEntry:
        """Добавляет запись или обновляет существующую."""

        new_entry = MoodEntry.create(
            mood=mood,
            comment=comment,
            entry_date=entry_date,
        )

        for entry in self.entries:
            if entry.date == new_entry.date:
                previous_mood = entry.mood
                previous_comment = entry.comment
                previous_updated_at = entry.updated_at

                entry.update(mood, comment)

                try:
                    self._save_entries()
                except (OSError, TypeError, ValueError):
                    entry.mood = previous_mood
                    entry.comment = previous_comment
                    entry.updated_at = previous_updated_at
                    raise

                return entry

        self.entries.append(new_entry)

        try:
            self._save_entries()
        except (OSError, TypeError, ValueError):
            self.entries.remove(new_entry)
            raise

        return new_entry

    def get_entry_by_date(
        self,
        entry_date: str,
    ) -> MoodEntry | None:
        """Возвращает запись за указанную дату."""

        for entry in self.entries:
            if entry.date == entry_date:
                return entry

        return None

    def get_all_entries(self) -> list[MoodEntry]:
        """Возвращает копию истории, отсортированную по дате."""

        return sorted(
            self.entries,
            key=lambda entry: entry.date,
            reverse=True,
        )

    def delete_entry(self, entry_id: str) -> bool:
        """Удаляет запись по уникальному идентификатору."""

        for index, entry in enumerate(self.entries):
            if entry.id == entry_id:
                deleted_entry = self.entries.pop(index)

                try:
                    self._save_entries()
                except (OSError, TypeError, ValueError):
                    self.entries.insert(index, deleted_entry)
                    raise

                return True

        return False

    def save_settings(self, settings: dict) -> None:
        """Проверяет и сохраняет настройки приложения."""

        if not isinstance(settings, dict):
            raise ValueError("Настройки должны быть словарём.")

        reminder_enabled = settings.get("reminder_enabled")
        reminder_time = settings.get("reminder_time")

        if not isinstance(reminder_enabled, bool):
            raise ValueError(
                "Некорректное значение настройки напоминаний."
            )

        validate_time(reminder_time)

        new_settings = settings.copy()
        previous_settings = self.settings.copy()

        self.settings = new_settings

        try:
            self._write_json(self.settings_file, self.settings)
        except (OSError, TypeError, ValueError):
            self.settings = previous_settings
            raise

    def get_settings(self) -> dict:
        """Возвращает копию настроек приложения."""

        return self.settings.copy()
