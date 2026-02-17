# класс главного окна (наследник tk.Tk или Toplevel)
import tkinter as tk
from tkinter import ttk
from datetime import datetime, timedelta
import calendar

class CalendarGUI:
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Life Calendar — Месячный вид")
        self.root.geometry("1000x700")
        self.root.minsize(800, 600)    
        
        # ------------------- Вынос в отдельные методы -------------------
        # Данные (позже будем хранить здесь)
        self.current_date = datetime.now()

        # Создание основного контейнера с возможностью изменения размера
        self._create_main_pane()

        # Создание левой панели (инстансы и маски)
        self._create_left_panel()

        # Создание правой панели с календарём
        self._create_main_calendar()

        # Первоначальное заполнение календаря
        self.update_calendar()
        self.root.mainloop()

    # -------------------- Основной контейнер (PanedWindow для возможности ресайза) --------------------
    def _create_main_pane(self):
        self.main_pane = tk.PanedWindow(self.root, orient=tk.HORIZONTAL,
                                        sashrelief=tk.RAISED, sashwidth=5)
        self.main_pane.pack(fill=tk.BOTH, expand=True)

    # ==================== ЛЕВАЯ ПАНЕЛЬ ====================
    def _create_left_panel(self):
        self.left_frame = tk.Frame(self.main_pane, width=250, bg="#f8f9fa", )
        self.main_pane.add(self.left_frame, width=250, minsize=200)
        self.left_frame.pack_propagate(False)  # фиксируем ширину
        # ----- Инстансы -----
        my_cal_header = tk.Frame(self.left_frame, bg="#f8f9fa")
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
        ttk.Separator(self.left_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=10, pady=15)

         # ----- Мои маски -----
        other_cal_header = tk.Frame(self.left_frame, bg="#f8f9fa")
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

        # filler = tk.Frame(self.left_frame, bg="#f8f9fa")
        # filler.pack(fill=tk.BOTH, expand=True)
        #  Пока здесь нет списков, позже добавим Listbox или Treeview
        # ================================================================

    # ==================== ПРАВАЯ ПАНЕЛЬ (календарь) ====================
    def _create_main_calendar(self):
        self.right_frame = tk.Frame(self.main_pane, bg="white")
        self.main_pane.add(self.right_frame, width=800, minsize=600)
        
        # Создаём навигацию
        self._create_navigation()

        # Создаём заголовки дней недели
        self._create_weekday_headers()

        # Создаём сетку календаря
        self._create_calendar_grid()

        # ----- Навигационная панель -----
    def _create_navigation(self):
        nav_frame = tk.Frame(self.right_frame, bg="white")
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
        self.month_label = tk.Label(left_nav, text="Показанная дата", font=("Arial", 16, "bold"))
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
    def _create_weekday_headers(self):
        days_frame = tk.Frame(self.right_frame, bg="white")
        days_frame.pack(fill=tk.X, padx=20, pady=(10, 0))

        days = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
        for i, day in enumerate(days):
            lbl = tk.Label(days_frame, text=day, font=("Arial", 11, "bold"),
                          width=10, bg="#e6e6e6", relief=tk.RIDGE)
            lbl.grid(row=0, column=i, padx=1, pady=1, sticky="nsew")
            days_frame.columnconfigure(i, weight=1)


        # ----- Сетка календаря (6 строк × 7 колонок) -----
    def _create_calendar_grid(self):
        self.calendar_frame = tk.Frame(self.right_frame, bg="white")
        self.calendar_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Создаём 42 ячейки (6 недель)
        self.cells = []  # будем хранить ссылки на ячейки (Frame)
        for row in range(6):
            for col in range(7):
                # Рамка ячейки с рельефом
                cell = tk.Frame(self.calendar_frame, relief=tk.GROOVE, bd=1, bg="white")
                cell.grid(row=row, column=col, padx=2, pady=2, sticky="nsew")
                
                # сохранение ячейки в массив и координаты. В будущем заменить на класс
                self.cells.append(cell)
                cell.row = row + 1
                cell.col = col + 1
                # Кликабельная область
                cell.bind("<Button-1>", self.cell_click_stub)

                # Настройка растяжения
                self.calendar_frame.rowconfigure(row, weight=1)
                self.calendar_frame.columnconfigure(col, weight=1)
        # ================================================================
    def update_calendar(self):
    # """Заполнить ячейки числами текущего месяца."""
        year = self.current_date.year
        month = self.current_date.month
        first_weekday, days_in_month = calendar.monthrange(year, month)

        # Дата первого дня месяца
        first_day = datetime(year, month, 1)
        # Смещение: если первый день недели понедельник (0), то first_weekday = понедельник? 
        # В calendar.monthrange понедельник = 0, воскресенье = 6. Нам нужно смещение.
        start_date = first_day - timedelta(days=first_weekday)

        for i, cell in enumerate(self.cells):
            # Вычисляем дату для этой ячейки
            cell_date = start_date + timedelta(days=i)
            day_num = cell_date.day

            # Очищаем ячейку (удаляем старые лейблы, если есть)
            for widget in cell.winfo_children():
                widget.destroy()

            # Создаём лейбл с числом
            lbl = tk.Label(cell, text=str(day_num), bg="white", font=("Arial", 10))
            lbl.pack(anchor="nw", padx=2, pady=2)

            # Если это день другого месяца – делаем текст серым
            if cell_date.month != month:
                lbl.config(fg="#cccccc")
            else:
                lbl.config(fg="black")

            # Сохраняем дату в ячейке (для клика)
            cell.date = cell_date

            # Обновляем заголовок
            self.month_label.config(text=self.current_date.strftime("%B %Y")) 
    # Обработчик клика
    def cell_click_stub(self, event):
        widget = event.widget
        # Если кликнули по лейблу, берём его родителя (фрейм ячейки)
        if isinstance(widget, tk.Label):
            cell = widget.master
        else:
            cell = widget
        if hasattr(cell, 'date'):
            print(f"Клик по ячейке: {cell.date.strftime('%d.%m.%Y')}, строка {cell.row}, колонка {cell.col}")

if __name__ == "__main__":
    CalendarGUI()