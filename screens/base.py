
"""
Базовый модуль экранов приложения.

Содержит общий класс экранов и нижнюю панель навигации
с контурными иконками и анимированным индикатором.
"""

from pathlib import Path

from kivy.animation import Animation
from kivy.clock import Clock
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.properties import ListProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen
from kivy.uix.widget import Widget

from screens.theme import (
    BG,
    SURFACE,
    TEXT,
    MUTED,
    PRIMARY,
    PRIMARY_LIGHT,
    AppLabel,
)

class NavigationIndicator(Widget):
    """Скруглённая подложка активной вкладки."""

    def __init__(self, **kwargs):
        kwargs.setdefault("size_hint", (None, None))
        super().__init__(**kwargs)

        with self.canvas:
            Color(*PRIMARY_LIGHT)
            self.background = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[dp(15)],
            )

        self.bind(
            pos=self._update_background,
            size=self._update_background,
        )

    def _update_background(self, *args):
        """Обновляет геометрию подложки."""

        self.background.pos = self.pos
        self.background.size = self.size

class NavigationIcon(Label):
    """Чёткая масштабируемая иконка из Material Design Icons."""

    FONT_PATH = (
        Path(__file__).resolve().parent.parent
        / "assets"
        / "fonts"
        / "materialdesignicons-webfont.ttf"
    )

    ICONS = {
        "home": chr(0xF02DC),
        "history": chr(0xF02DA),
        "statistics": chr(0xF0128),
        "settings": chr(0xF0493),
    }

    icon_color = ListProperty(MUTED)

    def __init__(self, icon_type, **kwargs):
        kwargs.setdefault("size_hint", (None, None))

        super().__init__(
            text=self.ICONS[icon_type],
            font_name=str(self.FONT_PATH),
            font_size=sp(34),
            color=kwargs.pop("icon_color", MUTED),
            halign="center",
            valign="middle",
            **kwargs,
        )

        self.icon_type = icon_type
        self.icon_color = self.color

        self.bind(
            size=self._update_text_size,
            icon_color=self._update_color,
        )

    def _update_text_size(self, *args):
        """Обновляет область центрирования иконки."""

        self.text_size = self.size

    def _update_color(self, *args):
        """Обновляет цвет иконки."""

        self.color = self.icon_color

class NavigationItem(FloatLayout):
    """Одна вкладка навигационной панели."""

    def __init__(
        self,
        title,
        icon_type,
        active=False,
        on_select=None,
        **kwargs,
    ):
        kwargs.setdefault("size_hint", (None, None))
        super().__init__(**kwargs)

        self.on_select = on_select

        # Создаём прозрачную область нажатия
        self.button = Button(
            text="",
            background_normal="",
            background_down="",
            background_color=(0, 0, 0, 0),
        )

        self.button.bind(
            on_release=self._on_release,
        )

        self.add_widget(self.button)

        # Создаём иконку
        self.icon = NavigationIcon(
            icon_type=icon_type,
            icon_color=PRIMARY if active else MUTED,
        )

        self.add_widget(self.icon)
        
        # Создаём подпись с фиксированными размерами
        self.label = Label(
            text=title,
            size_hint=(None, None),
            color=PRIMARY if active else MUTED,
            font_size=sp(10),
            bold=active,
            halign="center",
            valign="middle",
        )

        self.add_widget(self.label)

        self.bind(
            pos=self._update_layout,
            size=self._update_layout,
        )
    
    def _update_layout(self, *args):
        """Размещает иконку сверху, а подпись снизу."""

        self.button.pos = self.pos
        self.button.size = self.size

        # Иконка в верхней части вкладки
        icon_width = dp(38)
        icon_height = dp(36)

        self.icon.size = (icon_width, icon_height)
        self.icon.pos = (
            self.x + (self.width - icon_width) / 2,
            self.y + dp(34),
        )

        # Подпись в нижней части вкладки
        label_height = dp(20)

        self.label.size = (
            self.width,
            label_height,
        )

        self.label.pos = (
            self.x,
            self.y + dp(15),
        )

        self.label.text_size = self.label.size

    def _on_release(self, instance):
        """Обрабатывает нажатие на вкладку."""

        if self.on_select is not None:
            self.on_select()

    def set_active(self, active):
        """Обновляет цвет и состояние вкладки."""

        color = PRIMARY if active else MUTED

        self.icon.icon_color = color
        self.label.color = color
        self.label.bold = active


