import json
import os
from datetime import datetime, timedelta

DATA_DIR = "data"
MASKS_FILE = os.path.join(DATA_DIR, "masks.json")
INSTANCES_FILE = os.path.join(DATA_DIR, "instances.json")

# -------------------------
# Работа с файлами
# -------------------------
def ensure_files():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(MASKS_FILE):
        with open(MASKS_FILE, "w", encoding="utf-8") as f:
            json.dump({}, f)
    if not os.path.exists(INSTANCES_FILE):
        with open(INSTANCES_FILE, "w", encoding="utf-8") as f:
            json.dump({}, f)


def load_masks():
    with open(MASKS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_masks(masks):
    with open(MASKS_FILE, "w", encoding="utf-8") as f:
        json.dump(masks, f, indent=2, ensure_ascii=False)


def load_instances():
    with open(INSTANCES_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_instances(instances):
    with open(INSTANCES_FILE, "w", encoding="utf-8") as f:
        json.dump(instances, f, indent=2, ensure_ascii=False)


# -------------------------
# Работа с календарем
# -------------------------
def parse_time(t: str):
    return datetime.strptime(t, "%Y-%m-%d %H:%M")


def build_calendar():
    masks = load_masks()
    instances = load_instances()
    events = []

    for inst in instances.values():
        if not inst["active"]:
            continue
        events.extend([{
            "mask_name": masks[inst["template_id"]]["name"],
            "title": e["title"],
            "start": e["start"],
            "end": e["end"],
        } for e in inst.get("events", [])])

    events.sort(key=lambda x: parse_time(x["start"]))
    return events


def check_conflicts(events):
    conflicts = []
    for i in range(len(events)):
        for j in range(i + 1, len(events)):
            start1 = parse_time(events[i]["start"])
            end1 = parse_time(events[i]["end"])
            start2 = parse_time(events[j]["start"])
            end2 = parse_time(events[j]["end"])
            if start1 < end2 and start2 < end1:
                conflicts.append((events[i], events[j]))
    return conflicts


# -------------------------
# Действия
# -------------------------
def show_calendar():
    events = build_calendar()
    conflicts = check_conflicts(events)
    if not events:
        print("Календарь пуст")
        return

    print("\n=== КАЛЕНДАРЬ ===")
    for e in events:
        print(f"{e['mask_name']} | {e['start']} - {e['end']} | {e['title']}")
    if conflicts:
        print("\n!!! Конфликты !!!")
        for a, b in conflicts:
            print(f"{a['title']} ↔ {b['title']}")
    print("=================\n")


# -------- Маски --------
def create_mask():
    masks = load_masks()
    name = input("Название маски: ").strip()
    if not name:
        print("Имя не может быть пустым")
        return
    mask_id = name.lower().replace(" ", "_")
    if mask_id in masks:
        print("Маска уже существует")
        return
    masks[mask_id] = {"id": mask_id, "name": name, "events": []}
    save_masks(masks)
    print(f"Маска '{name}' создана")


def add_event_to_mask():
    masks = load_masks()
    if not masks:
        print("Сначала создайте маску")
        return
    print("Маски:")
    for i, m in enumerate(masks.values()):
        print(f"{i}) {m['name']}")
    choice = input("Выберите номер маски: ").strip()
    if not choice.isdigit() or int(choice) < 0 or int(choice) >= len(masks):
        print("Неверный выбор")
        return
    mask_id = list(masks.keys())[int(choice)]
    title = input("Название события: ").strip()
    start = input("Начало (YYYY-MM-DD HH:MM): ").strip()
    end = input("Конец (YYYY-MM-DD HH:MM): ").strip()
    masks[mask_id]["events"].append({
        "id": title.lower().replace(" ", "_"),
        "title": title,
        "start": start,
        "end": end
    })
    save_masks(masks)
    print(f"Событие '{title}' добавлено в маску '{masks[mask_id]['name']}'")


def remove_event_from_mask():
    masks = load_masks()
    if not masks:
        print("Масок нет")
        return
    print("Маски:")
    for i, m in enumerate(masks.values()):
        print(f"{i}) {m['name']}")
    choice = input("Выберите номер маски: ").strip()
    if not choice.isdigit() or int(choice) < 0 or int(choice) >= len(masks):
        print("Неверный выбор")
        return
    mask_id = list(masks.keys())[int(choice)]
    events = masks[mask_id]["events"]
    if not events:
        print("Событий нет")
        return
    print("События:")
    for i, e in enumerate(events):
        print(f"{i}) {e['title']}")
    e_choice = input("Выберите событие для удаления: ").strip()
    if not e_choice.isdigit() or int(e_choice) < 0 or int(e_choice) >= len(events):
        print("Неверный выбор")
        return
    removed = events.pop(int(e_choice))
    save_masks(masks)
    print(f"Событие '{removed['title']}' удалено из маски '{masks[mask_id]['name']}'")


def remove_mask():
    masks = load_masks()
    if not masks:
        print("Масок нет")
        return
    print("Маски:")
    for i, m in enumerate(masks.values()):
        print(f"{i}) {m['name']}")
    choice = input("Выберите номер маски для удаления: ").strip()
    if not choice.isdigit() or int(choice) < 0 or int(choice) >= len(masks):
        print("Неверный выбор")
        return
    mask_id = list(masks.keys())[int(choice)]
    confirm = input(f"Удалить маску '{masks[mask_id]['name']}'? (y/n): ").strip().lower()
    if confirm != "y":
        print("Отмена")
        return
    masks.pop(mask_id)
    save_masks(masks)
    print("Маска удалена")


# -------- Инстансы --------
def create_instance():
    masks = load_masks()
    if not masks:
        print("Сначала создайте маску")
        return
    print("Маски:")
    for i, m in enumerate(masks.values()):
        print(f"{i}) {m['name']}")
    choice = input("Выберите номер маски для инстанса: ").strip()
    if not choice.isdigit() or int(choice) < 0 or int(choice) >= len(masks):
        print("Неверный выбор")
        return
    mask_id = list(masks.keys())[int(choice)]
    mask = masks[mask_id]

    instances = load_instances()
    inst_id = input("ID нового инстанса: ").strip()
    if not inst_id:
        print("ID не может быть пустым")
        return
    if inst_id in instances:
        print("Инстанс с таким ID уже существует")
        return

    instances[inst_id] = {
        "id": inst_id,
        "template_id": mask_id,
        "active": True,
        "events": [e.copy() for e in mask["events"]]
    }
    save_instances(instances)
    print(f"Инстанс '{inst_id}' создан на основе маски '{mask['name']}' и включен")


def add_event_to_instance():
    instances = load_instances()
    if not instances:
        print("Инстансов нет")
        return
    print("Инстансы:")
    for i, inst in enumerate(instances.values()):
        print(f"{i}) {inst['id']}")
    choice = input("Выберите номер инстанса: ").strip()
    if not choice.isdigit() or int(choice) < 0 or int(choice) >= len(instances):
        print("Неверный выбор")
        return
    inst_id = list(instances.keys())[int(choice)]
    title = input("Название события: ").strip()
    start = input("Начало (YYYY-MM-DD HH:MM): ").strip()
    end = input("Конец (YYYY-MM-DD HH:MM): ").strip()
    instances[inst_id]["events"].append({
        "id": title.lower().replace(" ", "_"),
        "title": title,
        "start": start,
        "end": end
    })
    save_instances(instances)
    print(f"Событие '{title}' добавлено в инстанс '{inst_id}'")


def remove_event_from_instance():
    instances = load_instances()
    if not instances:
        print("Инстансов нет")
        return
    print("Инстансы:")
    for i, inst in enumerate(instances.values()):
        print(f"{i}) {inst['id']}")
    choice = input("Выберите номер инстанса: ").strip()
    if not choice.isdigit() or int(choice) < 0 or int(choice) >= len(instances):
        print("Неверный выбор")
        return
    inst_id = list(instances.keys())[int(choice)]
    events = instances[inst_id]["events"]
    if not events:
        print("Событий нет")
        return
    print("События:")
    for i, e in enumerate(events):
        print(f"{i}) {e['title']}")
    e_choice = input("Выберите событие для удаления: ").strip()
    if not e_choice.isdigit() or int(e_choice) < 0 or int(e_choice) >= len(events):
        print("Неверный выбор")
        return
    removed = events.pop(int(e_choice))
    save_instances(instances)
    print(f"Событие '{removed['title']}' удалено из инстанса '{inst_id}'")


def remove_instance():
    instances = load_instances()
    if not instances:
        print("Инстансов нет")
        return
    print("Инстансы:")
    for i, inst in enumerate(instances.values()):
        print(f"{i}) {inst['id']}")
    choice = input("Выберите номер инстанса для удаления: ").strip()
    if not choice.isdigit() or int(choice) < 0 or int(choice) >= len(instances):
        print("Неверный выбор")
        return
    inst_id = list(instances.keys())[int(choice)]
    confirm = input(f"Удалить инстанс '{inst_id}'? (y/n): ").strip().lower()
    if confirm != "y":
        print("Отмена")
        return
    instances.pop(inst_id)
    save_instances(instances)
    print("Инстанс удален")

def toggle_instance():
    instances = load_instances()
    if not instances:
        print("Нет инстансов")
        return
    print("Инстансы:")
    for i, inst in enumerate(instances.values()):
        print(f"{i}) {inst['id']} ({'ON' if inst['active'] else 'OFF'})")
    idx = input("Выберите номер для включения/выключения: ").strip()
    if not idx.isdigit():
        print("Неверный ввод")
        return
    idx = int(idx)
    if idx < 0 or idx >= len(instances):
        print("Номер вне диапазона")
        return
    inst_id = list(instances.keys())[idx]
    instances[inst_id]["active"] = not instances[inst_id]["active"]
    save_instances(instances)
    print(f"Инстанс '{inst_id}' теперь {'ON' if instances[inst_id]['active'] else 'OFF'}")

# -------- Очистка --------
def clear_calendar():
    confirm = input("Очистить все маски и инстансы? (y/n): ").strip().lower()
    if confirm != "y":
        print("Отмена")
        return
    save_masks({})
    save_instances({})
    print("Календарь полностью очищен")

# -------- Редактирование событий --------
def edit_event_in_mask():
    masks = load_masks()
    if not masks:
        print("Масок нет")
        return
    print("Маски:")
    for i, m in enumerate(masks.values()):
        print(f"{i}) {m['name']}")
    choice = input("Выберите номер маски: ").strip()
    if not choice.isdigit() or int(choice) < 0 or int(choice) >= len(masks):
        print("Неверный выбор")
        return
    mask_id = list(masks.keys())[int(choice)]
    events = masks[mask_id]["events"]
    if not events:
        print("Событий нет")
        return
    print("События:")
    for i, e in enumerate(events):
        print(f"{i}) {e['title']} | {e['start']} - {e['end']}")
    e_choice = input("Выберите событие для редактирования: ").strip()
    if not e_choice.isdigit() or int(e_choice) < 0 or int(e_choice) >= len(events):
        print("Неверный выбор")
        return
    event = events[int(e_choice)]
    new_title = input(f"Название ({event['title']}): ").strip()
    new_start = input(f"Начало ({event['start']}): ").strip()
    new_end = input(f"Конец ({event['end']}): ").strip()
    if new_title:
        event['title'] = new_title
        event['id'] = new_title.lower().replace(" ", "_")
    if new_start:
        event['start'] = new_start
    if new_end:
        event['end'] = new_end
    save_masks(masks)
    print("Событие обновлено")


def edit_event_in_instance():
    instances = load_instances()
    if not instances:
        print("Инстансов нет")
        return
    print("Инстансы:")
    for i, inst in enumerate(instances.values()):
        print(f"{i}) {inst['id']}")
    choice = input("Выберите номер инстанса: ").strip()
    if not choice.isdigit() or int(choice) < 0 or int(choice) >= len(instances):
        print("Неверный выбор")
        return
    inst_id = list(instances.keys())[int(choice)]
    events = instances[inst_id]["events"]
    if not events:
        print("Событий нет")
        return
    print("События:")
    for i, e in enumerate(events):
        print(f"{i}) {e['title']} | {e['start']} - {e['end']}")
    e_choice = input("Выберите событие для редактирования: ").strip()
    if not e_choice.isdigit() or int(e_choice) < 0 or int(e_choice) >= len(events):
        print("Неверный выбор")
        return
    event = events[int(e_choice)]
    new_title = input(f"Название ({event['title']}): ").strip()
    new_start = input(f"Начало ({event['start']}): ").strip()
    new_end = input(f"Конец ({event['end']}): ").strip()
    if new_title:
        event['title'] = new_title
        event['id'] = new_title.lower().replace(" ", "_")
    if new_start:
        event['start'] = new_start
    if new_end:
        event['end'] = new_end
    save_instances(instances)
    print("Событие обновлено")

# -------------------------
# Логическая модель дня
# -------------------------
def show_day_input():
    date_str = input("Введите дату (YYYY-MM-DD): ").strip()
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        print("Неверный формат даты! Используйте YYYY-MM-DD")
        return
    show_day(date_str)


def show_day(date_str):
    instances = load_instances()
    masks = load_masks()

    # собираем все активные события на этот день
    events = []
    for inst in instances.values():
        if not inst["active"]:
            continue
        for e in inst["events"]:
            start_dt = parse_time(e["start"])
            end_dt = parse_time(e["end"])
            if start_dt.date() == datetime.strptime(date_str, "%Y-%m-%d").date():
                events.append({
                    "title": e["title"],
                    "start": start_dt,
                    "end": end_dt,
                    "mask_name": masks[inst["template_id"]]["name"]
                })

    # выводим день почасово
    print(f"\n=== День {date_str} ===")
    current = datetime.strptime(date_str + " 00:00", "%Y-%m-%d %H:%M")
    end_day = datetime.strptime(date_str + " 23:59", "%Y-%m-%d %H:%M")

    while current <= end_day:
        slot_end = current + timedelta(hours=1)
        slot_events = [e for e in events if not (e["end"] <= current or e["start"] >= slot_end)]
        if slot_events:
            for e in slot_events:
                print(f"{current.strftime('%H:%M')} - {slot_end.strftime('%H:%M')} | {e['title']} ({e['mask_name']})")
        else:
            print(f"{current.strftime('%H:%M')} - {slot_end.strftime('%H:%M')} | ---")
        current = slot_end
    print("======================\n")

# -------------------------
# Вывод инстансов и масок
# -------------------------
# -------- Показать все маски --------
def show_masks():
    masks = load_masks()
    if not masks:
        print("Масок нет")
        return
    print("\n=== ВСЕ МАСКИ ===")
    for m in masks.values():
        print(f"- {m['name']} (ID: {m['id']})")
        if m["events"]:
            for e in m["events"]:
                print(f"    {e['start']} - {e['end']} | {e['title']}")
        else:
            print("    Нет событий")
    print("=================\n")


# -------- Показать все инстансы --------
def show_instances():
    instances = load_instances()
    masks = load_masks()
    if not instances:
        print("Инстансов нет")
        return
    print("\n=== ВСЕ ИНСТАНСЫ ===")
    for inst in instances.values():
        mask_name = masks.get(inst["template_id"], {}).get("name", "???")
        status = "ВКЛ" if inst["active"] else "ВЫКЛ"
        print(f"- ID: {inst['id']} | Маска: {mask_name} | Статус: {status}")
        if inst["events"]:
            for e in inst["events"]:
                print(f"    {e['start']} - {e['end']} | {e['title']}")
        else:
            print("    Нет событий")
    print("===================\n")

# -------------------------
# Главное меню
# -------------------------
def main():
    ensure_files()
    while True:
        print("\n=== LIFE CALENDAR ===")
        print("1) Показать календарь")
        print("2) Создать маску")
        print("3) Добавить событие в маску")
        print("4) Удалить событие из маски")
        print("5) Редактировать событие в маске")
        print("6) Создать инстанс маски")
        print("7) Добавить событие в инстанс")
        print("8) Удалить событие из инстанса")
        print("9) Редактировать событие в инстансе")
        print("10) Включить/выключить инстанс")
        print("11) Удалить инстанс")
        print("12) Удалить маску")
        print("13) Очистить календарь")
        print("14) Вывести день")
        print("15) Показать все маски")
        print("16) Показать все инстансы")
        print("0) Выйти")
        choice = input("Выберите действие: ").strip()

        if choice == "1":
            show_calendar()
        elif choice == "2":
            create_mask()
        elif choice == "3":
            add_event_to_mask()
        elif choice == "4":
            remove_event_from_mask()
        elif choice == "5":
            edit_event_in_mask()
        elif choice == "6":
            create_instance()
        elif choice == "7":
            add_event_to_instance()
        elif choice == "8":
            remove_event_from_instance()
        elif choice == "9":
            edit_event_in_instance()
        elif choice == "10":
            remove_instance()
        elif choice == "11":
            remove_instance()
        elif choice == "12":
            remove_mask()
        elif choice == "13":
            clear_calendar()
        elif choice == "14":
            show_day_input()
        elif choice == "15":
            show_masks()
        elif choice == "16":
            show_instances()
        elif choice == "0":
            print("Выход")
            break
        else:
            print("Неверный выбор")


if __name__ == "__main__":
    main()
