
"""
Модуль экрана настроек приложения.

Обеспечивает управление ежедневными напоминаниями,
выбор времени уведомлений и сохранение настроек.
"""

from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.popup import Popup
from kivy.uix.spinner import Spinner, SpinnerOption
from kivy.uix.dropdown import DropDown
from kivy.uix.switch import Switch
from screens.components.cards import CardPanel

from screens.base import BaseScreen
from screens.theme import (
    TEXT,
    MUTED,
    SURFACE,
    PRIMARY,
    PRIMARY_LIGHT,
    BORDER,
    ERROR,
    AppLabel,
    RoundedButton,
)
from validation import validate_time


# Часовые значения для выбора времени
HOURS = [f"{hour:02d}" for hour in range(24)]

# Минутные значения для выбора времени
MINUTES = [f"{minute:02d}" for minute in range(60)]

class TimeSpinnerOption(SpinnerOption):
    """Стилизованный элемент выпадающего списка времени."""

    def __init__(self, **kwargs):
        kwargs["background_normal"] = ""
        kwargs["background_down"] = ""
        kwargs["background_color"] = (0, 0, 0, 0)
        kwargs["color"] = TEXT
        kwargs["font_size"] = sp(16)
        kwargs["size_hint_y"] = None
        kwargs["height"] = dp(40)
        kwargs["halign"] = "center"
        kwargs["valign"] = "middle"

        super().__init__(**kwargs)

        with self.canvas.before:
            self.border_color = Color(*BORDER)
            self.border_shape = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[dp(9)],
            )

            self.background_color_shape = Color(*SURFACE)
            self.background = RoundedRectangle(
                pos=(self.x + dp(1), self.y + dp(1)),
                size=(self.width - dp(2), self.height - dp(2)),
                radius=[dp(8)],
            )

        self.bind(
            pos=self.update_background,
            size=self.update_background,
            state=self.update_state,
        )

        self.bind(
            size=lambda instance, value:
            setattr(instance, "text_size", value),
        )

    def update_background(self, *args):
        """Обновляет размеры фоновых элементов."""

        self.border_shape.pos = self.pos
        self.border_shape.size = self.size

        self.background.pos = (
            self.x + dp(1),
            self.y + dp(1),
        )

        self.background.size = (
            max(0, self.width - dp(2)),
            max(0, self.height - dp(2)),
        )

    def update_state(self, instance, state):
        """Меняет оформление при выборе элемента."""

        if state == "down":
            self.background_color_shape.rgba = PRIMARY_LIGHT
        else:
            self.background_color_shape.rgba = (0, 0, 0, 0)

