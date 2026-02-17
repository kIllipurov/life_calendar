import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from datetime import time, datetime
from models import SpotEvent, Mask, MaskRule

COLORS = [
    "#FFB6C1", "#90EE90", "#87CEEB", "#FFD700",
    "#DDA0DD", "#F08080", "#AFEEEE", "#FFA07A",
    "#98FB98", "#FFA500"
]


class InstanceDialog(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Добавить инстанс")
        self.geometry("400x300")
        label = tk.Label(self, text="Заглушка: диалог создания инстанса")
        label.pack(expand=True)
        btn_ok = tk.Button(self, text="OK", command=self.destroy)
        btn_ok.pack(pady=10)