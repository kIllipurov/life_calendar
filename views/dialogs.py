import tkinter as tk
from datetime import date

class SpotEventDialog(tk.Toplevel):
    def __init__(self, parent, selected_date: date):
        super().__init__(parent)
        self.title("Добавить точечное событие")
        self.geometry("300x200")
        label = tk.Label(self, text=f"Заглушка: добавить событие на {selected_date}")
        label.pack(expand=True)
        # В будущем здесь будут поля ввода
        btn_ok = tk.Button(self, text="OK", command=self.destroy)
        btn_ok.pack(pady=10)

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