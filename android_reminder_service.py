
"""
Модуль Android-напоминаний.

Передаёт настройки и состояние дневника
в нативный Java-сервис Android.
"""

from datetime import date

from jnius import autoclass


PythonActivity = autoclass(
    "org.kivy.android.PythonActivity"
)

ReminderScheduler = autoclass(
    "org.mooddiary.notifications.ReminderScheduler"
)


class AndroidReminderService:
    """Управляет Android-напоминаниями."""

    def __init__(self, storage) -> None:
        self.storage = storage
        self.is_running = False

    def start(self) -> None:
        """Запускает синхронизацию Android-напоминаний."""

        self.is_running = True

        # Запрашиваем разрешение на уведомления в Android 13+
        AndroidVersion = autoclass("android.os.Build$VERSION")

        if AndroidVersion.SDK_INT >= 33:
            from android.permissions import (
                check_permission,
                request_permissions,
            )

            permission = "android.permission.POST_NOTIFICATIONS"

            if not check_permission(permission):
                request_permissions([permission])

        self.update_settings()

    def stop(self) -> None:
        """Оставляет системное расписание активным при закрытии приложения."""

        self.is_running = False

    def update_settings(self) -> None:
        """Передаёт настройки и наличие сегодняшней записи в Java."""

        settings = self.storage.get_settings()

        today = date.today().isoformat()
        today_entry = self.storage.get_entry_by_date(today)

        activity = PythonActivity.mActivity

        ReminderScheduler.sync(
            activity,
            settings["reminder_enabled"],
            settings["reminder_time"],
            today_entry is not None,
        )
