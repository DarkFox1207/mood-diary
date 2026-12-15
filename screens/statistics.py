
"""
Модуль экрана статистики настроения.

Обеспечивает просмотр статистики за последние семь
заполненных дней, текущую календарную неделю
и выбранную пользователем календарную неделю.
"""

import calendar
from datetime import date

from kivy.clock import Clock
from kivy.core.text import Label as CoreLabel
from kivy.graphics import Color, Ellipse, Line, Rectangle
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget

from screens.base import BaseScreen
from screens.components.cards import CardPanel
from screens.theme import (
    BG,
    BORDER,
    ERROR,
    MUTED,
    PEACH,
    PRIMARY,
    PRIMARY_LIGHT,
    SURFACE,
    TEXT,
    AppLabel,
    RoundedButton,
)
from statistics_calculator import (
    calculate_statistics,
    LAST_7_FILLED_DAYS,
    CURRENT_CALENDAR_WEEK,
    SELECTED_CALENDAR_WEEK,
)


# Названия месяцев для календаря
MONTH_NAMES = [
    "Январь",
    "Февраль",
    "Март",
    "Апрель",
    "Май",
    "Июнь",
    "Июль",
    "Август",
    "Сентябрь",
    "Октябрь",
    "Ноябрь",
    "Декабрь",
]

# Сокращённые названия дней недели
WEEKDAY_NAMES = [
    "Пн",
    "Вт",
    "Ср",
    "Чт",
    "Пт",
    "Сб",
    "Вс",
]


