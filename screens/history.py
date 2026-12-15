
"""
Модуль экрана истории записей.

Обеспечивает просмотр, редактирование и удаление
записей дневника настроения.
"""

from datetime import date
from pathlib import Path

from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.image import Image
from kivy.uix.behaviors import ToggleButtonBehavior

from screens.components.cards import CardPanel
from screens.components.inputs import (
    CommentInput,
    FocusBorderPanel,
)
from screens.base import BaseScreen
from screens.theme import (
    TEXT,
    MUTED,
    SURFACE,
    PRIMARY,
    PRIMARY_LIGHT,
    GREEN,
    BORDER,
    ERROR,
    AppLabel,
    RoundedButton,
)
from validation import MAX_COMMENT_LENGTH


MOOD_NAMES = {
    1: "Очень плохо",
    2: "Плохо",
    3: "Нейтрально",
    4: "Хорошо",
    5: "Отлично",
}

MOOD_COLORS = {
    1: (0.82, 0.43, 0.46, 1),
    2: (0.88, 0.59, 0.51, 1),
    3: (0.65, 0.64, 0.68, 1),
    4: GREEN,
    5: PRIMARY,
}

IMAGES_DIR = (
    Path(__file__).resolve().parent.parent
    / "assets"
    / "images"
)


class MoodOption(ToggleButtonBehavior, BoxLayout):
    """Кнопка выбора настроения с качественным изображением."""

    def __init__(self, image_path, **kwargs):
        kwargs.setdefault("orientation", "vertical")
        kwargs.setdefault("padding", dp(3))
        kwargs.setdefault("group", "edit_mood")

        super().__init__(**kwargs)
        self.allow_no_selection = False

        with self.canvas.before:
            self._background_color = Color(*SURFACE)
            self._background = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[dp(12)],
            )

        self.bind(
            pos=self._update_background,
            size=self._update_background,
            state=self._update_selection,
        )

        self.add_widget(
            Image(
                source=image_path,
                fit_mode="contain",
                mipmap=True,
                size_hint=(1, 1),
            )
        )

        self._update_selection()

    def _update_background(self, *args):
        self._background.pos = self.pos
        self._background.size = self.size

    def _update_selection(self, *args):
        self._background_color.rgba = (
            PRIMARY_LIGHT if self.state == "down" else SURFACE
        )


