
"""
Общие компоненты полей ввода приложения.

Содержит поле комментария с ограничением длины,
а также контейнер с рамкой и подсветкой при фокусе.
"""

from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp
from kivy.properties import ListProperty, NumericProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput

from screens.theme import (
    TEXT,
    MUTED,
    PRIMARY,
    BORDER,
    SURFACE,
)
from validation import MAX_COMMENT_LENGTH


class CommentInput(TextInput):
    """Поле ввода комментария с ограничением длины."""

    def __init__(self, lock_text_color=False, **kwargs):
        kwargs.setdefault("foreground_color", TEXT)
        kwargs.setdefault("hint_text_color", MUTED)
        kwargs.setdefault("cursor_color", PRIMARY)
        kwargs.setdefault("cursor_width", dp(2))
        kwargs.setdefault("cursor_blink", True)
        kwargs.setdefault(
            "selection_color",
            (0.78, 0.73, 0.94, 0.55),
        )
        kwargs.setdefault("background_normal", "")
        kwargs.setdefault("background_active", "")
        kwargs.setdefault("background_color", (0, 0, 0, 0))
        kwargs.setdefault(
            "padding",
            [dp(12), dp(12), dp(12), dp(12)],
        )
        kwargs.setdefault("readonly", False)
        kwargs.setdefault("disabled", False)

        super().__init__(**kwargs)

        self.lock_text_color = lock_text_color
        self._locked_text_color = list(self.foreground_color)

        if self.lock_text_color:
            self.bind(
                foreground_color=self._update_text_color,
            )

    def _update_text_color(self, instance, color):
        """Сохраняет первоначальный цвет текста."""

        if list(color) != self._locked_text_color:
            self.foreground_color = self._locked_text_color

    def on_touch_down(self, touch):
        """Активирует поле при нажатии."""

        if self.collide_point(*touch.pos):
            self.focus = True

        return super().on_touch_down(touch)

    def insert_text(self, substring, from_undo=False):
        """Ограничивает длину вводимого комментария."""

        if from_undo:
            return super().insert_text(
                substring,
                from_undo=from_undo,
            )

        selected_length = len(self.selection_text)
        current_length = len(self.text) - selected_length

        available = max(
            0,
            MAX_COMMENT_LENGTH - current_length,
        )

        substring = substring[:available]

        return super().insert_text(
            substring,
            from_undo=from_undo,
        )


class FocusBorderPanel(BoxLayout):
    """Контейнер с рамкой, меняющей цвет при фокусе поля ввода."""

    border_color = ListProperty(BORDER)
    surface_color = ListProperty(SURFACE)
    radius = NumericProperty(dp(14))
    border_width = NumericProperty(dp(1))

    def __init__(self, **kwargs):
        kwargs.setdefault("orientation", "vertical")
        kwargs.setdefault("padding", dp(1))

        super().__init__(**kwargs)

        with self.canvas.before:
            self.border_instruction = Color(*self.border_color)
            self.border_shape = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[(self.radius, self.radius)] * 4,
            )

            self.surface_instruction = Color(*self.surface_color)
            self.surface_shape = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[
                    (self.radius - self.border_width,) * 2
                ] * 4,
            )

        self.bind(
            pos=self.update_canvas,
            size=self.update_canvas,
            border_color=self.update_canvas,
            surface_color=self.update_canvas,
            radius=self.update_canvas,
            border_width=self.update_canvas,
        )

    def update_canvas(self, *args):
        """Обновляет фон и рамку контейнера."""

        self.border_shape.pos = self.pos
        self.border_shape.size = self.size
        self.border_shape.radius = [(self.radius, self.radius)] * 4
        self.border_instruction.rgba = self.border_color

        inset = self.border_width

        self.surface_shape.pos = (
            self.x + inset,
            self.y + inset,
        )
        self.surface_shape.size = (
            max(0, self.width - inset * 2),
            max(0, self.height - inset * 2),
        )

        inner_radius = max(0, self.radius - inset)
        self.surface_shape.radius = [
            (inner_radius, inner_radius)
        ] * 4

        self.surface_instruction.rgba = self.surface_color

    def watch_focus(self, text_input):
        """Подключает изменение цвета рамки к фокусу поля."""

        text_input.bind(focus=self.update_focus)
        self.update_focus(text_input, text_input.focus)

    def update_focus(self, instance, focused):
        """Подсвечивает рамку при активном поле ввода."""

        self.border_color = PRIMARY if focused else BORDER
