# models.py
import json
from dataclasses import dataclass, field, asdict
from datetime import date, time, timedelta
from typing import List, Optional, Dict, Any
import os

# ---------------------- Dataclasses ----------------------

@dataclass
class MaskRule:
    """Правило маски: временной интервал с названием."""
    start_time: time
    end_time: time
    title: Optional[str] = None


@dataclass
class Mask:
    """Маска – шаблон повторяющихся событий."""
    id: int
    name: str
    description: str = ""
    days_of_week: List[int] = field(default_factory=list)  # 0=пн, 6=вс
    rules: List[MaskRule] = field(default_factory=list)
    color: str = "#cccccc"


@dataclass
class Instance:
    """Экземпляр маски – привязан к конкретному периоду с исключениями."""
    id: int
    mask_id: int
    name: str
    start_date: date
    end_date: date
    exceptions: List[date] = field(default_factory=list)
    color: Optional[str] = None   # если None, используется цвет маски
    visible: bool = True


@dataclass
class SpotEvent:
    """Разовое событие, не привязанное к маске."""
    id: int
    date: date
    start_time: time
    end_time: time
    title: str
    color: str = "#ff9999"


@dataclass
class CalendarEvent:
    """Событие для отрисовки в календаре (объединяет данные из Instance и SpotEvent)."""
    date: date
    start_time: time
    end_time: time
    title: str
    color: str
    source_id: Optional[int] = None   # id инстанса или точечного события


# ---------------------- CalendarModel ----------------------

