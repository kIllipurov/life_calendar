import tkinter as tk
from datetime import datetime, timedelta
import calendar
from typing import List, Optional
from models import CalendarEvent  # предположим, что models.py доступен

class CalendarView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="white")
        self.configure(bg="white")

        # Единый контейнер с grid
        self.grid_frame = tk.Frame(self, bg="white")
        self.grid_frame.pack(fill=tk.BOTH, expand=True)

        # Заголовки дней недели (строка 0)
        days = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
        for col, day in enumerate(days):
            lbl = tk.Label(self.grid_frame, text=day, font=("Arial", 11, "bold"),
                           bg="#e6e6e6", relief=tk.RIDGE)
            lbl.grid(row=0, column=col, padx=1, pady=1, sticky="nsew")
            # Все колонки одинаковой ширины
            self.grid_frame.columnconfigure(col, weight=1, uniform="day_col")

        # Ячейки (строки 1..6)
        self.cells = []
        for row in range(1, 7):
            self.grid_frame.rowconfigure(row, weight=1)
            for col in range(7):
                cell = tk.Frame(self.grid_frame, relief=tk.GROOVE, bd=1, bg="white")
                cell.grid(row=row, column=col, padx=2, pady=2, sticky="nsew")
                self.cells.append(cell)
                cell.row = row - 1
                cell.col = col

        # Колбэк клика по ячейке (устанавливается контроллером)
        self.on_cell_click = None    # колбэк для клика по свободному месту ячейки
        self.on_event_click = None   # колбэк для клика по событию

    def display_month(self, year: int, month: int, events: List[CalendarEvent]):
        first_weekday, days_in_month = calendar.monthrange(year, month)
        first_day = datetime(year, month, 1)
        start_date = first_day - timedelta(days=first_weekday)

        # Группируем события по дате
        events_by_date = {}
        for ev in events:
            events_by_date.setdefault(ev.date, []).append(ev)

        for i, cell in enumerate(self.cells):
            # Очистка
            for widget in cell.winfo_children():
                widget.destroy()

            cell_date = start_date + timedelta(days=i)
            day_num = cell_date.day

            # Верхняя часть с числом
            header_frame = tk.Frame(cell, bg="white")
            header_frame.pack(fill=tk.X, anchor="nw", padx=2, pady=2)
            lbl = tk.Label(header_frame, text=str(day_num), bg="white", font=("Arial", 10))
            lbl.pack(side=tk.LEFT)
            if cell_date.month != month:
                lbl.config(fg="#cccccc")
            else:
                lbl.config(fg="black")

            # Сохраняем дату во всех элементах, которые могут быть кликнуты
            cell.date = cell_date
            header_frame.date = cell_date
            lbl.date = cell_date   # хотя lbl редко будет целью, но для полноты

            # Привязываем клик к этим элементам
            cell.bind("<Button-1>", self._on_cell_click)
            header_frame.bind("<Button-1>", self._on_cell_click)
            lbl.bind("<Button-1>", self._on_cell_click)

            # Контейнер для событий
            events_frame = tk.Frame(cell, bg="white")
            events_frame.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)

            events_frame.bind("<Button-1>", self._on_cell_click)
            
            # Получаем события для этой даты и сортируем по времени
            day_events = events_by_date.get(cell_date.date(), [])
            day_events.sort(key=lambda e: e.start_time)

            # Отображаем максимум 4 события, остальные скрываем с индикатором +N
            max_visible = 4
            for idx, ev in enumerate(day_events):
                if idx < max_visible:
                    self._create_event_widget(events_frame, ev)
                else:
                    # Добавляем метку "+X"
                    remaining = len(day_events) - max_visible
                    if remaining > 0:
                        # Проверяем, не добавлена ли уже такая метка
                        # Проще после цикла создать метку один раз
                        # Но для корректности создадим после цикла
                        pass
            # После цикла создаём метку, если событий больше max_visible
            if len(day_events) > max_visible:
                remaining = len(day_events) - max_visible
                plus_label = tk.Label(events_frame, text=f"+{remaining}", bg="white",
                                      fg="gray", font=("Arial", 8))
                plus_label.pack(anchor="w")

    def _create_event_widget(self, parent, event: CalendarEvent):
        """Создаёт кликабельный виджет для одного события."""
        ev_widget = tk.Frame(parent, bg=event.color, height=15)
        ev_widget.pack(fill=tk.X, pady=1)
        ev_widget.pack_propagate(False)
        time_str = event.start_time.strftime("%H:%M")
        ev_label = tk.Label(ev_widget, text=time_str, bg=event.color,
                            font=("Arial", 7), anchor="w")
        ev_label.pack(fill=tk.BOTH, padx=2)
        ev_widget.event_data = event
        ev_label.event_data = event
        ev_widget.bind("<Button-1>", self._on_event_click)
        ev_label.bind("<Button-1>", self._on_event_click)
                      
    def _on_cell_click(self, event):
        """Обрабатывает клик в свободное место ячейки."""
        widget = event.widget
        # Поднимаемся по родителям, пока не найдём виджет с атрибутом 'date'
        while widget and widget != self.grid_frame:
            if hasattr(widget, 'date'):
                if self.on_cell_click:
                    self.on_cell_click(widget.date)
                return
            widget = widget.master

    def _on_event_click(self, event):
        """Клик по виджету события"""
        widget = event.widget
        if hasattr(widget, 'event_data'):
            ev = widget.event_data
            if self.on_event_click:
                self.on_event_click(ev)
        # Возвращаем "break", чтобы событие не всплывало дальше
        return "break"
    
    def clear(self):
        """Очистить все ячейки (может вызываться перед display_month)."""
        for cell in self.cells:
            for widget in cell.winfo_children():
                widget.destroy()