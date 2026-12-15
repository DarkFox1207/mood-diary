
"""
Модуль управления напоминаниями.

Обеспечивает планирование ежедневных напоминаний,
проверку наличия записи за текущий день
и показ напоминания при необходимости.
"""

from datetime import date, datetime, timedelta

from kivy.clock import Clock
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup


class ReminderService:
    """Управляет расписанием ежедневных напоминаний."""

    def __init__(self, storage) -> None:
        """Инициализирует сервис напоминаний."""

        self.storage = storage
        self.scheduled_event = None
        self.is_running = False

    def start(self) -> None:
        """Запускает планирование напоминаний."""

        self.is_running = True
        self.update_settings()

    def stop(self) -> None:
        """Останавливает запланированное напоминание."""

        self.is_running = False

        if self.scheduled_event is not None:
            self.scheduled_event.cancel()
            self.scheduled_event = None

    def update_settings(self) -> None:
        """Обновляет расписание согласно сохранённым настройкам."""

        # Отменяем предыдущее расписание
        if self.scheduled_event is not None:
            self.scheduled_event.cancel()
            self.scheduled_event = None

        # Если сервис остановлен, новое событие не создаём
        if not self.is_running:
            return

        settings = self.storage.get_settings()

        # Если напоминания выключены, расписание не требуется
        if not settings["reminder_enabled"]:
            return

        self._schedule_next(settings["reminder_time"])

    def _get_delay(self, reminder_time: str) -> float:
        """Возвращает количество секунд до следующего напоминания."""

        # Получаем текущее время
        now = datetime.now()

        # Разбираем сохранённое время
        hours, minutes = map(
            int,
            reminder_time.split(":"),
        )

        # Формируем время напоминания на сегодня
        next_reminder = now.replace(
            hour=hours,
            minute=minutes,
            second=0,
            microsecond=0,
        )

        # Если время уже прошло, выбираем следующий день
        if next_reminder <= now:
            next_reminder += timedelta(days=1)

        return (next_reminder - now).total_seconds()

    def _schedule_next(self, reminder_time: str) -> None:
        """Планирует следующее ежедневное напоминание."""

        if not self.is_running:
            return

        delay = self._get_delay(reminder_time)

        self.scheduled_event = Clock.schedule_once(
            self._on_reminder,
            delay,
        )

    def _on_reminder(self, dt: float) -> None:
        """Обрабатывает наступление времени напоминания."""

        self.scheduled_event = None

        # Проверяем, продолжает ли работать сервис
        if not self.is_running:
            return

        settings = self.storage.get_settings()

        # Проверяем актуальное состояние напоминаний
        if not settings["reminder_enabled"]:
            return

        # Проверяем наличие записи за сегодняшний день
        today = date.today().isoformat()
        today_entry = self.storage.get_entry_by_date(today)

        if today_entry is None:
            self._show_notification()

        # Планируем следующее напоминание
        self._schedule_next(settings["reminder_time"])

    def _show_notification(self) -> None:
        """Показывает внутреннее окно напоминания."""

        layout = BoxLayout(
            orientation="vertical",
            spacing=dp(12),
            padding=dp(15),
        )

        layout.add_widget(
            Label(
                text="Не забудь записать своё настроение за сегодня!",
                font_size=sp(16),
                halign="center",
                valign="middle",
            )
        )

        close_button = Button(
            text="Понятно",
            size_hint_y=None,
            height=dp(45),
        )

        popup = Popup(
            title="Напоминание",
            content=layout,
            size_hint=(0.85, None),
            height=dp(200),
            auto_dismiss=False,
        )

        close_button.bind(on_release=popup.dismiss)
        layout.add_widget(close_button)

        popup.open()