class TimeDropDown(DropDown):
    """Выпадающее окно выбора времени."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        with self.canvas.before:
            Color(0, 0, 0, 0)
            self.background_shape = RoundedRectangle(
                pos=self.pos,
                size=self.size,
            )

        self.bind(
            pos=self.update_background,
            size=self.update_background,
        )

    def update_background(self, *args):
        """Обновляет геометрию выпадающего окна."""

        self.background_shape.pos = self.pos
        self.background_shape.size = self.size

class SettingsScreen(BaseScreen):
    """Экран настройки параметров приложения."""

    def __init__(self, app, **kwargs):
        super().__init__(app, **kwargs)

        self.add_page_title("Настройки")

        # Получаем сохранённые настройки
        settings = self.app.storage.get_settings()

        self.reminder_enabled = settings["reminder_enabled"]
        self.reminder_time = settings["reminder_time"]

        # Карточка ежедневных напоминаний
        reminder_card = CardPanel(
            spacing=dp(12),
        )

        reminder_title = AppLabel(
            text="Ежедневные напоминания",
            font_size=sp(17),
            color=TEXT,
            bold=True,
            size_hint_y=None,
            height=dp(28),
        )

        reminder_card.add_widget(reminder_title)

        # Строка переключателя
        reminder_layout = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(42),
            spacing=dp(10),
        )

        reminder_label = AppLabel(
            text="Напоминать каждый день",
            font_size=sp(14),
            color=TEXT,
            halign="left",
            valign="middle",
        )

        reminder_label.bind(
            width=lambda instance, width:
            setattr(instance, "text_size", (width, None))
        )

        reminder_layout.add_widget(reminder_label)

        self.reminder_switch = Switch(
            active=self.reminder_enabled,
            size_hint=(None, None),
            size=(dp(60), dp(32)),
        )

        self.reminder_switch.bind(
            active=self.on_reminder_switch
        )

        reminder_layout.add_widget(self.reminder_switch)
        reminder_card.add_widget(reminder_layout)

        self.reminder_description = self.create_wrapping_label(
            text="",
            font_size=sp(12),
            height=dp(42),
            color=MUTED,
        )

        reminder_card.add_widget(self.reminder_description)
        self.content_layout.add_widget(reminder_card)

        # Карточка выбора времени
        time_card = CardPanel(
            spacing=dp(10),
        )

        time_title = AppLabel(
            text="Время напоминания",
            font_size=sp(17),
            color=TEXT,
            bold=True,
            size_hint_y=None,
            height=dp(28),
        )

        time_card.add_widget(time_title)

        self.time_button = RoundedButton(
            text=self.reminder_time,
            variant="secondary",
            font_size=sp(18),
            size_hint=(1, None),
            height=dp(48),
        )

        self.time_button.bind(
            on_release=self.open_time_picker
        )

        time_card.add_widget(self.time_button)

        time_description = self.create_wrapping_label(
            text=(
                "Напоминание будет запланировано "
                "на выбранное время каждый день."
            ),
            font_size=sp(12),
            height=dp(38),
            color=MUTED,
        )

        time_card.add_widget(time_description)
        self.content_layout.add_widget(time_card)

        # Кнопка сохранения
        self.save_button = RoundedButton(
            text="Сохранить настройки",
            variant="primary",
            font_size=sp(15),
            size_hint=(1, None),
            height=dp(50),
        )

        self.save_button.bind(
            on_release=self.save_settings
        )

        self.content_layout.add_widget(self.save_button)

        # Сообщение о результате сохранения
        self.status_label = self.create_wrapping_label(
            text="",
            font_size=sp(13),
            height=dp(42),
            halign="center",
            color=PRIMARY,
        )

        self.content_layout.add_widget(self.status_label)
        self.update_controls()

    def create_wrapping_label(
        self,
        text: str,
        font_size: float,
        height: float,
        halign: str = "left",
        color=MUTED,
    ) -> AppLabel:
        """Создаёт надпись с автоматическим переносом текста."""

        label = AppLabel(
            text=text,
            font_size=font_size,
            color=color,
            size_hint_y=None,
            height=height,
            halign=halign,
            valign="middle",
        )

        label.bind(
            width=lambda instance, width:
            setattr(instance, "text_size", (width, None))
        )

        return label

    def on_pre_enter(self, *args):
        """Обновляет настройки при открытии экрана."""

        settings = self.app.storage.get_settings()

        self.reminder_enabled = settings["reminder_enabled"]
        self.reminder_time = settings["reminder_time"]

        self.reminder_switch.active = self.reminder_enabled
        self.time_button.text = self.reminder_time

        self.update_controls()
        self.status_label.text = ""
        self.status_label.color = PRIMARY

    def on_reminder_switch(self, instance, active):
        """Обрабатывает изменение состояния напоминаний."""

        self.reminder_enabled = active
        self.update_controls()

    def update_controls(self):
        """Обновляет доступность элементов настроек."""

        self.time_button.disabled = not self.reminder_enabled

        if self.reminder_enabled:
            self.reminder_description.text = (
                "Ежедневные напоминания включены. "
                "Не забудь отметить своё настроение!"
            )
        else:
            self.reminder_description.text = (
                "Напоминания выключены. "
                "Ты можешь включить их в любое время."
            )

    def open_time_picker(self, instance):
        """Открывает окно выбора времени напоминания."""

        current_hour, current_minute = self.reminder_time.split(":")

        selected_time = {
            "hour": current_hour,
            "minute": current_minute,
        }

        layout = BoxLayout(
            orientation="vertical",
            spacing=dp(12),
            padding=[dp(14), dp(12), dp(14), dp(14)],
        )

        # Фон и рамка окна
        with layout.canvas.before:
            Color(*BORDER)
            border = RoundedRectangle(
                pos=layout.pos,
                size=layout.size,
                radius=[dp(18)],
            )

            Color(*SURFACE)
            background = RoundedRectangle(
                pos=(layout.x + dp(1), layout.y + dp(1)),
                size=(layout.width - dp(2), layout.height - dp(2)),
                radius=[dp(17)],
            )

        def update_background(instance, value):
            border.pos = instance.pos
            border.size = instance.size

            background.pos = (
                instance.x + dp(1),
                instance.y + dp(1),
            )

            background.size = (
                max(0, instance.width - dp(2)),
                max(0, instance.height - dp(2)),
            )

        layout.bind(
            pos=update_background,
            size=update_background,
        )

        # Заголовок окна
        title_label = AppLabel(
            text="Выбор времени",
            font_size=sp(17),
            color=TEXT,
            bold=True,
            halign="center",
            size_hint_y=None,
            height=dp(30),
        )

        layout.add_widget(title_label)

        prompt_label = self.create_wrapping_label(
            text="Выбери время ежедневного напоминания",
            font_size=sp(13),
            height=dp(38),
            halign="center",
            color=MUTED,
        )

        layout.add_widget(prompt_label)

        # Панель выбора часов и минут
        time_layout = BoxLayout(
            orientation="horizontal",
            spacing=dp(15),
            size_hint_y=None,
            height=dp(92),
        )

        hour_layout = BoxLayout(
            orientation="vertical",
            spacing=dp(6),
        )

        hour_layout.add_widget(
            AppLabel(
                text="Часы",
                font_size=sp(13),
                color=TEXT,
                halign="center",
                size_hint_y=None,
                height=dp(22),
            )
        )

        hour_spinner = Spinner(
            text=current_hour,
            values=HOURS,
            font_size=sp(17),
            color=TEXT,
            background_normal="",
            background_down="",
            background_color=PRIMARY_LIGHT,
            option_cls=TimeSpinnerOption,
            dropdown_cls=TimeDropDown,
        )

        hour_spinner.bind(
            text=lambda instance, value:
            selected_time.update({"hour": value})
        )

        hour_layout.add_widget(hour_spinner)

        minute_layout = BoxLayout(
            orientation="vertical",
            spacing=dp(6),
        )

        minute_layout.add_widget(
            AppLabel(
                text="Минуты",
                font_size=sp(13),
                color=TEXT,
                halign="center",
                size_hint_y=None,
                height=dp(22),
            )
        )

        minute_spinner = Spinner(
            text=current_minute,
            values=MINUTES,
            font_size=sp(17),
            color=TEXT,
            background_normal="",
            background_down="",
            background_color=PRIMARY_LIGHT,
            option_cls=TimeSpinnerOption,
            dropdown_cls=TimeDropDown,
        )

        minute_spinner.bind(
            text=lambda instance, value:
            selected_time.update({"minute": value})
        )

        minute_layout.add_widget(minute_spinner)

        time_layout.add_widget(hour_layout)
        time_layout.add_widget(minute_layout)

        layout.add_widget(time_layout)

        # Сообщение об ошибке
        error_label = self.create_wrapping_label(
            text="",
            font_size=sp(12),
            height=dp(24),
            color=ERROR,
            halign="center",
        )

        layout.add_widget(error_label)

        # Кнопки управления
        buttons_layout = BoxLayout(
            orientation="horizontal",
            spacing=dp(10),
            size_hint_y=None,
            height=dp(44),
        )

        confirm_button = RoundedButton(
            text="Применить",
            variant="primary",
            font_size=sp(13),
        )

        cancel_button = RoundedButton(
            text="Отмена",
            variant="secondary",
            font_size=sp(13),
        )

        buttons_layout.add_widget(confirm_button)
        buttons_layout.add_widget(cancel_button)

        layout.add_widget(buttons_layout)

        popup = Popup(
            title="",
            title_size=0,
            separator_height=0,
            background="",
            background_color=(0, 0, 0, 0),
            content=layout,
            size_hint=(0.88, None),
            height=dp(300),
            auto_dismiss=False,
        )

        def confirm_time(instance):
            """Применяет выбранное время."""

            new_time = (
                f"{selected_time['hour']}:"
                f"{selected_time['minute']}"
            )

            try:
                validate_time(new_time)

                self.reminder_time = new_time
                self.time_button.text = new_time

                self.status_label.text = (
                    "Время изменено. Не забудь сохранить настройки."
                )
                self.status_label.color = PRIMARY

                popup.dismiss()

            except ValueError as error:
                error_label.text = str(error)

        confirm_button.bind(
            on_release=confirm_time
        )

        cancel_button.bind(
            on_release=lambda instance: popup.dismiss()
        )

        popup.open()

    def save_settings(self, instance):
        """Проверяет и сохраняет настройки приложения."""

        settings = {
            "reminder_enabled": self.reminder_enabled,
            "reminder_time": self.reminder_time,
        }

        try:
            self.app.storage.save_settings(settings)

            self.app.reminder_service.update_settings()

            self.status_label.text = (
                "Настройки успешно сохранены!"
            )
            self.status_label.color = PRIMARY

        except (ValueError, OSError) as error:
            self.status_label.text = str(error)
            self.status_label.color = ERROR
