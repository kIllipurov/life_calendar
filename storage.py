import json
import os
from datetime import datetime  # обязательно так, чтобы datetime был класс

DATA_DIR = "data"
MASKS_FILE = os.path.join(DATA_DIR, "masks.json")
INSTANCES_FILE = os.path.join(DATA_DIR, "instances.json")


def ensure_files():
    """
    Создаёт папку data и пустые JSON-файлы, если их нет
    """
    os.makedirs(DATA_DIR, exist_ok=True)

    if not os.path.exists(MASKS_FILE):
        with open(MASKS_FILE, "w", encoding="utf-8") as f:
            json.dump({}, f, indent=2, ensure_ascii=False)

    if not os.path.exists(INSTANCES_FILE):
        with open(INSTANCES_FILE, "w", encoding="utf-8") as f:
            json.dump({}, f, indent=2, ensure_ascii=False)


# ---------------- Маски ----------------
def load_masks():
    """
    Загружает маски из masks.json с корректной кодировкой UTF-8
    """
    with open(MASKS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_masks(data):
    """
    Сохраняет маски в masks.json в UTF-8 с кириллицей
    """
    with open(MASKS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ---------------- Инстансы ----------------
def load_instances():
    """
    Загружает инстансы из instances.json с корректной кодировкой UTF-8
    """
    with open(INSTANCES_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_instances(data):
    """
    Сохраняет инстансы в instances.json в UTF-8 с кириллицей
    """
    with open(INSTANCES_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def parse_time(dt_str):
    """
    Преобразует строку "YYYY-MM-DD HH:MM" в datetime.
    """
    return datetime.strptime(dt_str, "%Y-%m-%d %H:%M")