class MoodChart(Widget):
    """Виджет комбинированной диаграммы настроения."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.chart_data = []
        self.period_start = None

        # Перерисовываем диаграмму при изменении размеров и положения
        self.bind(
            size=self.draw_chart,
            pos=self.draw_chart,
        )

    def update_chart(self, chart_data, period_start=None):
        """Обновляет данные диаграммы."""

        self.chart_data = chart_data
        self.period_start = period_start

        self.draw_chart()
        Clock.schedule_once(self.draw_chart, 0)

    def _get_chart_positions(self):
        """Подготавливает позиции для отображения дней."""

        if self.period_start is not None:
            start_date = date.fromisoformat(self.period_start)

            positions = [
                {
                    "index": index,
                    "mood": None,
                    "label": WEEKDAY_NAMES[index],
                }
                for index in range(7)
            ]

            for item in self.chart_data:
                entry_date = date.fromisoformat(item["date"])
                day_index = (entry_date - start_date).days

                # Учитываем только даты выбранной недели
                if 0 <= day_index < 7:
                    positions[day_index]["mood"] = item["mood"]

            return positions

        # Для последних заполненных дней сортируем записи по дате
        sorted_entries = sorted(
            self.chart_data,
            key=lambda item: item["date"],
        )

        positions = []

        for index, item in enumerate(sorted_entries):
            entry_date = date.fromisoformat(item["date"])

            positions.append({
                "index": index,
                "mood": item["mood"],
                "label": entry_date.strftime("%d.%m"),
            })

        return positions

    @staticmethod
    def _draw_text(text, center_x, center_y, font_size=sp(10)):
        """Рисует текстовую подпись на диаграмме."""

        text_label = CoreLabel(
            text=str(text),
            font_size=font_size,
            color=TEXT,
        )

        text_label.refresh()
        texture = text_label.texture

        Rectangle(
            texture=texture,
            pos=(
                center_x - texture.width / 2,
                center_y - texture.height / 2,
            ),
            size=texture.size,
        )

    def draw_chart(self, *args):
        """Отрисовывает столбцы, сетку и линию настроения."""

        self.canvas.clear()

        if self.width <= dp(40) or self.height <= dp(40):
            return

        positions = self._get_chart_positions()

        if not positions:
            return

        # Выделяем место для шкалы и подписей дней
        left = self.x + dp(35)
        right = self.right - dp(10)
        bottom = self.y + dp(30)
        top = self.top - dp(12)

        chart_width = right - left
        chart_height = top - bottom

        if chart_width <= 0 or chart_height <= 0:
            return

        total_positions = len(positions)
        slot_width = chart_width / total_positions

        # Определяем центры позиций на временной шкале
        chart_points = []

        for item in positions:
            index = item["index"]
            mood = item["mood"]

            x_position = left + (index + 0.5) * slot_width

            if mood is None:
                chart_points.append((index, x_position, None))
                continue

            y_position = bottom + mood * chart_height / 5

            chart_points.append(
                (index, x_position, y_position)
            )

        with self.canvas:
            # Горизонтальная сетка и подписи оценок
            Color(*BORDER)

            for mood in range(1, 6):
                y_position = bottom + mood * chart_height / 5

                Line(
                    points=[
                        left,
                        y_position,
                        right,
                        y_position,
                    ],
                    width=dp(1),
                )

                Color(*MUTED)

                self._draw_text(
                    mood,
                    self.x + dp(16),
                    y_position,
                )

                Color(*BORDER)

            # Рисуем столбцы для дней с существующими записями
            bar_width = min(
                slot_width * 0.48,
                dp(32),
            )

            for index, x_position, y_position in chart_points:
                if y_position is None:
                    continue

                mood = positions[index]["mood"]
                bar_height = mood * chart_height / 5

                Color(*PRIMARY_LIGHT)

                Rectangle(
                    pos=(
                        x_position - bar_width / 2,
                        bottom,
                    ),
                    size=(
                        bar_width,
                        bar_height,
                    ),
                )

                Color(*PRIMARY)

                Rectangle(
                    pos=(
                        x_position - bar_width / 2,
                        bottom,
                    ),
                    size=(
                        bar_width,
                        bar_height,
                    ),
                )

            # Соединяем существующие оценки, пропуская пустые дни
            Color(*PRIMARY)

            filled_points = [
                point
                for point in chart_points
                if point[2] is not None
            ]

            for first, second in zip(
                filled_points,
                filled_points[1:],
            ):
                Line(
                    points=[
                        first[1],
                        first[2],
                        second[1],
                        second[2],
                    ],
                    width=dp(2),
                )

            # Отображаем точки фактических оценок
            for _, x_position, y_position in chart_points:
                if y_position is None:
                    continue

                Color(*SURFACE)

                Ellipse(
                    pos=(
                        x_position - dp(5),
                        y_position - dp(5),
                    ),
                    size=(dp(10), dp(10)),
                )

                Color(*PRIMARY)

                Ellipse(
                    pos=(
                        x_position - dp(3),
                        y_position - dp(3),
                    ),
                    size=(dp(6), dp(6)),
                )

            # Подписи дней под диаграммой
            Color(*MUTED)

            for item in positions:
                x_position = (
                    left + (item["index"] + 0.5) * slot_width
                )

                self._draw_text(
                    item["label"],
                    x_position,
                    self.y + dp(12),
                    font_size=sp(9),
                )


class StatisticsScreen(BaseScreen):
    """Экран просмотра статистики настроения."""

    def __init__(self, app, **kwargs):
        super().__init__(app, **kwargs)

        # Текущий режим статистики
        self.current_period = LAST_7_FILLED_DAYS

        # Дата, по которой определяется выбранная неделя
        self.selected_date = date.today()

        # Добавляем заголовок экрана
        self.add_page_title("Статистика")

        # Создаём прокручиваемую область содержимого
        self.scroll_view = ScrollView(
            do_scroll_x=False,
        )

        self.stats_content = BoxLayout(
            orientation="vertical",
            spacing=dp(12),
            size_hint_x=1,
            size_hint_y=None,
            padding=(dp(5), dp(5)),
        )

        self.stats_content.bind(
            minimum_height=self.stats_content.setter("height")
        )

        self.scroll_view.add_widget(self.stats_content)
        self.content_layout.add_widget(self.scroll_view)

        # Карточка выбора периода
        period_card = CardPanel(
            spacing=dp(12),
        )

        period_card.add_widget(
            self.create_section_title("Период статистики")
        )

        self.period_buttons = {}

        period_layout = BoxLayout(
            orientation="horizontal",
            spacing=dp(6),
            size_hint_y=None,
            height=dp(46),
        )

        period_options = [
            ("7 дней", LAST_7_FILLED_DAYS),
            ("Эта неделя", CURRENT_CALENDAR_WEEK),
            ("Выбрать", SELECTED_CALENDAR_WEEK),
        ]

        for title, period in period_options:
            button = RoundedButton(
                text=title,
                font_size=sp(11),
                variant="secondary",
                radius=dp(12),
            )

            button.bind(
                on_release=lambda instance, value=period:
                self.change_period(value)
            )

            self.period_buttons[period] = button
            period_layout.add_widget(button)

        period_card.add_widget(period_layout)

        self.week_button = RoundedButton(
            text="Выбрать дату недели",
            font_size=sp(13),
            variant="secondary",
            size_hint_y=None,
            height=dp(0),
            opacity=0,
            disabled=True,
        )

        self.week_button.bind(
            on_release=self.open_calendar
        )

        period_card.add_widget(self.week_button)
        self.stats_content.add_widget(period_card)

        # Карточка информации об анализируемом периоде
        self.period_card = CardPanel(
            spacing=dp(6),
        )

        self.period_label = self.create_wrapping_label(
            text="",
            font_size=sp(14),
            min_height=dp(30),
            color=TEXT,
        )

        self.warning_label = self.create_wrapping_label(
            text="",
            font_size=sp(12),
            min_height=dp(0),
            color=PEACH,
        )

        self.period_card.add_widget(self.period_label)
        self.period_card.add_widget(self.warning_label)

        self.stats_content.add_widget(self.period_card)

        # Карточка основных показателей
        self.metrics_card = CardPanel(
            spacing=dp(5),
        )

        self.mood_description_label = self.create_wrapping_label(
            font_size=sp(17),
            min_height=dp(52),
            color=PRIMARY,
        )
        self.mood_description_label.bold = True
        self.mood_description_label.halign = "center"
        self.average_label = self.create_wrapping_label()
        self.min_label = self.create_wrapping_label()
        self.max_label = self.create_wrapping_label()
        self.filled_label = self.create_wrapping_label()
        self.missed_label = self.create_wrapping_label()
        self.remaining_label = self.create_wrapping_label()

        for label in (
            self.mood_description_label,
            self.average_label,
            self.min_label,
            self.max_label,
            self.filled_label,
            self.missed_label,
            self.remaining_label,
        ):
            self.metrics_card.add_widget(label)

        self.stats_content.add_widget(self.metrics_card)

        # Карточка графика
        self.chart_card = CardPanel(
            spacing=dp(8),
        )

        self.chart_card.add_widget(
            self.create_section_title("Изменение настроения")
        )

        self.chart = MoodChart(
            size_hint_x=1,
            size_hint_y=None,
            height=dp(220),
        )

        self.chart_card.add_widget(self.chart)
        self.stats_content.add_widget(self.chart_card)

        self.update_period_buttons()

    @staticmethod
    def create_section_title(text):
        """Создаёт заголовок раздела."""

        return AppLabel(
            text=text,
            font_size=sp(16),
            bold=True,
            size_hint_y=None,
            height=dp(28),
            color=TEXT,
        )

    def create_wrapping_label(
        self,
        text="",
        font_size=sp(14),
        min_height=dp(32),
        color=TEXT,
    ):
        """Создаёт текстовый элемент с автоматическим переносом."""

        label = AppLabel(
            text=text,
            font_size=font_size,
            color=color,
            size_hint_y=None,
            height=min_height,
            halign="left",
            valign="middle",
        )

        # Ограничиваем текст шириной доступной области
        label.bind(
            width=lambda instance, width:
            setattr(instance, "text_size", (width, None))
        )

        def update_height(instance, size):
            """Подстраивает высоту элемента под текст."""

            if instance.opacity:
                instance.height = max(min_height, size[1])
            else:
                instance.height = 0

        label.bind(texture_size=update_height)

        return label

    @staticmethod
    def set_label_visibility(label, visible):
        """Управляет видимостью статистического показателя."""

        label.opacity = 1 if visible else 0

        if visible:
            label.height = max(
                dp(32),
                label.texture_size[1],
            )
        else:
            label.height = 0

    def on_pre_enter(self, *args):
        """Обновляет статистику при открытии экрана."""

        self.refresh_statistics()

        # Повторно рассчитываем размеры после размещения экрана
        Clock.schedule_once(
            lambda dt: self.chart.draw_chart(),
            0,
        )

    def change_period(self, period):
        """Изменяет режим просмотра статистики."""

        self.current_period = period

        self.update_period_buttons()
        self.refresh_statistics()

    def update_period_buttons(self):
        """Обновляет оформление выбранного режима."""

        for period, button in self.period_buttons.items():
            button.variant = (
                "primary"
                if period == self.current_period
                else "secondary"
            )

        # Управляем отображением кнопки выбора даты
        is_selected_week = (
            self.current_period == SELECTED_CALENDAR_WEEK
        )

        self.week_button.opacity = 1 if is_selected_week else 0
        self.week_button.height = (
            dp(42) if is_selected_week else 0
        )
        self.week_button.disabled = not is_selected_week

    def refresh_statistics(self):
        """Получает и отображает актуальную статистику."""

        try:
            # Получаем все записи дневника
            entries = self.app.storage.get_all_entries()

            # Рассчитываем статистику выбранного периода
            result = calculate_statistics(
                entries=entries,
                period=self.current_period,
                reference_date=date.today(),
                selected_date=self.selected_date,
            )

        except (ValueError, TypeError, KeyError) as error:
            self.clear_statistics()

            self.period_label.text = (
                "Не удалось рассчитать статистику"
            )
            self.warning_label.text = str(error)
            return

        self.update_period_label(result)
        self.update_warning(result)
        self.update_stat_labels(result)

        # Обновляем диаграмму
        self.chart.update_chart(
            result["chart_data"],
            result["period_start"],
        )

    def clear_statistics(self):
        """Очищает показатели после ошибки расчёта."""

        labels = (
            self.average_label,
            self.min_label,
            self.max_label,
            self.filled_label,
            self.missed_label,
            self.remaining_label,
        )

        for label in labels:
            label.text = ""
            self.set_label_visibility(label, False)

        self.chart.update_chart([])

    def update_period_label(self, result):
        """Формирует название анализируемого периода."""

        if self.current_period == LAST_7_FILLED_DAYS:
            self.period_label.text = (
                "Последние семь заполненных дней"
            )

        else:
            start = result["period_start"]
            end = result["period_end"]

            start_formatted = (
                date.fromisoformat(start).strftime("%d.%m.%Y")
            )

            end_formatted = (
                date.fromisoformat(end).strftime("%d.%m.%Y")
            )

            self.period_label.text = (
                f"Период: {start_formatted} — {end_formatted}"
            )

    def update_warning(self, result):
        """Отображает предупреждения о состоянии периода."""

        if result["is_future"]:
            self.warning_label.text = (
                "Выбранная неделя ещё не началась."
            )

        elif result["is_complete"] is False:
            remaining = result["remaining_days"]

            self.warning_label.text = (
                f"Неделя ещё не завершена. "
                f"Осталось дней: {remaining}. "
                f"Статистика предварительная."
            )

        else:
            self.warning_label.text = ""

        self.set_label_visibility(
            self.warning_label,
            bool(self.warning_label.text),
        )

    @staticmethod
    def get_mood_description(average):
        """Возвращает текстовое описание средней оценки."""

        if average < 1.5:
            return "За этот период у тебя было очень плохое настроение"

        if average < 2.5:
            return "За этот период у тебя было плохое настроение"

        if average < 3.5:
            return "За этот период твоё настроение было нейтральным"

        if average < 4.5:
            return "За этот период у тебя было хорошее настроение"

        return "За этот период у тебя было отличное настроение"

    def update_stat_labels(self, result):
        """Обновляет текст и видимость статистических показателей."""

        # Проверяем, не выбрана ли будущая неделя
        if result["is_future"]:
            for label in (
                self.mood_description_label,
                self.average_label,
                self.min_label,
                self.max_label,
                self.filled_label,
                self.missed_label,
                self.remaining_label,
            ):
                label.text = ""
                self.set_label_visibility(label, False)

            return

        # Отображаем среднюю оценку и описание настроения
        if result["average_mood"] is None:
            self.mood_description_label.text = ""
            self.set_label_visibility(
                self.mood_description_label,
                False,
            )

            self.average_label.text = (
                "Средняя оценка: Недостаточно данных"
            )
            self.min_label.text = "Минимальная оценка: —"
            self.max_label.text = "Максимальная оценка: —"

        else:
            average = result["average_mood"]
            description = self.get_mood_description(average)

            self.mood_description_label.text = description
            self.set_label_visibility(
                self.mood_description_label,
                True,
            )
            self.average_label.text = (
                f"Средняя оценка: {average:.2f} из 5"
            )

            self.min_label.text = (
                f"Минимальная оценка: {result['min_mood']} из 5"
            )

            self.max_label.text = (
                f"Максимальная оценка: {result['max_mood']} из 5"
            )

        # Показываем основные показатели
        self.set_label_visibility(self.average_label, True)
        self.set_label_visibility(
            self.min_label,
            result["min_mood"] is not None,
        )
        self.set_label_visibility(
            self.max_label,
            result["max_mood"] is not None,
        )

        self.filled_label.text = (
            f"Заполнено дней: {result['filled_days']}"
        )
        self.set_label_visibility(self.filled_label, True)

        # Пропущенные дни отображаются только для календарной недели
        if result["missed_days"] is not None:
            self.missed_label.text = (
                f"Пропущено дней: {result['missed_days']}"
            )
            self.set_label_visibility(self.missed_label, True)
        else:
            self.set_label_visibility(self.missed_label, False)

        # Оставшиеся дни отображаются только при положительном значении
        if (
            result["remaining_days"] is not None
            and result["remaining_days"] > 0
        ):
            self.remaining_label.text = (
                f"Осталось дней: {result['remaining_days']}"
            )
            self.set_label_visibility(self.remaining_label, True)
        else:
            self.set_label_visibility(self.remaining_label, False)

    def open_calendar(self, _instance):
        """Открывает календарь для выбора даты недели."""

        calendar_popup = CalendarPopup(
            initial_date=self.selected_date,
            on_date_selected=self.select_week_date,
        )

        calendar_popup.open()

    def select_week_date(self, selected_date):
        """Сохраняет выбранную дату и обновляет статистику."""

        self.selected_date = selected_date

        self.week_button.text = (
            f"Выбрана дата: {selected_date.strftime('%d.%m.%Y')}"
        )

        self.refresh_statistics()


class CalendarPopup(Popup):
    """Всплывающее окно календаря для выбора даты."""

    def __init__(
        self,
        initial_date,
        on_date_selected,
        **kwargs,
    ):
        super().__init__(
            title="Выбор даты",
            title_size=sp(17),
            title_color=TEXT,
            separator_color=BORDER,
            background="",
            background_color=BG,
            size_hint=(0.9, 0.85),
            auto_dismiss=True,
            **kwargs,
        )

        # Сохраняем выбранную дату и функцию обратного вызова
        self.current_date = initial_date
        self.selected_date = initial_date
        self.on_date_selected = on_date_selected

        # Создаём основную карточку календаря
        self.layout = CardPanel(
            size_hint=(1, 1),
            size_hint_y=1,
            padding=dp(12),
            spacing=dp(10),
        )

        # Панель переключения месяцев
        month_layout = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(44),
            spacing=dp(8),
        )

        previous_button = RoundedButton(
            text="‹",
            font_size=sp(24),
            variant="secondary",
            size_hint_x=0.2,
        )

        previous_button.bind(
            on_release=self.previous_month
        )

        self.month_label = AppLabel(
            text="",
            font_size=sp(16),
            bold=True,
            halign="center",
        )

        next_button = RoundedButton(
            text="›",
            font_size=sp(24),
            variant="secondary",
            size_hint_x=0.2,
        )

        next_button.bind(
            on_release=self.next_month
        )

        month_layout.add_widget(previous_button)
        month_layout.add_widget(self.month_label)
        month_layout.add_widget(next_button)

        self.layout.add_widget(month_layout)

        # Сетка календаря
        self.calendar_grid = GridLayout(
            cols=7,
            spacing=dp(4),
            size_hint_y=1,
            row_default_height=dp(40),
            row_force_default=True,
        )

        self.layout.add_widget(self.calendar_grid)

        self.content = self.layout

        self.update_calendar()

    def update_calendar(self):
        """Перестраивает календарную сетку."""

        self.calendar_grid.clear_widgets()

        # Обновляем название месяца
        self.month_label.text = (
            f"{MONTH_NAMES[self.current_date.month - 1]} "
            f"{self.current_date.year}"
        )

        # Добавляем названия дней недели
        for weekday in WEEKDAY_NAMES:
            self.calendar_grid.add_widget(
                AppLabel(
                    text=weekday,
                    font_size=sp(11),
                    color=MUTED,
                    halign="center",
                )
            )

        # Получаем количество дней в месяце
        first_weekday, days_in_month = calendar.monthrange(
            self.current_date.year,
            self.current_date.month,
        )

        # Добавляем пустые ячейки перед первым числом
        for _ in range(first_weekday):
            self.calendar_grid.add_widget(Widget())

        # Создаём кнопки для всех дней месяца
        for day in range(1, days_in_month + 1):
            current_day = date(
                self.current_date.year,
                self.current_date.month,
                day,
            )

            is_selected = current_day == self.selected_date

            button = RoundedButton(
                text=str(day),
                font_size=sp(13),
                variant=(
                    "primary" if is_selected else "secondary"
                ),
                radius=dp(10),
            )

            button.bind(
                on_release=lambda instance, value=day:
                self.choose_date(value)
            )

            self.calendar_grid.add_widget(button)

    def previous_month(self, _instance):
        """Переключает календарь на предыдущий месяц."""

        year = self.current_date.year
        month = self.current_date.month - 1

        if month < 1:
            month = 12
            year -= 1

        self.current_date = date(year, month, 1)
        self.update_calendar()

    def next_month(self, _instance):
        """Переключает календарь на следующий месяц."""

        year = self.current_date.year
        month = self.current_date.month + 1

        if month > 12:
            month = 1
            year += 1

        self.current_date = date(year, month, 1)
        self.update_calendar()

    def choose_date(self, day):
        """Выбирает дату и передаёт её основному экрану."""

        selected_date = date(
            self.current_date.year,
            self.current_date.month,
            day,
        )

        self.on_date_selected(selected_date)
        self.dismiss()
