
"""
Главный модуль приложения «Дневник настроения».

Отвечает за создание приложения Kivy,
инициализацию хранилища и настройку экранов.
"""

from kivy.app import App
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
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
from storage import MoodStorage, StorageError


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

        # Инициализируем хранилище
        try:
            self.storage = MoodStorage()
        except StorageError as error:
            self.startup_error = str(error)
            return BoxLayout()

        self.startup_error = None

        # Инициализируем сервис напоминаний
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

                # Показываем уведомление при восстановлении истории
        if self.storage.history_recovered:
            from kivy.clock import Clock

            Clock.schedule_once(
                lambda dt: self.show_recovery_notification(),
                0.5,
            )

        return self.screen_manager

    def on_start(self):
        """Показывает сообщение, если не удалось загрузить данные."""

        if self.startup_error is None:
            return

        layout = BoxLayout(
            orientation="vertical",
            spacing=12,
            padding=16,
        )

        message = Label(
            text=(
                "Не удалось загрузить сохранённые данные.\n\n"
                f"{self.startup_error}\n\n"
                "Файлы данных не были изменены."
            ),
            halign="center",
            valign="middle",
        )

        message.bind(
            size=lambda instance, value:
            setattr(instance, "text_size", value)
        )

        close_button = Button(
            text="Закрыть приложение",
            size_hint_y=None,
            height=48,
        )

        layout.add_widget(message)
        layout.add_widget(close_button)

        popup = Popup(
            title="Ошибка загрузки данных",
            content=layout,
            size_hint=(0.88, None),
            height=300,
            auto_dismiss=False,
        )

        close_button.bind(
            on_release=lambda instance: self.stop()
        )

        popup.open()

    def show_recovery_notification(self):
        """Сообщает пользователю о восстановлении истории."""

        layout = BoxLayout(
            orientation="vertical",
            spacing=12,
            padding=16,
        )

        message = Label(
            text=(
                "Файл истории был повреждён.\n\n"
                "Для продолжения работы создан новый файл "
                "сохранений. Старый файл сохранён отдельно "
                "в папке данных приложения."
            ),
            halign="center",
            valign="middle",
        )

        message.bind(
            size=lambda instance, value:
            setattr(instance, "text_size", value)
        )

        close_button = Button(
            text="Понятно",
            size_hint_y=None,
            height=48,
        )

        layout.add_widget(message)
        layout.add_widget(close_button)

        popup = Popup(
            title="Восстановление истории",
            content=layout,
            size_hint=(0.88, None),
            height=300,
            auto_dismiss=False,
        )

        close_button.bind(
            on_release=lambda instance: popup.dismiss()
        )

        popup.open()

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
