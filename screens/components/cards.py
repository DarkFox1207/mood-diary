
"""
Общие компоненты карточек приложения.

Содержит универсальную карточку с рамкой,
скруглёнными углами и автоматической высотой.
"""

from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp
from kivy.properties import ListProperty, NumericProperty
from kivy.uix.boxlayout import BoxLayout

from screens.theme import BORDER, SURFACE


class CardPanel(BoxLayout):
    """Универсальная карточка с рамкой и светлым фоном."""

    border_color = ListProperty(BORDER)
    surface_color = ListProperty(SURFACE)
    radius = NumericProperty(dp(18))
    border_width = NumericProperty(dp(1))

    def __init__(self, **kwargs):
        kwargs.setdefault("orientation", "vertical")
        kwargs.setdefault("size_hint_y", None)
        kwargs.setdefault("padding", (dp(16), dp(14)))
        kwargs.setdefault("spacing", dp(10))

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
                    (
                        max(0, self.radius - self.border_width),
                        max(0, self.radius - self.border_width),
                    )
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

        self.bind(minimum_height=self.setter("height"))

    def update_canvas(self, *args):
        """Обновляет положение, размер и цвета карточки."""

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
