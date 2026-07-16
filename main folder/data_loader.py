import pandas as pd
import os
import re

class DataLoader:
    """Відповідає за зчитування та очищення даних з Excel"""
    
    @staticmethod
    def get_clean_data(file_path):
        """Знаходить файл та повертає список чистих рядків"""
        target_path = DataLoader._resolve_path(file_path)
        
        if not target_path:
            print(f"[ERROR] Файл {file_path} не знайдено!")
            return []

        try:
            # header=None дозволяє працювати з файлами без назв колонок
            df = pd.read_excel(target_path, header=None)
            return df.dropna(how='all').values.tolist()
        except Exception as e:
            print(f"[ERROR] Помилка при читанні Excel: {e}")
            return []

    @staticmethod
    def get_config_data(file_path, sheet_name="Налаштування"):
        """
        Читає аркуш 'Налаштування' з Excel-файлу та повертає dict
        {КЛЮЧ: значення}, які потім підставляються в Config.

        Якщо аркуша немає, файл не знайдено, або сталася помилка —
        повертає порожній dict, і в такому разі config.py
        просто використає значення за замовчуванням, прописані в коді.
        """
        target_path = DataLoader._resolve_path(file_path)
        if not target_path:
            return {}

        try:
            df = pd.read_excel(target_path, sheet_name=sheet_name, header=0)
            # Беремо перший стовпець як ключ, останній як значення —
            # так спрацює, навіть якщо менеджер перейменує заголовки колонок.
            result = {}
            for _, row in df.iterrows():
                key = row.iloc[0]
                value = row.iloc[-1]
                if pd.isna(key):
                    continue
                result[str(key).strip()] = DataLoader.format_to_str(value)
            return result
        except Exception as e:
            print(f"[WARN] Не вдалося прочитати аркуш '{sheet_name}': {e}. "
                  f"Використовую значення за замовчуванням.")
            return {}

    @staticmethod
    def _resolve_path(filename):
        """Шукає файл у поточному та вкладених каталогах"""
        if os.path.exists(filename): return filename
        alt = os.path.join("main folder", filename)
        return alt if os.path.exists(alt) else None

    @staticmethod
    def format_to_str(val):
        """Перетворює технічні типи даних Excel у читабельний текст"""
        if pd.isna(val): return ""
        # Видаляємо .0 у цілих чисел (наприклад 12.0 -> 12)
        if isinstance(val, float) and val.is_integer():
            return str(int(val))
        return str(val).strip()

    @staticmethod
    def format_date_to_str(val):
        """
        Приводить значення колонки 'дата' до формату ДД.ММ.РРРР.
        Працює як з реальними датами Excel, так і з текстом на кшталт '7/13/2026'.
        Якщо розпізнати дату не вдалося - повертає значення як є (не ламає етикетку).
        """
        if pd.isna(val) or val == "":
            return ""
        try:
            parsed = pd.to_datetime(val)
            return parsed.strftime("%d.%m.%Y")
        except Exception:
            return DataLoader.format_to_str(val)

    @staticmethod
    def get_capacity_table(file_path, sheet_name="Місткість"):
        """
        Читає аркуш 'Місткість' з Excel: діапазони сторінок і
        максимальну кількість штук в 1 пачці для кожного діапазону.
        Повертає список кортежів (від, до, макс_кількість).
        Якщо аркуша немає або він порожній - повертає [] (розбиття не відбудеться).
        """
        target_path = DataLoader._resolve_path(file_path)
        if not target_path:
            return []

        try:
            df = pd.read_excel(target_path, sheet_name=sheet_name, header=0)
            table = []
            for _, row in df.iterrows():
                try:
                    low = int(row.iloc[0])
                    high = int(row.iloc[1])
                    capacity = int(row.iloc[2])
                    table.append((low, high, capacity))
                except (ValueError, TypeError):
                    continue  # пропускаємо порожні/биті рядки
            return table
        except Exception as e:
            print(f"[WARN] Не вдалося прочитати аркуш '{sheet_name}': {e}. "
                  f"Розбиття на пачки не застосовується.")
            return []

    @staticmethod
    def _extract_page_number(val):
        """
        Витягує число сторінок навіть якщо є додаткова позначка
        (наприклад '2cr' - 2 кольорові сторінки -> повертає 2).
        """
        s = str(val).strip()
        match = re.match(r"(\d+)", s)
        return int(match.group(1)) if match else None

    @staticmethod
    def _get_capacity_for_pages(pages_val, capacity_table):
        """Знаходить максимальну кількість штук в пачці для даної кількості сторінок."""
        page_num = DataLoader._extract_page_number(pages_val)
        if page_num is None:
            return None
        for low, high, capacity in capacity_table:
            if low <= page_num <= high:
                return capacity
        return None

    @staticmethod
    def split_rows_by_capacity(rows, capacity_table, qty_idx=1, pages_idx=3):
        """
        Розбиває рядок замовлення на кілька, якщо кількість (qty_idx)
        перевищує максимальну місткість пачки для відповідної кількості
        сторінок (pages_idx), згідно з таблицею 'Місткість'.

        Приклад: кількість=168, сторінок=48 (макс. 100/пачку) ->
        два рядки: 100 і 68 (значення сторінок лишається те саме).

        Якщо таблиця порожня, кількість сторінок не розпізнано, або
        кількість <= максимуму - рядок лишається без змін.
        """
        if not capacity_table:
            return rows

        result = []
        for row in rows:
            if len(row) <= max(qty_idx, pages_idx):
                result.append(row)
                continue

            try:
                qty = int(float(row[qty_idx]))
            except (TypeError, ValueError):
                result.append(row)
                continue

            capacity = DataLoader._get_capacity_for_pages(row[pages_idx], capacity_table)

            if not capacity or qty <= capacity:
                result.append(row)
                continue

            remaining = qty
            while remaining > 0:
                chunk = min(capacity, remaining)
                new_row = list(row)
                new_row[qty_idx] = chunk
                result.append(new_row)
                remaining -= chunk

        return result
