import tkinter as tk
from views.left_panel import LeftPanel
from views.right_panel import RightPanel

class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Life Calendar — Месячный вид")
        self.geometry("1000x700")
        self.minsize(800, 600)

        # Основной контейнер с изменяемыми панелями
        self.main_pane = tk.PanedWindow(self, orient=tk.HORIZONTAL,
                                        sashrelief=tk.RAISED, sashwidth=5)
        self.main_pane.pack(fill=tk.BOTH, expand=True)

        # Создаём левую и правую панели
        self.left_panel = LeftPanel(self.main_pane)
        self.main_pane.add(self.left_panel, width=250, minsize=200)

        self.right_panel = RightPanel(self.main_pane)
        self.main_pane.add(self.right_panel, width=800, minsize=600)

        # Запрещаем изменение размеров левой панели по содержимому
        self.left_panel.pack_propagate(False)