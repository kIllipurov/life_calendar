import tkinter as tk
from datetime import datetime, timedelta
import calendar
from typing import List, Optional
from models import CalendarEvent  # предположим, что models.py доступен

class CalendarView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="white")
        self.configure(bg="white")

        # Заголовки дней недели
        days_frame = tk.Frame(self, bg="white")
        days_frame.pack(fill=tk.X)

        days = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
        for i, day in enumerate(days):
            lbl = tk.Label(days_frame, text=day, font=("Arial", 11, "bold"),
                           width=10, bg="#e6e6e6", relief=tk.RIDGE)
            lbl.grid(row=0, column=i, padx=1, pady=1, sticky="nsew")
            days_frame.columnconfigure(i, weight=1)

        # Сетка календаря (6 строк x 7 колонок)
        self.calendar_frame = tk.Frame(self, bg="white")
        self.calendar_frame.pack(fill=tk.BOTH, expand=True)

        self.cells = []  # список фреймов-ячеек
        for row in range(6):
            for col in range(7):
                cell = tk.Frame(self.calendar_frame, relief=tk.GROOVE, bd=1, bg="white")
                cell.grid(row=row, column=col, padx=2, pady=2, sticky="nsew")
                self.cells.append(cell)
                # Для идентификации строки/колонки (можно не использовать)
                cell.row = row
                cell.col = col
                self.calendar_frame.rowconfigure(row, weight=1)
                self.calendar_frame.columnconfigure(col, weight=1)

        # Колбэк клика по ячейке (устанавливается контроллером)
        self.on_cell_click = None

    def display_month(self, year: int, month: int, events: List[CalendarEvent]):
        """
        Очищает календарь и заполняет ячейки числами и событиями.
        events – список объектов CalendarEvent для отображаемого месяца.
        """
        first_weekday, days_in_month = calendar.monthrange(year, month)
        first_day = datetime(year, month, 1)
        start_date = first_day - timedelta(days=first_weekday)

        # Группируем события по дате для быстрого доступа
        events_by_date = {}
        for ev in events:
            events_by_date.setdefault(ev.date, []).append(ev)

        for i, cell in enumerate(self.cells):
            # Очищаем ячейку
            for widget in cell.winfo_children():
                widget.destroy()

            cell_date = start_date + timedelta(days=i)
            day_num = cell_date.day

            # Основная метка с числом
            lbl = tk.Label(cell, text=str(day_num), bg="white", font=("Arial", 10))
            lbl.pack(anchor="nw", padx=2, pady=2)

            # Если день другого месяца – серый текст
            if cell_date.month != month:
                lbl.config(fg="#cccccc")
            else:
                lbl.config(fg="black")

            # Сохраняем дату в ячейке (для клика)
            cell.date = cell_date

            # Привязываем клик (если кликнут по лейблу, перенаправляем на фрейм)
            cell.bind("<Button-1>", self._on_cell_click)
            lbl.bind("<Button-1>", self._on_cell_click)

            # Отображаем события для этой даты
            if cell_date.date() in events_by_date:  # если cell_date datetime, преобразуем в date
                # Простейшее отображение: цветные квадратики под числом
                ev_frame = tk.Frame(cell, bg="white")
                ev_frame.pack(fill=tk.X, padx=1, pady=1)
                for ev in events_by_date[cell_date.date()]:
                    # Для каждого события создаём маленький цветной ярлык
                    # Можно отображать только первые несколько, но для начала все
                    ev_label = tk.Label(ev_frame, text="■", fg=ev.color, bg="white",
                                        font=("Arial", 8))
                    ev_label.pack(side=tk.LEFT, padx=1)
                    # По клику на событие можно тоже что-то делать, но пока не требуется

    def _on_cell_click(self, event):
        """Обработчик клика по ячейке (или по лейблу внутри)."""
        widget = event.widget
        if isinstance(widget, tk.Label):
            cell = widget.master
        else:
            cell = widget
        if hasattr(cell, 'date') and self.on_cell_click:
            self.on_cell_click(cell.date)

    def clear(self):
        """Очистить все ячейки (может вызываться перед display_month)."""
        for cell in self.cells:
            for widget in cell.winfo_children():
                widget.destroy()