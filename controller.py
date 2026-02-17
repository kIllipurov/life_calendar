# controller.py
import calendar
from datetime import date
from tkinter import messagebox
from models import CalendarModel
from views.main_window import MainWindow
from views.dialogs import SpotEventDialog, MaskDialog

class Controller:
    def __init__(self, model: CalendarModel, view: MainWindow):
        self.model = model
        self.view = view
        self.current_date = date.today()

        # ----- Установка колбэков для навигации -----
        nav = view.right_panel.navigation
        nav.on_prev_month = lambda: self.change_month(-1)
        nav.on_next_month = lambda: self.change_month(1)
        nav.on_today = self.go_to_today
        nav.on_view_change = self.on_view_change

        # ----- Колбэк клика по ячейке календаря -----
        cal = view.right_panel.calendar
        cal.on_cell_click = self.open_spot_dialog    # клик по ячейке
        cal.on_event_click = self.on_event_click     # клик по событи

        # ----- Колбэки левой панели (маски и инстансы) -----
        left = view.left_panel
        left.on_add_mask = self.on_add_mask
        left.on_remove_mask = self.on_remove_mask
        left.on_add_instance = self.on_add_instance
        left.on_remove_instance = self.on_remove_instance

        # Первоначальное отображение календаря
        self.update_calendar()
        self._refresh_left_panel()
        # Подписка на закрытие окна (автосохранение)
        view.protocol("WM_DELETE_WINDOW", self.on_close)

    # ---------- Вспомогательные методы ----------
    def _refresh_left_panel(self):
        """Обновить списки масок и инстансов в левой панели."""
        self.view.left_panel.refresh_masks(self.model.masks)
        self.view.left_panel.refresh_instances(self.model.instances)   # позже

    # ---------- Навигация по месяцам ----------
    def change_month(self, delta: int):
        """Сдвинуть текущий месяц на delta (положительное или отрицательное число)."""
        year = self.current_date.year
        month = self.current_date.month
        new_month = month + delta
        new_year = year

        if new_month > 12:
            new_year += (new_month - 1) // 12
            new_month = (new_month - 1) % 12 + 1
        elif new_month < 1:
            new_year -= (abs(new_month) // 12) + 1
            new_month = 12 - (abs(new_month) % 12)
            if new_month == 0:
                new_month = 12

        self.current_date = date(new_year, new_month, 1)
        self.update_calendar()

    def go_to_today(self):
        self.current_date = date.today()
        self.update_calendar()

    # ---------- Обновление отображения ----------
    def update_calendar(self):
        year = self.current_date.year
        month = self.current_date.month

        # Определяем первый и последний день месяца
        first_day = date(year, month, 1)
        last_day_num = calendar.monthrange(year, month)[1]
        last_day = date(year, month, last_day_num)

        # Получаем события от модели
        events = self.model.get_events(first_day, last_day)

        # Обновляем заголовок месяца в навигации
        self.view.right_panel.navigation.set_month_label(
            self.current_date.strftime("%B %Y")
        )

        # Отображаем календарь
        self.view.right_panel.calendar.display_month(year, month, events)

    # ---------- Обработчики действий пользователя ----------
    
    # ---------- Обработчики для точечных событий ----------
    def open_spot_dialog(self, date_obj):
        """Открыть диалог создания точечного события для указанной даты."""
        # Если пришёл datetime, преобразуем в date
        if hasattr(date_obj, 'date'):   # если передан datetime
            date_obj = date_obj.date()
        dialog = SpotEventDialog(self.view, date_obj)
        self.view.wait_window(dialog)    # ждём закрытия
        if dialog.result is not None:
            self.model.add_spot_event(dialog.result)
            self.update_calendar()
    
    def on_event_click(self, event):
        """Различаем события масок и точечные."""
        if event.source_id is None:
            # Событие от маски
            print(f"Маска: {event.title} {event.start_time.strftime('%H:%M')}-{event.end_time.strftime('%H:%M')}")
        else:
            # Точечное событие
            print(f"Точечное: {event.title} {event.start_time.strftime('%H:%M')}-{event.end_time.strftime('%H:%M')}")
    
     # ---------- Заглушки для остальных действий ----------
   
    def on_view_change(self, view_mode):
        """Заглушка для смены режима отображения."""
        print(f"Смена вида на {view_mode} (пока не реализовано)")

    # ---------- Заглушки для масок и инстансов ----------
    def on_add_mask(self):
        dialog = MaskDialog(self.view)
        self.view.wait_window(dialog)
        if dialog.result is not None:
            self.model.add_mask(dialog.result)
            self._refresh_left_panel()
            self.update_calendar()

    def on_remove_mask(self, mask_id):
        # Запрос подтверждения
        if not messagebox.askyesno("Подтверждение", "Удалить выбранную маску?"):
            return
        self.model.remove_mask(mask_id)
        self._refresh_left_panel()
        self.update_calendar()

    def on_add_instance(self):
        print("Добавление инстанса (заглушка)")

    def on_remove_instance(self, index):
        print(f"Удаление инстанса с индексом {index} (заглушка)")

    def on_close(self):
        self.model.save_to_file("data.json")
        self.view.destroy()
    # ---------- Завершение работы ----------
    def on_close(self):
        """Сохранить данные в файл и закрыть окно."""
        self.model.save_to_file("data.json")
        self.view.destroy()