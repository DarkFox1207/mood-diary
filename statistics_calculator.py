
"""
Модуль расчёта статистики настроения.

Предоставляет функции для анализа записей дневника
за последние семь заполненных дней или выбранную календарную неделю.
"""

from datetime import date, datetime, timedelta

from models import MoodEntry


# Допустимые режимы просмотра статистики
LAST_7_FILLED_DAYS = "last_7_filled_days"
CURRENT_CALENDAR_WEEK = "current_calendar_week"
SELECTED_CALENDAR_WEEK = "selected_calendar_week"

# Количество дней в анализируемом периоде
PERIOD_LENGTH = 7


def calculate_statistics(
    entries: list[MoodEntry],
    period: str,
    reference_date: date | None = None,
    selected_date: date | None = None,
) -> dict:
    """
    Рассчитывает статистику настроения за выбранный период.

    reference_date определяет текущую дату для расчётов.
    selected_date определяет неделю, выбранную пользователем.
    """

    # При отсутствии даты используем сегодняшний день
    if reference_date is None:
        reference_date = date.today()

    # Проверяем корректность опорной даты
    if (
        not isinstance(reference_date, date)
        or isinstance(reference_date, datetime)
    ):
        raise ValueError("Некорректная опорная дата")

    # Проверяем допустимость режима статистики
    if period not in (
        LAST_7_FILLED_DAYS,
        CURRENT_CALENDAR_WEEK,
        SELECTED_CALENDAR_WEEK,
    ):
        raise ValueError("Неизвестный период статистики")

    # Проверяем выбранную дату для календарной недели
    if selected_date is not None and (
        not isinstance(selected_date, date)
        or isinstance(selected_date, datetime)
    ):
        raise ValueError("Некорректная дата выбранной недели")

    # Исключаем записи с будущими датами
    available_entries = [
        entry
        for entry in entries
        if date.fromisoformat(entry.date) <= reference_date
    ]

    # Сортируем записи от новых к старым
    sorted_entries = sorted(
        available_entries,
        key=lambda entry: entry.date,
        reverse=True,
    )

    if period == LAST_7_FILLED_DAYS:
        # Выбираем семь последних заполненных дат
        selected_entries = sorted_entries[:PERIOD_LENGTH]
        selected_entries.reverse()

        missed_days = None
        total_days = len(selected_entries)
        remaining_days = None
        period_start = None
        period_end = None
        is_complete = None
        is_future = False

    else:
        # Определяем дату, по которой выбирается календарная неделя
        if period == CURRENT_CALENDAR_WEEK:
            week_reference = reference_date
        else:
            week_reference = selected_date or reference_date

        # Определяем границы календарной недели
        week_start = week_reference - timedelta(
            days=week_reference.weekday()
        )
        week_end = week_start + timedelta(days=PERIOD_LENGTH - 1)

        period_start = week_start.isoformat()
        period_end = week_end.isoformat()

        # Проверяем, находится ли неделя в будущем
        is_future = week_start > reference_date

        # Неделя завершается в воскресенье включительно
        is_complete = week_end <= reference_date

        if is_future:
            # Для будущей недели статистика пока недоступна
            selected_entries = []
            total_days = 0
            missed_days = None
            remaining_days = PERIOD_LENGTH

        else:
            if is_complete:
                # Для завершённой недели учитываем все семь дней
                total_days = PERIOD_LENGTH
                remaining_days = 0
                last_day = week_end

            else:
                # Для текущей недели учитываем дни по сегодняшний день
                total_days = (
                    reference_date - week_start
                ).days + 1

                remaining_days = PERIOD_LENGTH - total_days
                last_day = reference_date

            # Выбираем записи в пределах анализируемого периода
            selected_entries = [
                entry
                for entry in sorted_entries
                if week_start
                <= date.fromisoformat(entry.date)
                <= last_day
            ]

            # Располагаем записи от ранней даты к поздней
            selected_entries.sort(
                key=lambda entry: entry.date
            )

            # Рассчитываем количество пропущенных дней
            missed_days = total_days - len(selected_entries)

    # Определяем количество заполненных дней
    filled_days = len(selected_entries)

    if filled_days > 0:
        # Рассчитываем среднюю оценку
        average_mood = round(
            sum(entry.mood for entry in selected_entries)
            / filled_days,
            2,
        )

        # Находим минимальную и максимальную оценки
        min_mood = min(
            entry.mood for entry in selected_entries
        )
        max_mood = max(
            entry.mood for entry in selected_entries
        )

    else:
        # При отсутствии записей показатели не определяются
        average_mood = None
        min_mood = None
        max_mood = None

    # Подготавливаем данные для графика
    chart_data = [
        {
            "date": entry.date,
            "mood": entry.mood,
        }
        for entry in selected_entries
    ]

    # Определяем границы фактически выбранных записей
    if selected_entries:
        start_date = selected_entries[0].date
        end_date = selected_entries[-1].date
    else:
        start_date = None
        end_date = None

    return {
        "period": period,
        "start_date": start_date,
        "end_date": end_date,
        "period_start": period_start,
        "period_end": period_end,
        "average_mood": average_mood,
        "min_mood": min_mood,
        "max_mood": max_mood,
        "filled_days": filled_days,
        "missed_days": missed_days,
        "total_days": total_days,
        "remaining_days": remaining_days,
        "is_complete": is_complete,
        "is_future": is_future,
        "chart_data": chart_data,
    }
