
"""
Общие компоненты текстовых элементов приложения.

Содержит надпись с автоматическим переносом текста
и возможностью динамического изменения высоты.
"""

from kivy.metrics import dp
from kivy.uix.label import Label


class WrappingLabel(Label):
    """Надпись с автоматическим переносом текста."""

    def __init__(
        self,
        auto_height=False,
        min_height=None,
        **kwargs,
    ):
        if min_height is None:
            min_height = kwargs.get("height", dp(32))

        kwargs.setdefault("size_hint_y", None)
        kwargs.setdefault("height", min_height)

        super().__init__(**kwargs)

        self.auto_height = auto_height
        self.min_height = min_height

        # Ограничиваем текст шириной доступной области
        self.bind(
            width=self.update_text_size,
        )

        if self.auto_height:
            self.bind(
                texture_size=self.update_height,
            )

    def update_text_size(self, instance, width):
        """Настраивает перенос текста по ширине."""

        self.text_size = (width, None)

    def update_height(self, instance, texture_size):
        """Подстраивает высоту под количество строк."""

        if not self.auto_height:
            return

        if self.opacity:
            self.height = max(
                self.min_height,
                texture_size[1],
            )
        else:
            self.height = 0
