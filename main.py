
"""
Главный модуль приложения «Дневник настроения».

Отвечает за создание приложения Kivy,
инициализацию хранилища и настройку экранов.
"""

from kivy.app import App
from kivy.core.window import Window
from kivy.uix.screenmanager import NoTransition, ScreenManager
from kivy.utils import platform
if platform == "android":
    from android_reminder_service import AndroidReminderService
else:
    from reminder_service import ReminderService
from screens import (
    HomeScreen,
    HistoryScreen,
    SettingsScreen,
    StatisticsScreen,
)
from storage import MoodStorage

# Устанавливаем размеры окна только для Windows
if platform != "android":
    Window.size = (400, 750)
    Window.minimum_width = 320
    Window.minimum_height = 550

class MoodDiaryApp(App):
    """Главный класс приложения."""

    title = "Дневник настроения"

    def build(self):
        """Создаёт интерфейс и возвращает менеджер экранов."""

        # Инициализируем хранилище и сервис напоминаний
        self.storage = MoodStorage()
        if platform == "android":
            self.reminder_service = AndroidReminderService(self.storage)
        else:
            self.reminder_service = ReminderService(self.storage)

        # Создаём менеджер экранов
        self.screen_manager = ScreenManager(
            transition=NoTransition()
        )

        # Создаём экраны приложения
        self.home_screen = HomeScreen(
            name="home",
            app=self,
        )
        self.history_screen = HistoryScreen(
            name="history",
            app=self,
        )
        self.statistics_screen = StatisticsScreen(
            name="statistics",
            app=self,
        )
        self.settings_screen = SettingsScreen(
            name="settings",
            app=self,
        )

        # Добавляем экраны в менеджер
        self.screen_manager.add_widget(self.home_screen)
        self.screen_manager.add_widget(self.history_screen)
        self.screen_manager.add_widget(self.statistics_screen)
        self.screen_manager.add_widget(self.settings_screen)

        # Устанавливаем начальный экран
        self.screen_manager.current = "home"

        # Запускаем напоминания после создания интерфейса
        self.reminder_service.start()

        return self.screen_manager

    def on_resume(self):
        """Обновляет Android-напоминания после возвращения в приложение."""

        if platform == "android":
            reminder_service = getattr(
                self,
                "reminder_service",
                None,
            )

            if reminder_service is not None:
                reminder_service.update_settings()

        return True

    def on_stop(self):
        """Останавливает фоновые задачи перед закрытием приложения."""

        reminder_service = getattr(
            self,
            "reminder_service",
            None,
        )

        if reminder_service is not None:
            reminder_service.stop()


if __name__ == "__main__":
    MoodDiaryApp().run()
