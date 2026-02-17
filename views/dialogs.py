import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from datetime import time, datetime
from models import SpotEvent

COLORS = [
    "#FFB6C1", "#90EE90", "#87CEEB", "#FFD700",
    "#DDA0DD", "#F08080", "#AFEEEE", "#FFA07A",
    "#98FB98", "#FFA500"
]


class SpotEventDialog(tk.Toplevel):
    def __init__(self, parent, default_date=None):
        super().__init__(parent)
        self.title("Новое событие")
        self.geometry("400x350")
        self.resizable(False, False)
        self.transient(parent)      # привязать к родителю
        self.grab_set()              # модальный режим

        self.result = None           # здесь будет созданный SpotEvent

        # Переменные для хранения значений
        self.date_var = tk.StringVar()
        self.start_hour = tk.IntVar(value=9)
        self.start_min = tk.IntVar(value=0)
        self.end_hour = tk.IntVar(value=10)
        self.end_min = tk.IntVar(value=0)
        self.title_var = tk.StringVar()
        self.color_var = tk.StringVar(value=COLORS[0])

        # --- Дата ---
        ttk.Label(self, text="Дата:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.date_picker = DateEntry(self, textvariable=self.date_var,
                                      date_pattern="yyyy-mm-dd",
                                      locale="ru_RU")
        self.date_picker.grid(row=0, column=1, padx=10, pady=10, sticky="w")
        if default_date:
            self.date_picker.set_date(default_date)

        # --- Время начала ---
        ttk.Label(self, text="Время начала:").grid(row=1, column=0, padx=10, pady=5, sticky="w")
        start_frame = ttk.Frame(self)
        start_frame.grid(row=1, column=1, padx=10, pady=5, sticky="w")
        ttk.Spinbox(start_frame, from_=0, to=23, width=3,
                    textvariable=self.start_hour).pack(side=tk.LEFT)
        ttk.Label(start_frame, text=":").pack(side=tk.LEFT)
        ttk.Spinbox(start_frame, from_=0, to=59, width=3,
                    textvariable=self.start_min).pack(side=tk.LEFT)

        # --- Время окончания ---
        ttk.Label(self, text="Время окончания:").grid(row=2, column=0, padx=10, pady=5, sticky="w")
        end_frame = ttk.Frame(self)
        end_frame.grid(row=2, column=1, padx=10, pady=5, sticky="w")
        ttk.Spinbox(end_frame, from_=0, to=23, width=3,
                    textvariable=self.end_hour).pack(side=tk.LEFT)
        ttk.Label(end_frame, text=":").pack(side=tk.LEFT)
        ttk.Spinbox(end_frame, from_=0, to=59, width=3,
                    textvariable=self.end_min).pack(side=tk.LEFT)

        # --- Название ---
        ttk.Label(self, text="Название:").grid(row=3, column=0, padx=10, pady=5, sticky="w")
        ttk.Entry(self, textvariable=self.title_var, width=30).grid(row=3, column=1, padx=10, pady=5)

        # --- Цвет ---
        ttk.Label(self, text="Цвет:").grid(row=4, column=0, padx=10, pady=5, sticky="w")
        color_frame = ttk.Frame(self)
        color_frame.grid(row=4, column=1, padx=10, pady=5, sticky="w")
        self.color_combo = ttk.Combobox(color_frame, textvariable=self.color_var,
                                         values=COLORS, state="readonly", width=8)
        self.color_combo.pack(side=tk.LEFT)
        self.color_preview = tk.Label(color_frame, bg=self.color_var.get(),
                                      width=2, relief=tk.SUNKEN)
        self.color_preview.pack(side=tk.LEFT, padx=5)

        # Обновление предпросмотра при смене цвета
        self.color_combo.bind("<<ComboboxSelected>>", self._update_color_preview)

        # --- Кнопки ---
        btn_frame = ttk.Frame(self)
        btn_frame.grid(row=5, column=0, columnspan=2, pady=20)
        ttk.Button(btn_frame, text="Сохранить", command=self._on_save).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Отмена", command=self._on_cancel).pack(side=tk.LEFT, padx=5)

        # Обработка закрытия окна (крестик)
        self.protocol("WM_DELETE_WINDOW", self._on_cancel)

        self.center_window()

    def _update_color_preview(self, event=None):
        self.color_preview.config(bg=self.color_var.get())

    def _on_save(self):
        # Валидация
        if not self.title_var.get().strip():
            messagebox.showerror("Ошибка", "Введите название события")
            return

        try:
            start = time(self.start_hour.get(), self.start_min.get())
            end = time(self.end_hour.get(), self.end_min.get())
        except:
            messagebox.showerror("Ошибка", "Некорректное время")
            return

        if end <= start:
            messagebox.showerror("Ошибка", "Время окончания должно быть позже времени начала")
            return

        selected_date = self.date_picker.get_date()
        if not selected_date:
            messagebox.showerror("Ошибка", "Выберите дату")
            return

        # Проверка корректности даты
        try:
            selected_date = self.date_picker.get_date()
            if selected_date is None:
                raise ValueError
        except:
            messagebox.showerror("Ошибка", "Введите корректную дату")
            return
    
        # Создаём объект SpotEvent (id = None, будет присвоен моделью)
        self.result = SpotEvent(
            id=None,
            date=selected_date,
            start_time=start,
            end_time=end,
            title=self.title_var.get().strip(),
            color=self.color_var.get()
        )
        self.destroy()

    def _on_cancel(self):
        self.result = None
        self.destroy()

    def center_window(self):
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")
        # label = tk.Label(self, text=f"Заглушка: добавить событие на {selected_date}")
        # label.pack(expand=True)
        # # В будущем здесь будут поля ввода
        # btn_ok = tk.Button(self, text="OK", command=self.destroy)
        # btn_ok.pack(pady=10)

class MaskDialog(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Добавить маску")
        self.geometry("400x300")
        label = tk.Label(self, text="Заглушка: диалог создания маски")
        label.pack(expand=True)
        btn_ok = tk.Button(self, text="OK", command=self.destroy)
        btn_ok.pack(pady=10)

class InstanceDialog(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Добавить инстанс")
        self.geometry("400x300")
        label = tk.Label(self, text="Заглушка: диалог создания инстанса")
        label.pack(expand=True)
        btn_ok = tk.Button(self, text="OK", command=self.destroy)
        btn_ok.pack(pady=10)