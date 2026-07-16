from reportlab.lib.units import mm
from data_loader import DataLoader

EXCEL_FILE = "labels_data.xlsx"

# --- ЗНАЧЕННЯ ЗА ЗАМОВЧУВАННЯМ ---
# Використовуються, тільки якщо в Excel не вдалося прочитати аркуш
# "Налаштування" (файл відсутній, аркуш видалили, і т.п.).
_DEFAULTS = {
    "RECEIVER_NAME": "Відправник",
    "DOCK_GATE": "STREET & NR, POST CODE & PLACE, GATE NR ETC",
    "SUPPLIER_CODE": "SUPPLIER CODE",
    "SUPPLIER_NAME": "Отримувач",
    "SUPPLIER_ADDRESS": "вул.якась , 1, 12345 Місто",
    "DESCRIPTION": "",
    "ENG_CHANGES": "",
    "BATCH_NO": "",
}

# Читаємо аркуш "Налаштування" з Excel. Менеджер редагує значення там,
# а не в цьому файлі.
_settings = DataLoader.get_config_data(EXCEL_FILE)


def _get(key):
    """Бере значення з Excel, якщо воно там є і не порожнє; інакше - дефолт."""
    value = _settings.get(key)
    if value:
        return value
    return _DEFAULTS[key]


class Config:
    """Константи та статична інформація проекту"""
    EXCEL_FILE = EXCEL_FILE

    # --- ДАНІ ОТРИМУВАЧА (RECEIVER) ---
    RECEIVER_NAME = _get("RECEIVER_NAME")
    DOCK_GATE = _get("DOCK_GATE")

    # --- ДАНІ ПОСТАЧАЛЬНИКА (SUPPLIER) ---
    SUPPLIER_CODE = _get("SUPPLIER_CODE")
    SUPPLIER_NAME = _get("SUPPLIER_NAME")
    SUPPLIER_ADDRESS = _get("SUPPLIER_ADDRESS")

    # --- СТАТИЧНІ ДАНІ ДЛЯ ЕТИКЕТКИ ---
    DESCRIPTION = _get("DESCRIPTION")
    ENG_CHANGES = _get("ENG_CHANGES")
    BATCH_NO = _get("BATCH_NO")

    # Геометрія
    LABEL_W = 210 * mm
    LABEL_H = 148.5 * mm
    MARGIN = 5 * mm