class CalendarModel:
    """Модель данных приложения. Хранит маски, инстансы, точечные события.
       Предоставляет методы для управления и получения событий на диапазон дат.
    """

    def __init__(self, data_file: Optional[str] = None):
        self.masks: List[Mask] = []
        self.instances: List[Instance] = []
        self.spot_events: List[SpotEvent] = []

        # Счётчики для новых ID (будут обновлены при загрузке)
        self._next_mask_id = 1
        self._next_instance_id = 1
        self._next_spot_id = 1

        if data_file and os.path.exists(data_file):
                try:
                    self.load_from_file(data_file)
                    print(f"Данные загружены из {data_file}")
                except (json.JSONDecodeError, KeyError, ValueError) as e:
                    print(f"Ошибка загрузки {data_file}: {e}. Создаём тестовые данные.")
                    self._create_test_data()
        else:
            self._create_test_data()
            if data_file:
                print(f"Файл {data_file} не найден. Созданы тестовые данные.")

    # ---------- Вспомогательные методы для ID ----------
    def _get_next_mask_id(self) -> int:
        while True:
            if not any(m.id == self._next_mask_id for m in self.masks):
                return self._next_mask_id
            self._next_mask_id += 1

    def _get_next_instance_id(self) -> int:
        while True:
            if not any(i.id == self._next_instance_id for i in self.instances):
                return self._next_instance_id
            self._next_instance_id += 1

    def _get_next_spot_id(self) -> int:
        while True:
            if not any(s.id == self._next_spot_id for s in self.spot_events):
                return self._next_spot_id
            self._next_spot_id += 1

    # ---------- CRUD для масок ----------
    def add_mask(self, mask: Mask) -> int:
        if mask.id is None or mask.id == 0:  # если ID не задан
            mask.id = self._get_next_mask_id()
        self.masks.append(mask)
        # Обновляем счётчик
        if mask.id >= self._next_mask_id:
            self._next_mask_id = mask.id + 1
        return mask.id

    def remove_mask(self, mask_id: int) -> None:
        self.masks = [m for m in self.masks if m.id != mask_id]
        # Удаляем все инстансы, ссылающиеся на эту маску
        self.instances = [i for i in self.instances if i.mask_id != mask_id]

    def get_mask(self, mask_id: int) -> Optional[Mask]:
        for m in self.masks:
            if m.id == mask_id:
                return m
        return None

    # ---------- CRUD для инстансов ----------
    def add_instance(self, instance: Instance) -> int:
        if instance.id is None or instance.id == 0:
            instance.id = self._get_next_instance_id()
        self.instances.append(instance)
        if instance.id >= self._next_instance_id:
            self._next_instance_id = instance.id + 1
        return instance.id

    def remove_instance(self, instance_id: int) -> None:
        self.instances = [i for i in self.instances if i.id != instance_id]

    def toggle_instance_visibility(self, instance_id: int, visible: bool) -> None:
        for inst in self.instances:
            if inst.id == instance_id:
                inst.visible = visible
                break

    # ---------- CRUD для точечных событий ----------
    def add_spot_event(self, event: SpotEvent) -> int:
        if event.id is None or event.id == 0:
            event.id = self._get_next_spot_id()
        self.spot_events.append(event)
        if event.id >= self._next_spot_id:
            self._next_spot_id = event.id + 1
        return event.id

    def remove_spot_event(self, event_id: int) -> None:
        self.spot_events = [e for e in self.spot_events if e.id != event_id]

    # ---------- Получение событий для отображения ----------
    def get_events(self, start: date, end: date) -> List[CalendarEvent]:
        """Возвращает все события (из точечных событий и инстансов),
           попадающие в диапазон [start, end] (включительно).
        """
        events: List[CalendarEvent] = []

        # 1. Точечные события
        for se in self.spot_events:
            if start <= se.date <= end:
                events.append(CalendarEvent(
                    date=se.date,
                    start_time=se.start_time,
                    end_time=se.end_time,
                    title=se.title,
                    color=se.color,
                    source_id=se.id
                ))

        # 2. События от масок
        for mask in self.masks:
            current = start
            while current <= end:
                if current.weekday() in mask.days_of_week:
                    for rule in mask.rules:
                        events.append(CalendarEvent(
                            date=current,
                            start_time=rule.start_time,
                            end_time=rule.end_time,
                            title=rule.title or mask.name,
                            color=mask.color,
                            source_id=None   # признак события маски
                        ))
                current += timedelta(days=1)
    
        # # 3. Инстансы
        # for inst in self.instances:
        #     if not inst.visible:
        #         continue
        #     mask = self.get_mask(inst.mask_id)
        #     if not mask:
        #         # Если маска удалена, инстанс должен был быть удалён, но на всякий случай пропускаем
        #         continue

        #     # Обрезаем период инстанса запрашиваемым диапазоном
        #     inst_start = max(inst.start_date, start)
        #     inst_end = min(inst.end_date, end)
        #     if inst_start > inst_end:
        #         continue

        #     current = inst_start
        #     while current <= inst_end:
        #         # Проверка исключений
        #         if current in inst.exceptions:
        #             current += timedelta(days=1)
        #             continue

        #         # Проверка дня недели
        #         if current.weekday() in mask.days_of_week:
        #             for rule in mask.rules:
        #                 events.append(CalendarEvent(
        #                     date=current,
        #                     start_time=rule.start_time,
        #                     end_time=rule.end_time,
        #                     title=rule.title or mask.name,
        #                     color=inst.color or mask.color,
        #                     source_id=inst.id
        #                 ))
        #         current += timedelta(days=1)

        # Можно отсортировать все события по дате и времени (полезно для отображения)
    
        events.sort(key=lambda e: (e.date, e.start_time))
        return events
    
    # ---------- Сериализация в JSON ----------
    def to_dict(self) -> Dict[str, Any]:
        """Преобразует модель в словарь для JSON."""
        def convert(obj):
            if isinstance(obj, (date, time)):
                return obj.isoformat()
            elif isinstance(obj, MaskRule):
                return {
                    'start_time': obj.start_time.isoformat(),
                    'end_time': obj.end_time.isoformat(),
                    'title': obj.title
                }
            else:
                # Для dataclass используем asdict, но рекурсивно обрабатываем date/time
                return asdict(obj)

        data = {
            'masks': [],
            'instances': [],
            'spot_events': [],
            'next_ids': {
                'mask': self._next_mask_id,
                'instance': self._next_instance_id,
                'spot': self._next_spot_id
            }
        }

        for mask in self.masks:
            mask_dict = {
                'id': mask.id,
                'name': mask.name,
                'description': mask.description,
                'days_of_week': mask.days_of_week,
                'color': mask.color,
                'rules': [convert(r) for r in mask.rules]
            }
            data['masks'].append(mask_dict)

        for inst in self.instances:
            inst_dict = {
                'id': inst.id,
                'mask_id': inst.mask_id,
                'name': inst.name,
                'start_date': inst.start_date.isoformat(),
                'end_date': inst.end_date.isoformat(),
                'exceptions': [d.isoformat() for d in inst.exceptions],
                'color': inst.color,
                'visible': inst.visible
            }
            data['instances'].append(inst_dict)

        for se in self.spot_events:
            se_dict = {
                'id': se.id,
                'date': se.date.isoformat(),
                'start_time': se.start_time.isoformat(),
                'end_time': se.end_time.isoformat(),
                'title': se.title,
                'color': se.color
            }
            data['spot_events'].append(se_dict)

        return data

    def save_to_file(self, path: str) -> None:
        """Сохраняет модель в JSON-файл."""
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(self.to_dict(), f, ensure_ascii=False, indent=2)

    def load_from_file(self, path: str) -> None:
        """Загружает модель из JSON-файла."""
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        self.masks.clear()
        self.instances.clear()
        self.spot_events.clear()

        # Загрузка масок
        for m in data.get('masks', []):
            rules = []
            for r in m.get('rules', []):
                rules.append(MaskRule(
                    start_time=time.fromisoformat(r['start_time']),
                    end_time=time.fromisoformat(r['end_time']),
                    title=r.get('title')
                ))
            mask = Mask(
                id=m['id'],
                name=m['name'],
                description=m.get('description', ''),
                days_of_week=m.get('days_of_week', []),
                rules=rules,
                color=m.get('color', '#cccccc')
            )
            self.masks.append(mask)

        # Загрузка инстансов
        for i in data.get('instances', []):
            instance = Instance(
                id=i['id'],
                mask_id=i['mask_id'],
                name=i['name'],
                start_date=date.fromisoformat(i['start_date']),
                end_date=date.fromisoformat(i['end_date']),
                exceptions=[date.fromisoformat(d) for d in i.get('exceptions', [])],
                color=i.get('color'),
                visible=i.get('visible', True)
            )
            self.instances.append(instance)

        # Загрузка точечных событий
        for s in data.get('spot_events', []):
            spot = SpotEvent(
                id=s['id'],
                date=date.fromisoformat(s['date']),
                start_time=time.fromisoformat(s['start_time']),
                end_time=time.fromisoformat(s['end_time']),
                title=s['title'],
                color=s.get('color', '#ff9999')
            )
            self.spot_events.append(spot)

        # Восстановление счётчиков ID
        next_ids = data.get('next_ids', {})
        self._next_mask_id = next_ids.get('mask', 1)
        self._next_instance_id = next_ids.get('instance', 1)
        self._next_spot_id = next_ids.get('spot', 1)

    # ---------- Создание тестовых данных ----------
    def _create_test_data(self):
        """Инициализирует модель тестовыми данными согласно ТЗ."""
        today = date.today()
        first_day = today.replace(day=1)
        # последний день месяца
        if today.month == 12:
            last_day = today.replace(day=31)
        else:
            last_day = (today.replace(day=1, month=today.month+1) - timedelta(days=1))

        # Маска "Рабочая неделя"
        mask = Mask(
            id=self._get_next_mask_id(),
            name="Рабочая неделя",
            description="Стандартная рабочая неделя",
            days_of_week=[0, 1, 2, 3, 4],  # Пн-Пт
            rules=[
                MaskRule(start_time=time(10, 0), end_time=time(11, 0), title="Совещание"),
                MaskRule(start_time=time(13, 0), end_time=time(14, 0), title="Обед")
            ],
            color="#90EE90"
        )
        self.add_mask(mask)

        # Инстанс на текущий месяц (исключение: завтра)
        tomorrow = today + timedelta(days=1)
        instance = Instance(
            id=self._get_next_instance_id(),
            mask_id=mask.id,
            name="Рабочая неделя (текущий месяц)",
            start_date=first_day,
            end_date=last_day,
            exceptions=[tomorrow],
            color=None,
            visible=True
        )
        self.add_instance(instance)

        # Точечное событие на сегодня
        spot = SpotEvent(
            id=self._get_next_spot_id(),
            date=today,
            start_time=time(18, 0),
            end_time=time(19, 0),
            title="Тренировка",
            color="#FFB6C1"
        )
        self.add_spot_event(spot)