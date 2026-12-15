
"""
Единая тема оформления приложения «Дневник настроения».

Содержит цветовую палитру и базовые стилизованные компоненты.
"""

from kivy.metrics import dp, sp
from kivy.properties import ListProperty, NumericProperty, StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.graphics import Color, RoundedRectangle


# Основная палитра приложения
BG = (0.965, 0.957, 0.945, 1)
SURFACE = (1, 1, 1, 1)

TEXT = (0.16, 0.15, 0.22, 1)
MUTED = (0.48, 0.47, 0.53, 1)

PRIMARY = (0.475, 0.408, 0.847, 1)
PRIMARY_LIGHT = (0.91, 0.89, 0.98, 1)

PEACH = (0.90, 0.60, 0.51, 1)
GREEN = (0.42, 0.68, 0.57, 1)

BORDER = (0.90, 0.88, 0.91, 1)
ERROR = (0.78, 0.32, 0.34, 1)


class AppLabel(Label):
    """Текстовая метка в едином стиле приложения."""

    def __init__(self, **kwargs):
        kwargs.setdefault("color", TEXT)
        kwargs.setdefault("font_size", sp(14))
        kwargs.setdefault("halign", "left")
        kwargs.setdefault("valign", "middle")
        super().__init__(**kwargs)


class RoundedPanel(BoxLayout):
    """Панель со скруглённым фоном."""

    bg_color = ListProperty(SURFACE)
    radius = NumericProperty(dp(20))

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        with self.canvas.before:
            self._background_color = Color(*self.bg_color)
            self._background = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[self.radius],
            )

        self.bind(
            pos=self._update_background,
            size=self._update_background,
            bg_color=self._update_color,
            radius=self._update_background,
        )

    def _update_background(self, *args):
        self._background.pos = self.pos
        self._background.size = self.size
        self._background.radius = [self.radius]

    def _update_color(self, *args):
        self._background_color.rgba = self.bg_color


class RoundedButton(Button):
    """Кнопка со скруглённым фоном и вариантами оформления."""

    variant = StringProperty("primary")
    radius = NumericProperty(dp(14))

    def __init__(self, **kwargs):
        kwargs.setdefault("background_normal", "")
        kwargs.setdefault("background_down", "")
        kwargs.setdefault("background_color", (0, 0, 0, 0))
        kwargs.setdefault("font_size", sp(14))
        kwargs.setdefault("bold", True)

        super().__init__(**kwargs)

        with self.canvas.before:
            self._background_color = Color(*self._get_background_color())
            self._background = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[self.radius],
            )

        self.bind(
            pos=self._update_background,
            size=self._update_background,
            radius=self._update_background,
            variant=self._update_style,
            state=self._update_style,
            disabled=self._update_style,
        )

        self._update_style()

    def _get_background_color(self):
        if self.disabled:
            return BORDER

        if self.variant == "primary":
            return PRIMARY

        if self.variant == "secondary":
            return PRIMARY_LIGHT

        if self.variant == "nav_active":
            return PRIMARY_LIGHT

        if self.variant == "nav":
            return (0, 0, 0, 0)

        if self.variant == "danger":
            return ERROR

        return SURFACE

    def _get_text_color(self):
        if self.disabled:
            return MUTED

        if self.variant in ("primary", "danger"):
            return SURFACE

        if self.variant in ("secondary", "nav_active"):
            return PRIMARY

        if self.variant == "nav":
            return MUTED

        return TEXT

    def _update_background(self, *args):
        self._background.pos = self.pos
        self._background.size = self.size
        self._background.radius = [self.radius]

    def _update_style(self, *args):
        self._background_color.rgba = self._get_background_color()
        self.color = self._get_text_color()

        if self.state == "down" and not self.disabled:
            self._background_color.a = 0.78
        else:
            self._background_color.a = self._get_background_color()[3]
