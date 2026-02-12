import tkinter as tk
from tkinter import ttk
from datetime import datetime
import calendar

class CalendarGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Life Calendar — Месячный вид")
        self.root.geometry("1000x700")
        self.root.minsize(800, 600)

        # -------------------- Навигационная панель --------------------
        nav_frame = tk.Frame(self.root, bg="#f0f0f0", height=50)
        nav_frame.pack(fill=tk.X, padx=10, pady=(10, 0))

        # Кнопка "Предыдущий месяц"
        self.prev_btn = tk.Button(nav_frame, text="◀", font=("Arial", 12), width=3)
        self.prev_btn.pack(side=tk.LEFT, padx=5)

        # Кнопка "Следующий месяц"
        self.next_btn = tk.Button(nav_frame, text="▶", font=("Arial", 12), width=3)
        self.next_btn.pack(side=tk.LEFT, padx=5)

        # Кнопка "Сегодня"
        self.today_btn = tk.Button(nav_frame, text="Сегодня", font=("Arial", 10))
        self.today_btn.pack(side=tk.LEFT, padx=20)

        # Метка с месяцем и годом
        self.month_label = tk.Label(nav_frame, text="Январь 2026", font=("Arial", 16, "bold"))
        self.month_label.pack(side=tk.LEFT, padx=20)

        # -------------------- Заголовки дней недели --------------------
        days_frame = tk.Frame(self.root)
        days_frame.pack(fill=tk.X, padx=20, pady=(10, 0))

        days = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
        for i, day in enumerate(days):
            lbl = tk.Label(days_frame, text=day, font=("Arial", 11, "bold"),
                          width=10, bg="#e6e6e6", relief=tk.RIDGE)
            lbl.grid(row=0, column=i, padx=1, pady=1, sticky="nsew")
            days_frame.columnconfigure(i, weight=1)

        # -------------------- Сетка календаря (6 строк × 7 колонок) --------------------
        self.calendar_frame = tk.Frame(self.root)
        self.calendar_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Создаём 42 ячейки (6 недель)
        self.cells = []  # будем хранить ссылки на ячейки (Frame)
        for row in range(6):
            for col in range(7):
                # Рамка ячейки с рельефом
                cell = tk.Frame(self.calendar_frame, relief=tk.GROOVE, bd=1, bg="white")
                cell.grid(row=row, column=col, padx=2, pady=2, sticky="nsew")
                # Настройка растяжения
                self.calendar_frame.rowconfigure(row, weight=1)
                self.calendar_frame.columnconfigure(col, weight=1)

        # Запуск главного цикла
        self.root.mainloop()

if __name__ == "__main__":
    CalendarGUI()