class HistoryScreen(BaseScreen):
    """Экран просмотра истории записей."""

    def __init__(self, app, **kwargs):
        super().__init__(app, **kwargs)

        self.add_page_title("История записей")

        self.scroll_view = ScrollView(
            size_hint=(1, 1),
            do_scroll_x=False,
            do_scroll_y=True,
            bar_width=dp(3),
            scroll_type=["bars", "content"],
        )

        self.history_list = GridLayout(
            cols=1,
            spacing=dp(12),
            size_hint_y=None,
            padding=(dp(4), dp(8)),
        )

        self.history_list.bind(
            minimum_height=self.history_list.setter("height")
        )

        self.scroll_view.add_widget(self.history_list)
        self.content_layout.add_widget(self.scroll_view)

    def on_pre_enter(self, *args):
        """Обновляет историю при открытии экрана."""

        self.refresh_history()

    def refresh_history(self):
        """Перестраивает список карточек истории."""

        self.history_list.clear_widgets()

        entries = self.app.storage.get_all_entries()

        if not entries:
            self.show_empty_state()
            return

        for entry in entries:
            self.history_list.add_widget(
                self.create_entry_card(entry)
            )

    def show_empty_state(self):
        """Показывает сообщение при отсутствии записей."""

        empty_card = CardPanel(
            padding=(dp(16), dp(22)),
            spacing=dp(8),
        )

        empty_card.add_widget(
            AppLabel(
                text="Пока здесь пусто",
                font_size=sp(18),
                bold=True,
                halign="center",
                size_hint_y=None,
                height=dp(32),
            )
        )

        empty_card.add_widget(
            AppLabel(
                text="Твои записи о настроении появятся здесь",
                font_size=sp(13),
                color=MUTED,
                halign="center",
                size_hint_y=None,
                height=dp(28),
            )
        )

        self.history_list.add_widget(empty_card)

    def create_entry_card(self, entry) -> BoxLayout:
        """Создаёт карточку отдельной записи."""

        card = CardPanel()

        entry_date = date.fromisoformat(entry.date)
        formatted_date = entry_date.strftime("%d.%m.%Y")

        # Заголовок с датой
        card.add_widget(
            AppLabel(
                text=formatted_date,
                font_size=sp(16),
                bold=True,
                color=TEXT,
                size_hint_y=None,
                height=dp(27),
            )
        )

        # Оценка настроения
        mood_layout = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(88),
            spacing=dp(12),
        )

        mood_image = Image(
            source=str(IMAGES_DIR / f"{entry.mood}.png"),
            size_hint=(None, None),
            size=(dp(84), dp(84)),
            fit_mode="contain",
            mipmap=True,
        )

        mood_layout.add_widget(mood_image)

        mood_name_container = BoxLayout(
            orientation="vertical",
            size_hint=(1, 1),
        )

        mood_name_container.add_widget(
            AppLabel(
                text=MOOD_NAMES[entry.mood],
                font_size=sp(16),
                color=MOOD_COLORS[entry.mood],
                bold=True,
                halign="center",
                valign="middle",
            )
        )

        mood_layout.add_widget(mood_name_container)

        card.add_widget(mood_layout)

        # Комментарий
        comment_title = AppLabel(
            text="Комментарий",
            font_size=sp(12),
            color=MUTED,
            size_hint_y=None,
            height=dp(19),
        )

        card.add_widget(comment_title)

        comment_text = (
            entry.comment
            if entry.comment
            else "Комментарий не добавлен"
        )

        comment_label = AppLabel(
            text=comment_text,
            font_size=sp(13),
            color=TEXT if entry.comment else MUTED,
            italic=not bool(entry.comment),
            halign="left",
            valign="top",
            size_hint_y=None,
        )

        def update_comment_layout(instance, width):
            """Подстраивает размер текста под ширину карточки."""

            instance.text_size = (width, None)

        def update_comment_height(instance, texture_size):
            """Подстраивает высоту комментария под текст."""

            instance.height = max(
                dp(20),
                texture_size[1],
            )

        comment_label.bind(
            width=update_comment_layout,
            texture_size=update_comment_height,
        )

        card.add_widget(comment_label)

        # Панель действий
        buttons_layout = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(40),
            spacing=dp(8),
        )

        edit_button = RoundedButton(
            text="Редактировать",
            variant="secondary",
            font_size=sp(12),
            size_hint=(1, None),
            height=dp(38),
        )

        edit_button.bind(
            on_release=lambda instance, current_entry=entry:
            self.open_edit_popup(current_entry)
        )

        delete_button = RoundedButton(
            text="Удалить",
            variant="danger",
            font_size=sp(12),
            size_hint=(1, None),
            height=dp(38),
        )

        delete_button.bind(
            on_release=lambda instance, entry_id=entry.id:
            self.confirm_delete(entry_id)
        )

        buttons_layout.add_widget(edit_button)
        buttons_layout.add_widget(delete_button)

        card.add_widget(buttons_layout)

        return card

    def open_edit_popup(self, entry):
        """Открывает окно редактирования записи."""

        selected_mood = {"value": entry.mood}

        layout = BoxLayout(
            orientation="vertical",
            spacing=dp(8),
            padding=[dp(14), dp(8), dp(14), dp(12)],
        )

        with layout.canvas.before:
            Color(*SURFACE)
            background = RoundedRectangle(
                pos=layout.pos,
                size=layout.size,
                radius=[dp(18)],
            )

        layout.bind(
            pos=lambda instance, value: setattr(background, "pos", value),
            size=lambda instance, value: setattr(background, "size", value),
        )

        title = AppLabel(
            text="Изменение оценки настроения",
            color=TEXT,
            font_size=sp(17),
            bold=True,
            size_hint_y=None,
            height=dp(30),
            halign="center",
        )
        layout.add_widget(title)

        mood_layout = BoxLayout(
            orientation="horizontal",
            spacing=dp(5),
            size_hint_y=None,
            height=dp(76),
        )

        for mood_value in range(1, 6):
            mood_button = MoodOption(
                image_path=str(IMAGES_DIR / f"{mood_value}.png"),
                state="down" if mood_value == entry.mood else "normal",
                size_hint=(1, 1),
            )

            def select_mood(instance, value=mood_value):
                selected_mood["value"] = value

            mood_button.bind(on_release=select_mood)
            mood_layout.add_widget(mood_button)

        layout.add_widget(mood_layout)

        comment_label = AppLabel(
            text="Комментарий",
            color=TEXT,
            font_size=sp(14),
            size_hint_y=None,
            height=dp(22),
        )
        layout.add_widget(comment_label)

        comment_container = FocusBorderPanel(
            size_hint_y=None,
            height=dp(100),
            padding=dp(1),
            radius=dp(12),
            border_width=dp(1),
        )

        comment_input = CommentInput(
            text=entry.comment or "",
            size_hint=(1, 1),
            foreground_color=(0.08, 0.07, 0.10, 1),
            cursor_color=PRIMARY,
            cursor_width=dp(2),
            cursor_blink=True,
            selection_color=(0.78, 0.73, 0.94, 0.55),
            background_normal="",
            background_active="",
            background_color=(0, 0, 0, 0),
            padding=[dp(10), dp(10), dp(10), dp(10)],
        )

        comment_container.add_widget(comment_input)

        # Подсветка рамки при фокусе
        comment_container.watch_focus(comment_input)

        layout.add_widget(comment_container)

        counter = AppLabel(
            text=f"{len(comment_input.text)}/{MAX_COMMENT_LENGTH}",
            color=MUTED,
            font_size=sp(11),
            size_hint_y=None,
            height=dp(18),
            halign="right",
        )

        comment_input.bind(
            text=lambda instance, value: setattr(
                counter,
                "text",
                f"{len(value)}/{MAX_COMMENT_LENGTH}",
            )
        )

        layout.add_widget(counter)

        status_label = AppLabel(
            text="",
            color=ERROR,
            font_size=sp(12),
            size_hint_y=None,
            height=dp(20),
            halign="center",
        )
        layout.add_widget(status_label)

        buttons_layout = BoxLayout(
            orientation="horizontal",
            spacing=dp(10),
            size_hint_y=None,
            height=dp(44),
        )

        save_button = RoundedButton(
            text="Сохранить",
            variant="primary",
        )

        cancel_button = RoundedButton(
            text="Отмена",
            variant="secondary",
        )

        buttons_layout.add_widget(save_button)
        buttons_layout.add_widget(cancel_button)
        layout.add_widget(buttons_layout)

        popup = Popup(
            title="",
            title_size=0,
            separator_height=0,
            background="",
            background_color=(0, 0, 0, 0),
            content=layout,
            size_hint=(0.9, 0.62),
            auto_dismiss=False,
        )

        def save_changes(instance):
            try:
                self.app.storage.save_entry(
                    mood=selected_mood["value"],
                    comment=comment_input.text,
                    entry_date=entry.date,
                )

                popup.dismiss()
                self.refresh_history()

            except (ValueError, OSError) as error:
                status_label.text = str(error)

        save_button.bind(on_release=save_changes)
        cancel_button.bind(on_release=lambda instance: popup.dismiss())

        popup.open()

    def confirm_delete(self, entry_id):
        """Запрашивает подтверждение удаления записи."""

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
                pos=(
                    layout.x + dp(1),
                    layout.y + dp(1),
                ),
                size=(
                    layout.width - dp(2),
                    layout.height - dp(2),
                ),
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

        # Заголовок
        title_label = AppLabel(
            text="Подтверждение удаления",
            font_size=sp(17),
            color=TEXT,
            bold=True,
            halign="center",
            valign="middle",
            size_hint_y=None,
            height=dp(30),
        )

        layout.add_widget(title_label)

        # Текст подтверждения
        message_label = AppLabel(
            text="Ты действительно хочешь удалить эту запись?",
            font_size=sp(14),
            color=TEXT,
            halign="center",
            valign="middle",
            size_hint_y=None,
            height=dp(54),
        )

        layout.add_widget(message_label)

        # Кнопки действий
        buttons_layout = BoxLayout(
            orientation="horizontal",
            spacing=dp(10),
            size_hint_y=None,
            height=dp(44),
        )

        delete_button = RoundedButton(
            text="Удалить",
            variant="danger",
            font_size=sp(13),
            size_hint=(1, None),
            height=dp(42),
        )

        cancel_button = RoundedButton(
            text="Отмена",
            variant="secondary",
            font_size=sp(13),
            size_hint=(1, None),
            height=dp(42),
        )

        buttons_layout.add_widget(delete_button)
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
            height=dp(210),
            auto_dismiss=False,
        )

        def delete_entry(instance):
            """Удаляет запись после подтверждения."""

            try:
                deleted = self.app.storage.delete_entry(entry_id)

                if not deleted:
                    message_label.text = (
                        "Запись не найдена. Возможно, она уже удалена."
                    )
                    return

                self.app.reminder_service.update_settings()
                self.refresh_history()
                popup.dismiss()

            except (ValueError, OSError) as error:
                message_label.text = str(error)

        delete_button.bind(on_release=delete_entry)

        cancel_button.bind(
            on_release=lambda instance: popup.dismiss()
        )

        popup.open()