class NavigationBar(FloatLayout):
    """Нижняя панель с перемещающимся индикатором."""

    ITEMS = (
        ("Главная", "home", "home"),
        ("История", "history", "history"),
        ("Статистика", "statistics", "statistics"),
        ("Настройки", "settings", "settings"),
    )

    def __init__(self, active_index, on_select, **kwargs):
        super().__init__(**kwargs)

        self.active_index = active_index
        self.on_select = on_select
        self.items = []

        # Рисуем белый фон панели
        with self.canvas.before:
            Color(*SURFACE)
            self.background = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[dp(20)],
            )

        self.bind(
            pos=self._update_layout,
            size=self._update_layout,
        )

        # Создаём подложку активной вкладки
        self.indicator = NavigationIndicator()
        self.add_widget(self.indicator)

        # Создаём вкладки
        for index, (title, screen_name, icon_type) in enumerate(
            self.ITEMS
        ):
            item = NavigationItem(
                title=title,
                icon_type=icon_type,
                active=index == active_index,
                on_select=lambda name=screen_name: self.on_select(name),
            )

            self.items.append(item)
            self.add_widget(item)

        self._update_layout()

    def _update_layout(self, *args):
        """Располагает вкладки и индикатор."""

        if not self.items or self.width <= 0:
            return

        segment_width = self.width / len(self.items)

        for index, item in enumerate(self.items):
            item.pos = (
                self.x + index * segment_width,
                self.y,
            )

            item.size = (
                segment_width,
                self.height,
            )

        self.indicator.size = (
            segment_width - dp(10),
            self.height - dp(10),
        )

        self.indicator.y = self.y + dp(5)
        self.indicator.x = (
            self.x
            + self.active_index * segment_width
            + dp(5)
        )

        self.background.pos = self.pos
        self.background.size = self.size

    def animate_to(self, target_index, start_index=None):
        """Плавно перемещает индикатор к выбранной вкладке."""

        if self.width <= 0:
            return

        segment_width = self.width / len(self.items)

        if start_index is not None:
            start_index = max(
                0,
                min(start_index, len(self.items) - 1),
            )

            self.indicator.x = (
                self.x
                + start_index * segment_width
                + dp(5)
            )

        target_x = (
            self.x
            + target_index * segment_width
            + dp(5)
        )

        # Обновляем оформление вкладок
        for index, item in enumerate(self.items):
            item.set_active(index == target_index)

        # Запускаем анимацию перемещения подложки
        Animation.cancel_all(self.indicator, "x")

        Animation(
            x=target_x,
            duration=0.28,
            t="out_cubic",
        ).start(self.indicator)

        self.active_index = target_index


class BaseScreen(Screen):
    """Базовый класс для экранов приложения."""

    NAVIGATION_ITEMS = NavigationBar.ITEMS

    NAVIGATION_INDEX = {
        screen_name: index
        for index, (title, screen_name, icon_type)
        in enumerate(NAVIGATION_ITEMS)
    }

    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)

        # Сохраняем ссылку на главное приложение
        self.app = app

        # Определяем позицию текущего раздела
        self.navigation_index = self.NAVIGATION_INDEX.get(
            self.name,
            0,
        )

        # Создаём основную вертикальную компоновку
        self.root_layout = BoxLayout(
            orientation="vertical",
            spacing=dp(14),
            padding=(dp(18), dp(18), dp(18), dp(12)),
        )

        # Добавляем общий фон экрана
        with self.root_layout.canvas.before:
            Color(*BG)
            self._background = RoundedRectangle(
                pos=self.root_layout.pos,
                size=self.root_layout.size,
            )

        self.root_layout.bind(
            pos=self._update_background,
            size=self._update_background,
        )

        # Создаём область содержимого экрана
        self.content_layout = BoxLayout(
            orientation="vertical",
            spacing=dp(12),
        )

        self.root_layout.add_widget(self.content_layout)

        # Добавляем нижнюю панель навигации
        self.navigation_bar = self.create_navigation()
        self.root_layout.add_widget(self.navigation_bar)

        self.add_widget(self.root_layout)

        # Подготавливаем анимацию при открытии экрана
        self.bind(
            on_pre_enter=self._animate_navigation,
        )

    def _update_background(self, *args):
        """Обновляет размеры фонового элемента."""

        self._background.pos = self.root_layout.pos
        self._background.size = self.root_layout.size

    def create_navigation(self) -> NavigationBar:
        """Создаёт нижнюю панель навигации."""

        return NavigationBar(
            active_index=self.navigation_index,
            on_select=self.change_screen,
            size_hint_y=None,
            height=dp(82),
        )

    def _animate_navigation(self, *args):
        """Запускает перемещение индикатора после компоновки экрана."""

        Clock.schedule_once(
            self._start_navigation_animation,
            0,
        )

    def _start_navigation_animation(self, dt):
        """Запускает анимацию после расчёта размеров панели."""

        if self.navigation_bar.width <= 0:
            Clock.schedule_once(
                self._start_navigation_animation,
                0.05,
            )
            return

        previous_index = getattr(
            self.app,
            "_previous_navigation_index",
            None,
        )

        if previous_index is not None:
            self.navigation_bar.animate_to(
                self.navigation_index,
                start_index=previous_index,
            )

        self.app._previous_navigation_index = (
            self.navigation_index
        )

    def change_screen(self, screen_name: str) -> None:
        """Переключает текущий экран приложения."""

        # Запоминаем вкладку, с которой выполняется переход
        self.app._previous_navigation_index = (
            self.navigation_index
        )

        self.app.screen_manager.current = screen_name

    def add_page_title(self, title: str) -> None:
        """Добавляет заголовок текущего экрана."""

        label = AppLabel(
            text=title,
            font_size=sp(25),
            bold=True,
            color=TEXT,
            size_hint_y=None,
            height=dp(48),
        )

        self.content_layout.add_widget(label)
