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

        # -------------------- Основной контейнер (PanedWindow для возможности ресайза) --------------------
        main_pane = tk.PanedWindow(self.root, orient=tk.HORIZONTAL, sashrelief=tk.RAISED, sashwidth=5)
        main_pane.pack(fill=tk.BOTH, expand=True)


         # ==================== ЛЕВАЯ ПАНЕЛЬ ====================
        left_frame = tk.Frame(main_pane, width=250, bg="#f8f9fa", relief=tk.FLAT)
        main_pane.add(left_frame, width=250, minsize=200)
        left_frame.pack_propagate(False)  # фиксируем ширину

        # ----- Маленький календарь -----

        # --- Мини-календарь (компактный месяц) ---
        mini_cal_frame = tk.Frame(left_frame, bg="#f8f9fa", relief=tk.GROOVE, bd=1)
        mini_cal_frame.pack(fill=tk.X, padx=10, pady=(15, 10))

        # Заголовок мини-календаря с переключением
        mini_header = tk.Frame(mini_cal_frame, bg="#f8f9fa")
        mini_header.pack(fill=tk.X, padx=5, pady=5)

        tk.Button(mini_header, text="◀", font=("Arial", 9), width=2,
                  relief=tk.FLAT, bd=1, bg="#e9ecef").pack(side=tk.LEFT)
        tk.Label(mini_header, text="Фев 2026", font=("Arial", 10, "bold"),
                 bg="#f8f9fa").pack(side=tk.LEFT, expand=True)
        tk.Button(mini_header, text="▶", font=("Arial", 9), width=2,
                  relief=tk.FLAT, bd=1, bg="#e9ecef").pack(side=tk.LEFT)

        mini_days_frame = tk.Frame(mini_cal_frame, bg="#f8f9fa")
        mini_days_frame.pack(padx=5, pady=(0, 5))

        days_short = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
        for i, d in enumerate(days_short):
            lbl = tk.Label(mini_days_frame, text=d, font=("Arial", 8),
                           bg="#f8f9fa", fg="#6c757d", width=3)
            lbl.grid(row=0, column=i, padx=1)

        mini_days = [
            [26, 27, 28, 29, 30, 31, 1],
            [2,  3,  4,  5,  6,  7,  8]
        ]
        for r, week in enumerate(mini_days, start=1):
            for c, day in enumerate(week):
                color = "black" if (r == 1 and c == 6) else "#6c757d"
                tk.Label(mini_days_frame, text=str(day), font=("Arial", 9),
                         bg="#f8f9fa", fg=color, width=3, anchor="center").grid(row=r, column=c, padx=1, pady=1)

        ttk.Separator(left_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=10, pady=15)
        #----------------------


        # ----- Инстансы -----
        my_cal_header = tk.Frame(left_frame, bg="#f8f9fa")
        my_cal_header.pack(fill=tk.X, padx=10, pady=(15, 5))

        tk.Label(my_cal_header, text="Мои инстансы", font=("Arial", 11, "bold"),
                 bg="#f8f9fa").pack(side=tk.LEFT)
        tk.Label(my_cal_header, text="▼", font=("Arial", 10),
                 bg="#f8f9fa", fg="gray").pack(side=tk.LEFT, padx=(5, 0))
        
        # кнопки + и -
        btn_plus = tk.Button(my_cal_header, text="+", font=("Arial", 12, "bold"),
                             width=2, relief=tk.FLAT, bd=1, bg="#f0f0f0")
        btn_plus.pack(side=tk.LEFT, padx=(10, 2))
        btn_minus = tk.Button(my_cal_header, text="−", font=("Arial", 12, "bold"),
                              width=2, relief=tk.FLAT, bd=1, bg="#f0f0f0")
        btn_minus.pack(side=tk.LEFT)
        
        
        # --- Разделитель ---
        ttk.Separator(left_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=10, pady=15)

         # ----- Мои маски -----
        other_cal_header = tk.Frame(left_frame, bg="#f8f9fa")
        other_cal_header.pack(fill=tk.X, padx=10, pady=(0, 5))

        tk.Label(other_cal_header, text="Мои маски", font=("Arial", 11, "bold"),
                 bg="#f8f9fa").pack(side=tk.LEFT)

        tk.Label(other_cal_header, text="▼", font=("Arial", 10),
                 bg="#f8f9fa", fg="gray").pack(side=tk.LEFT, padx=(5, 0))
        
        # кнопки + и -
        btn_plus = tk.Button(other_cal_header, text="+", font=("Arial", 12, "bold"),
                             width=2, relief=tk.FLAT, bd=1, bg="#f0f0f0")
        btn_plus.pack(side=tk.LEFT, padx=(10, 2))
        btn_minus = tk.Button(other_cal_header, text="−", font=("Arial", 12, "bold"),
                              width=2, relief=tk.FLAT, bd=1, bg="#f0f0f0")
        btn_minus.pack(side=tk.LEFT)
        # ================================================================



        # ==================== ПРАВАЯ ПАНЕЛЬ (календарь) ====================
        right_frame = tk.Frame(main_pane, bg="white")
        main_pane.add(right_frame, width=800, minsize=600)
        
        # ----- Навигационная панель -----
        nav_frame = tk.Frame(right_frame, bg="white")
        nav_frame.pack(fill=tk.X, padx=20, pady=(15, 10))



        # ----- Левая часть навигации -----
        left_nav = tk.Frame(nav_frame, bg="white")
        left_nav.pack(side=tk.LEFT)

        # Кнопка "Предыдущий месяц"
        tk.Button(left_nav, text="◀", font=("Arial", 12), width=3, 
                   relief=tk.FLAT, bd=1).pack(side=tk.LEFT)

        # Кнопка "Следующий месяц"
        tk.Button(left_nav, text="▶", font=("Arial", 12), width=3,
                  relief=tk.FLAT, bd=1).pack(side=tk.LEFT, padx=5)

        # Кнопка "Сегодня"
        tk.Button(left_nav, text="Сегодня", font=("Arial", 12),
                  relief=tk.FLAT, bd=1, bg="#f0f0f0").pack(side=tk.LEFT)

        # Метка с отображаемым месяцем и годом
        self.month_label = tk.Label(left_nav, text="Январь 2026", font=("Arial", 16, "bold"))
        self.month_label.pack(side=tk.LEFT, padx=5)

        # ----- Правая часть навигации -----
        right_nav = tk.Frame(nav_frame, bg="white")
        right_nav.pack(side=tk.RIGHT)

        # Кнопка "Настройки" (иконка шестерёнки текстом)
        tk.Button(right_nav, text="⚙", font=("Arial", 14),
                  relief=tk.FLAT, bd=1, bg="#f0f0f0").pack(side=tk.LEFT, padx=(0, 15))
        
        # Выпадающий список с выбором просматриваемого
        view_frame = tk.Frame(right_nav, bg="white")
        view_frame.pack(side=tk.LEFT)

        self.view_combo = ttk.Combobox(view_frame, values=["День", "Неделя", "Месяц"],
                                       state="readonly", width=10)
        self.view_combo.pack(side=tk.LEFT)
        self.view_combo.set("Месяц")  # значение по умолчанию
        # ================================================================





        # ==================== Отображаемый календарь ====================

        # ----- Заголовки дней недели -----
        days_frame = tk.Frame(right_frame, bg="white")
        days_frame.pack(fill=tk.X, padx=20, pady=(10, 0))

        days = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
        for i, day in enumerate(days):
            lbl = tk.Label(days_frame, text=day, font=("Arial", 11, "bold"),
                          width=10, bg="#e6e6e6", relief=tk.RIDGE)
            lbl.grid(row=0, column=i, padx=1, pady=1, sticky="nsew")
            days_frame.columnconfigure(i, weight=1)

        # ----- Сетка календаря (6 строк × 7 колонок) -----
        self.calendar_frame = tk.Frame(right_frame, bg="white")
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

        # ================================================================




        # Запуск главного цикла
        self.root.mainloop()

if __name__ == "__main__":
    CalendarGUI()