import tkinter as tk
from tkinter import ttk

class NavigationBar(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="white")
        self.configure(bg="white")

        # Левая часть
        left_nav = tk.Frame(self, bg="white")
        left_nav.pack(side=tk.LEFT)

        self.btn_prev = tk.Button(left_nav, text="◀", font=("Arial", 12), width=3,
                                  relief=tk.FLAT, bd=1)
        self.btn_prev.pack(side=tk.LEFT)

        self.btn_next = tk.Button(left_nav, text="▶", font=("Arial", 12), width=3,
                                  relief=tk.FLAT, bd=1)
        self.btn_next.pack(side=tk.LEFT, padx=5)

        self.btn_today = tk.Button(left_nav, text="Сегодня", font=("Arial", 12),
                                   relief=tk.FLAT, bd=1, bg="#f0f0f0")
        self.btn_today.pack(side=tk.LEFT)

        self.month_label = tk.Label(left_nav, text="", font=("Arial", 16, "bold"),
                                    bg="white")
        self.month_label.pack(side=tk.LEFT, padx=20)

        # Правая часть
        right_nav = tk.Frame(self, bg="white")
        right_nav.pack(side=tk.RIGHT)

        self.btn_settings = tk.Button(right_nav, text="⚙", font=("Arial", 14),
                                      relief=tk.FLAT, bd=1, bg="#f0f0f0")
        self.btn_settings.pack(side=tk.LEFT, padx=(0, 15))

        self.view_combo = ttk.Combobox(right_nav, values=["День", "Неделя", "Месяц"],
                                       state="readonly", width=10)
        self.view_combo.pack(side=tk.LEFT)
        self.view_combo.set("Месяц")

        # Колбэки (устанавливаются контроллером)
        self.on_prev_month = None
        self.on_next_month = None
        self.on_today = None
        self.on_view_change = None

        # Привязка событий
        self.btn_prev.config(command=self._prev_clicked)
        self.btn_next.config(command=self._next_clicked)
        self.btn_today.config(command=self._today_clicked)
        self.view_combo.bind("<<ComboboxSelected>>", self._view_changed)

    def _prev_clicked(self):
        if self.on_prev_month:
            self.on_prev_month()

    def _next_clicked(self):
        if self.on_next_month:
            self.on_next_month()

    def _today_clicked(self):
        if self.on_today:
            self.on_today()

    def _view_changed(self, event):
        if self.on_view_change:
            self.on_view_change(self.view_combo.get())

    def set_month_label(self, text):
        self.month_label.config(text=text)