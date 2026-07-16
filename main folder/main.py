import time
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from config import Config
from data_loader import DataLoader
from renderer import LabelRenderer
import os

def main():
    print("[LOG] Початок роботи...")
    
    rows = DataLoader.get_clean_data(Config.EXCEL_FILE)
    if not rows: 
        print("[ERROR] Немає даних для обробки.")
        return

    output_dir = os.path.abspath(os.path.join(os.getcwd(), "..", "Ready_Labels"))
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)


    if len(rows) > 0 and ("ANC" in str(rows[0][0]) or "кількість" in str(rows[0][1])):
        print("[LOG] Знайдено заголовки, видаляємо перший рядок...")
        rows = rows[1:]

    rows_before = len(rows)
    capacity_table = DataLoader.get_capacity_table(Config.EXCEL_FILE)
    rows = DataLoader.split_rows_by_capacity(rows, capacity_table)
    if len(rows) != rows_before:
        print(f"[LOG] Розбито на пачки: було {rows_before} рядків замовлення -> "
              f"стало {len(rows)} етикеток.")

    timestamp = time.strftime("%Y%m%d_%H%M%S")
    output_filename = os.path.join(output_dir, f"Labels_{timestamp}.pdf")

    c = canvas.Canvas(output_filename, pagesize=A4)
    renderer = LabelRenderer(c)
    
    # Висота половини А4 (приблизно 148.5 мм)
    half_a4 = 297 * mm / 2
    
    # Крок циклу 2, бо на одному листку А4 - дві етикетки
    for i in range(0, len(rows), 2):
        # Елемент rows[i] малюємо ЗВЕРХУ (y = half_a4)
        renderer.draw_label(0, half_a4, rows[i])
        
        # Елемент rows[i+1] малюємо ЗНИЗУ (y = 0)
        if i + 1 < len(rows):
            renderer.draw_label(0, 0, rows[i+1])
        
        c.showPage()
    
    c.save()
    print(f"[OK] PDF готовий: {output_filename}")

if __name__ == "__main__":
    main()