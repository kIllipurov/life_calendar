import tkinter as tk
from views.navigation_bar import NavigationBar
from views.calendar_view import CalendarView

class RightPanel(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="white")
        self.configure(bg="white")

        self.navigation = NavigationBar(self)
        self.navigation.pack(fill=tk.X, padx=20, pady=(15, 10))

        self.calendar = CalendarView(self)
        self.calendar.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)