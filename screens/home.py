
"""
Модуль главного экрана приложения.

Обеспечивает создание и редактирование записей
о настроении за текущую календарную дату.
"""

from datetime import date
from pathlib import Path

from kivy.animation import Animation
from kivy.clock import Clock
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.behaviors import ToggleButtonBehavior
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.image import Image
from kivy.uix.scrollview import ScrollView

from screens.base import BaseScreen
from screens.components.cards import CardPanel
from screens.components.inputs import (
    CommentInput,
    FocusBorderPanel,
)
from screens.theme import (
    TEXT,
    MUTED,
    SURFACE,
    PRIMARY,
    PRIMARY_LIGHT,
    GREEN,
    BORDER,
    AppLabel,
    RoundedButton,
)
from validation import MAX_COMMENT_LENGTH


MOOD_LABELS = {
    1: "Очень плохо",
    2: "Плохо",
    3: "Нейтрально",
    4: "Хорошо",
    5: "Отлично",
}

IMAGES_DIR = (
    Path(__file__).resolve().parent.parent
    / "assets"
    / "images"
)


class MoodChoice(ToggleButtonBehavior, BoxLayout):
    """Кнопка выбора настроения с изображением Fluent Emoji."""

    def __init__(self, mood_value, title, callback, **kwargs):
        kwargs.setdefault("orientation", "vertical")
        kwargs.setdefault("size_hint_y", None)
        kwargs.setdefault("height", dp(104))
        kwargs.setdefault("padding", (dp(3), dp(4)))
        kwargs.setdefault("spacing", dp(2))

        super().__init__(**kwargs)

        self.mood_value = mood_value
        self.group = "mood"
        self.allow_no_selection = False

        # Фон кнопки
        with self.canvas.before:
            self._border_color = Color(*BORDER)
            self._border = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[dp(14)],
            )

            self._background_color = Color(*SURFACE)
            self._background = RoundedRectangle(
                pos=(self.x + dp(1), self.y + dp(1)),
                size=(self.width - dp(2), self.height - dp(2)),
                radius=[dp(13)],
            )

        self.bind(
            pos=self._update_background,
            size=self._update_background,
            state=self._update_style,
        )

        # Область изображения
        image_container = AnchorLayout(
            anchor_x="center",
            anchor_y="center",
            size_hint=(1, 1),
        )

        image_path = IMAGES_DIR / f"{mood_value}.png"

        self.mood_image = Image(
            source=str(image_path),
            size_hint=(None, None),
            size=(dp(52), dp(52)),
            fit_mode="contain",
            mipmap=True,
        )

        image_container.add_widget(self.mood_image)
        self.add_widget(image_container)

        # Подпись под изображением
        self.label = AppLabel(
            text=title,
            font_size=sp(9),
            color=TEXT,
            halign="center",
            valign="middle",
            size_hint=(1, None),
            height=dp(30),
        )

        self.label.bind(
            size=lambda instance, value: setattr(
                instance,
                "text_size",
                value,
            )
        )

        self.add_widget(self.label)

        self.bind(
            on_release=lambda instance: callback(mood_value)
        )

        self._update_background()
        self._update_style()

    def _update_background(self, *args):
        """Обновляет геометрию фона кнопки."""

        self._border.pos = self.pos
        self._border.size = self.size

        self._background.pos = (
            self.x + dp(1),
            self.y + dp(1),
        )

        self._background.size = (
            max(0, self.width - dp(2)),
            max(0, self.height - dp(2)),
        )

    def _update_style(self, *args):
        """Обновляет оформление выбранной оценки."""

        is_selected = self.state == "down"

        if is_selected:
            self._background_color.rgba = PRIMARY_LIGHT
            self._border_color.rgba = PRIMARY
        else:
            self._background_color.rgba = SURFACE
            self._border_color.rgba = BORDER

    def set_active(self, active):
        """Устанавливает состояние выбора."""

        self.state = "down" if active else "normal"


