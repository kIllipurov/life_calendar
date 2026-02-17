import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from datetime import time, datetime
from models import SpotEvent, Mask, MaskRule
from views.dialogs.slot_dialog import SlotDialog

COLORS = [
     "#FFB6C1", "#90EE90", "#87CEEB", "#FFD700",
    "#DDA0DD", "#F08080", "#AFEEEE", "#FFA07A",
    "#98FB98", "#FFA500"
]

class MaskDialog(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Новая маска")
        self.geometry("500x600")
        self.transient(parent)
        self.grab_set()

        self.result = None

        # ---------- Основные поля ----------
        main_frame = ttk.LabelFrame(self, text="Параметры маски")
        main_frame.pack(fill=tk.X, padx=10, pady=5)

        # Название
        ttk.Label(main_frame, text="Название:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.name_var = tk.StringVar()
        ttk.Entry(main_frame, textvariable=self.name_var, width=40).grid(row=0, column=1, padx=5, pady=5)

        # Описание
        ttk.Label(main_frame, text="Описание:").grid(row=1, column=0, padx=5, pady=5, sticky="nw")
        self.desc_text = tk.Text(main_frame, height=3, width=30)
        self.desc_text.grid(row=1, column=1, padx=5, pady=5)

        # Цвет
        ttk.Label(main_frame, text="Цвет:").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        color_frame = ttk.Frame(main_frame)
        color_frame.grid(row=2, column=1, padx=5, pady=5, sticky="w")
        self.color_var = tk.StringVar(value=COLORS[0])
        self.color_combo = ttk.Combobox(color_frame, textvariable=self.color_var,
                                        values=COLORS, state="readonly", width=10)
        self.color_combo.pack(side=tk.LEFT)
        self.color_preview = tk.Label(color_frame, bg=self.color_var.get(),
                                      width=2, relief=tk.SUNKEN)
        self.color_preview.pack(side=tk.LEFT, padx=5)
        self.color_combo.bind("<<ComboboxSelected>>", self._update_color_preview)

        # ---------- Дни недели ----------
        days_frame = ttk.LabelFrame(self, text="Дни недели")
        days_frame.pack(fill=tk.X, padx=10, pady=5)

        self.day_vars = []
        day_names = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
        for i, name in enumerate(day_names):
            var = tk.BooleanVar(value=(i < 5))   # по умолчанию Пн-Пт
            self.day_vars.append(var)
            cb = ttk.Checkbutton(days_frame, text=name, variable=var)
            cb.grid(row=0, column=i, padx=5, pady=5)

        # ---------- Временные слоты ----------
        slots_frame = ttk.LabelFrame(self, text="Временные слоты")
        slots_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Таблица слотов
        columns = ("start", "end", "title")
        self.tree = ttk.Treeview(slots_frame, columns=columns, show="headings", height=6)
        self.tree.heading("start", text="Начало")
        self.tree.heading("end", text="Конец")
        self.tree.heading("title", text="Название")
        self.tree.column("start", width=80)
        self.tree.column("end", width=80)
        self.tree.column("title", width=200)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(slots_frame, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.configure(yscrollcommand=scrollbar.set)

        # Хранилище слотов (список MaskRule)
        self.slots = []

        # ---------- Нижняя панель (общая для всех кнопок) ---------
        bottom_panel = ttk.Frame(self)
        bottom_panel.pack(fill=tk.X, padx=10, pady=10)

        # Левая часть – кнопки управления слотами
        slot_buttons_frame = ttk.Frame(bottom_panel)
        slot_buttons_frame.pack(side=tk.LEFT)

 
        ttk.Button(slot_buttons_frame, text="Добавить", command=self._add_slot).pack(side=tk.LEFT, padx=2)
        ttk.Button(slot_buttons_frame, text="Изменить", command=self._edit_slot).pack(side=tk.LEFT, padx=2)
        ttk.Button(slot_buttons_frame, text="Удалить", command=self._delete_slot).pack(side=tk.LEFT, padx=2)

        # Правая часть – кнопки сохранения/отмены
        dialog_buttons_frame = ttk.Frame(bottom_panel)
        dialog_buttons_frame.pack(side=tk.RIGHT)

        ttk.Button(dialog_buttons_frame, text="Сохранить", command=self._on_save).pack(side=tk.LEFT, padx=5)
        ttk.Button(dialog_buttons_frame, text="Отмена", command=self._on_cancel).pack(side=tk.LEFT, padx=5)

        self.protocol("WM_DELETE_WINDOW", self._on_cancel)
        self.center_window()

    def _update_color_preview(self, event=None):
        self.color_preview.config(bg=self.color_var.get())

    def _add_slot(self):
        dlg = SlotDialog(self, title="Добавить слот")
        self.wait_window(dlg)
        if dlg.result:
            start, end, title = dlg.result
            rule = MaskRule(start_time=start, end_time=end, title=title)
            self.slots.append(rule)
            self._refresh_slots_table()

    def _edit_slot(self):
        selected = self.tree.selection()
        if not selected:
            return
        index = self.tree.index(selected[0])
        rule = self.slots[index]
        dlg = SlotDialog(self, title="Изменить слот",
                         start_time=rule.start_time,
                         end_time=rule.end_time,
                         slot_title=rule.title or "")
        self.wait_window(dlg)
        if dlg.result:
            start, end, title = dlg.result
            rule.start_time = start
            rule.end_time = end
            rule.title = title
            self._refresh_slots_table()

    def _delete_slot(self):
        selected = self.tree.selection()
        if not selected:
            return
        index = self.tree.index(selected[0])
        del self.slots[index]
        self._refresh_slots_table()

    def _refresh_slots_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for rule in self.slots:
            start_str = rule.start_time.strftime("%H:%M")
            end_str = rule.end_time.strftime("%H:%M")
            self.tree.insert("", tk.END, values=(start_str, end_str, rule.title or ""))

    def _on_save(self):
        # Валидация
        name = self.name_var.get().strip()
        if not name:
            messagebox.showerror("Ошибка", "Введите название маски")
            return
        if not any(var.get() for var in self.day_vars):
            messagebox.showerror("Ошибка", "Выберите хотя бы один день недели")
            return
        if not self.slots:
            messagebox.showerror("Ошибка", "Добавьте хотя бы один временной слот")
            return

        days = [i for i, var in enumerate(self.day_vars) if var.get()]
        description = self.desc_text.get("1.0", tk.END).strip()

        self.result = Mask(
            id=None,   # будет присвоен моделью
            name=name,
            description=description,
            days_of_week=days,
            rules=self.slots.copy(),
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