
# main.py
from models import CalendarModel
from views.main_window import MainWindow
from controller import Controller

def main():
    # Модель сама обработает отсутствие или повреждение файла
    model = CalendarModel("data.json")
    view = MainWindow()
    controller = Controller(model, view)
    view.mainloop()

if __name__ == "__main__":
    main()