class HomeScreen(BaseScreen):
    """Главный экран создания и редактирования записи."""

    def __init__(self, app, **kwargs):
        super().__init__(app, **kwargs)

        self.selected_mood = None

        # Переносим содержимое в прокручиваемую область
        self.root_layout.remove_widget(self.content_layout)

        self.scroll_view = ScrollView(
            size_hint=(1, 1),
            do_scroll_x=False,
            do_scroll_y=True,
            bar_width=dp(3),
            scroll_type=["bars", "content"],
        )

        self.content_layout.size_hint_y = None
        self.content_layout.bind(
            minimum_height=self.content_layout.setter("height")
        )

        self.scroll_view.add_widget(self.content_layout)

        # Оставляем нижнюю навигацию неподвижной
        self.root_layout.add_widget(
            self.scroll_view,
            index=1,
        )

        # Заголовок страницы
        self.add_page_title("Дневник настроения")

        # Дата
        self.date_label = AppLabel(
            text="",
            font_size=sp(13),
            color=MUTED,
            size_hint_y=None,
            height=dp(24),
        )

        self.content_layout.add_widget(self.date_label)

        # Карточка выбора настроения
        self.mood_card = CardPanel(
            height=dp(218),
        )

        self.mood_card.add_widget(
            AppLabel(
                text="Как прошёл твой день?",
                font_size=sp(19),
                bold=True,
                size_hint_y=None,
                height=dp(30),
            )
        )

        self.mood_card.add_widget(
            AppLabel(
                text="Выбери смайлик, который лучше всего тебя описывает",
                font_size=sp(11),
                color=MUTED,
                size_hint_y=None,
                height=dp(30),
            )
        )

        # Панель пяти оценок
        mood_layout = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(104),
            spacing=dp(5),
        )

        mood_options = [
            (1, "Очень\nплохо"),
            (2, "Плохо"),
            (3, "Нейтрально"),
            (4, "Хорошо"),
            (5, "Отлично"),
        ]

        self.mood_buttons = {}

        for mood_value, mood_title in mood_options:
            button = MoodChoice(
                mood_value=mood_value,
                title=mood_title,
                callback=self.select_mood,
                size_hint_x=1,
            )

            self.mood_buttons[mood_value] = button
            mood_layout.add_widget(button)

        self.mood_card.add_widget(mood_layout)
        self.content_layout.add_widget(self.mood_card)

        # Карточка комментария
        self.comment_card = CardPanel(
            height=dp(270),
        )

        # Заголовок карточки комментария
        self.comment_card.add_widget(
            AppLabel(
                text="Расскажи, что сегодня произошло",
                font_size=sp(16),
                bold=True,
                halign="left",
                size_hint_y=None,
                height=dp(34),
            )
        )

        # Показываем выбранную оценку
        self.mood_summary = AppLabel(
            text="Твоя оценка: не выбрана",
            font_size=sp(12),
            color=PRIMARY,
            size_hint_y=None,
            height=dp(18),
        )

        self.comment_card.add_widget(self.mood_summary)

        self.comment_card.add_widget(
            AppLabel(
                text="Можешь записать всё, что хочется сохранить в памяти",
                font_size=sp(11),
                color=MUTED,
                size_hint_y=None,
                height=dp(18),
            )
        )

        # Контейнер поля комментария
        self.comment_container = FocusBorderPanel(
            size_hint_y=None,
            height=dp(120),
            padding=dp(1),
            radius=dp(13),
            border_width=dp(1),
        )

        self.comment_input = CommentInput(
            hint_text="Напиши несколько слов о своём дне...",
            multiline=True,
            font_size=sp(13),
            size_hint=(1, 1),
            lock_text_color=True,
        )

        self.comment_container.add_widget(self.comment_input)

        # Подсветка рамки при фокусе
        self.comment_container.watch_focus(
            self.comment_input
        )

        self.comment_card.add_widget(self.comment_container)

        # Счётчик символов
        self.comment_counter = AppLabel(
            text=f"0 / {MAX_COMMENT_LENGTH}",
            font_size=sp(11),
            color=MUTED,
            size_hint_y=None,
            height=dp(17),
            halign="right",
        )

        self.comment_input.bind(
            text=self.update_comment_counter
        )

        self.comment_card.add_widget(self.comment_counter)
        self.content_layout.add_widget(self.comment_card)

        # Кнопка сохранения
        self.save_button = RoundedButton(
            text="Сохранить запись",
            variant="primary",
            font_size=sp(15),
            size_hint_y=None,
            height=dp(52),
        )

        self.save_button.bind(
            on_release=self.save_entry
        )

        self.content_layout.add_widget(self.save_button)

        # Сообщения о результате операции
        self.status_label = AppLabel(
            text="",
            font_size=sp(12),
            color=MUTED,
            size_hint_y=None,
            height=dp(30),
            halign="center",
        )

        self.content_layout.add_widget(self.status_label)

    def on_pre_enter(self, *args):
        """Обновляет данные при открытии главного экрана."""

        self.load_today_entry()

        # При открытии главного экрана показываем выбор настроения
        Clock.schedule_once(
            lambda dt: setattr(self.scroll_view, "scroll_y", 1),
            0,
        )

    def select_mood(self, mood_value: int) -> None:
        """Обновляет оценку и прокручивает экран к комментарию."""

        button = self.mood_buttons[mood_value]

        if button.state != "down":
            self.selected_mood = None
            self.mood_summary.text = "Твоя оценка: не выбрана"
            return

        self.selected_mood = mood_value

        self.mood_summary.text = (
            f"Твоя оценка: {MOOD_LABELS[mood_value].lower()}"
        )

        self.status_label.text = ""

        # Даём Kivy обновить расположение элементов перед прокруткой
        Clock.schedule_once(
            lambda dt: self.scroll_view.scroll_to(
                self.comment_card,
                padding=dp(12),
                animate=True,
            ),
            0.08,
        )

    def return_to_mood(self) -> None:
        """Плавно возвращает пользователя к выбору оценки."""

        Animation.cancel_all(self.scroll_view, "scroll_y")

        Animation(
            scroll_y=1,
            duration=0.4,
            t="out_cubic",
        ).start(self.scroll_view)

    def update_comment_counter(self, instance, text: str) -> None:
        """Обновляет счётчик символов комментария."""

        self.comment_counter.text = (
            f"{len(text)} / {MAX_COMMENT_LENGTH}"
        )

    def load_today_entry(self) -> None:
        """Загружает существующую запись за сегодняшний день."""

        today = date.today()

        self.date_label.text = (
            f"Сегодня: {today.strftime('%d.%m.%Y')}"
        )

        entry = self.app.storage.get_entry_by_date(
            today.isoformat()
        )

        # Сбрасываем состояние формы
        self.selected_mood = None
        self.comment_input.text = ""

        for button in self.mood_buttons.values():
            button.set_active(False)

        if entry is not None:
            # Загружаем оценку и комментарий
            self.selected_mood = entry.mood
            self.comment_input.text = entry.comment

            self.mood_buttons[entry.mood].set_active(True)

            self.mood_summary.text = (
                f"Твоя оценка: {MOOD_LABELS[entry.mood].lower()}"
            )

            self.save_button.text = "Обновить запись"

            self.status_label.text = (
                "Сегодняшняя запись загружена для редактирования"
            )
            self.status_label.color = MUTED

        else:
            self.mood_summary.text = "Твоя оценка: не выбрана"
            self.save_button.text = "Сохранить запись"
            self.status_label.text = ""
            self.status_label.color = MUTED

        self.update_comment_counter(
            self.comment_input,
            self.comment_input.text,
        )

    def save_entry(self, instance) -> None:
        """Создаёт новую запись или обновляет существующую."""

        if self.selected_mood is None:
            self.status_label.text = (
                "Сначала выбери оценку настроения"
            )
            self.status_label.color = PRIMARY

            self.return_to_mood()
            return

        comment = self.comment_input.text

        try:
            self.app.storage.save_entry(
                mood=self.selected_mood,
                comment=comment,
                entry_date=date.today().isoformat(),
            )

            # Обновляем состояние Android-напоминаний
            self.app.reminder_service.update_settings()
            
            self.status_label.text = (
                "Запись успешно сохранена!"
            )
            self.status_label.color = GREEN

            self.save_button.text = "Обновить запись"

        except (ValueError, OSError) as error:
            self.status_label.text = str(error)
            self.status_label.color = MUTED
