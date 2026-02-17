import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from datetime import time, datetime
from models import SpotEvent, Mask, MaskRule

class SlotDialog(tk.Toplevel):
    """Диалог добавления/редактирования временного слота."""
    def __init__(self, parent, title="Временной слот", start_time=None, end_time=None, slot_title=""):
        super().__init__(parent)
        self.title(title)
        self.geometry("300x200")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        self.result = None   # будет кортеж (start_time, end_time, title)

        # Переменные
        self.start_hour = tk.IntVar(value=start_time.hour if start_time else 9)
        self.start_min = tk.IntVar(value=start_time.minute if start_time else 0)
        self.end_hour = tk.IntVar(value=end_time.hour if end_time else 10)
        self.end_min = tk.IntVar(value=end_time.minute if end_time else 0)
        self.slot_title = tk.StringVar(value=slot_title)

        # Время начала
        ttk.Label(self, text="Начало:").grid(row=0, column=0, padx=10, pady=5, sticky="w")
        start_frame = ttk.Frame(self)
        start_frame.grid(row=0, column=1, padx=10, pady=5)
        ttk.Spinbox(start_frame, from_=0, to=23, width=3,
                    textvariable=self.start_hour, format="%02.0f").pack(side=tk.LEFT)
        ttk.Label(start_frame, text=":").pack(side=tk.LEFT)
        ttk.Spinbox(start_frame, from_=0, to=59, width=3,
                    textvariable=self.start_min, format="%02.0f").pack(side=tk.LEFT)

        # Время окончания
        ttk.Label(self, text="Конец:").grid(row=1, column=0, padx=10, pady=5, sticky="w")
        end_frame = ttk.Frame(self)
        end_frame.grid(row=1, column=1, padx=10, pady=5)
        ttk.Spinbox(end_frame, from_=0, to=23, width=3,
                    textvariable=self.end_hour, format="%02.0f").pack(side=tk.LEFT)
        ttk.Label(end_frame, text=":").pack(side=tk.LEFT)
        ttk.Spinbox(end_frame, from_=0, to=59, width=3,
                    textvariable=self.end_min, format="%02.0f").pack(side=tk.LEFT)

        # Название (опционально)
        ttk.Label(self, text="Название:").grid(row=2, column=0, padx=10, pady=5, sticky="w")
        ttk.Entry(self, textvariable=self.slot_title, width=20).grid(row=2, column=1, padx=10, pady=5)

        # Кнопки
        btn_frame = ttk.Frame(self)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=20)
        ttk.Button(btn_frame, text="OK", command=self._on_ok).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Отмена", command=self._on_cancel).pack(side=tk.LEFT, padx=5)

        self.protocol("WM_DELETE_WINDOW", self._on_cancel)
        self.center_window()

    def _on_ok(self):
        try:
            start = time(self.start_hour.get(), self.start_min.get())
            end = time(self.end_hour.get(), self.end_min.get())
        except:
            messagebox.showerror("Ошибка", "Некорректное время")
            return
        if end <= start:
            messagebox.showerror("Ошибка", "Время окончания должно быть позже времени начала")
            return
        self.result = (start, end, self.slot_title.get().strip())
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
