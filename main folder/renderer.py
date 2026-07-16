import random
from datetime import datetime
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.barcode import code128
from reportlab.lib.units import mm
from config import Config
from data_loader import DataLoader
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
font_path = os.path.join(current_dir, "Royal_Arial.ttf")

try:
    pdfmetrics.registerFont(TTFont('Arial', font_path))
    FONT_NAME = "Arial"
    FONT_BOLD = "Arial" 
except Exception as e:
    FONT_NAME = "Helvetica"
    FONT_BOLD = "Helvetica-Bold"

class LabelRenderer:
    def __init__(self, canvas_obj):
        self.canvas = canvas_obj

    def _generate_serial(self):
        """Генерує випадкове 9-значне число"""
        return "".join([str(random.randint(0, 9)) for _ in range(9)])

    def draw_label(self, x, y, row_data):
        # Допоміжна функція, щоб уникнути помилок, якщо колонка порожня
        def get_val(idx):
            if idx < len(row_data):
                return DataLoader.format_to_str(row_data[idx])
            return ""

        # --- РОЗПОДІЛ ДАНИХ ---
        part_no = get_val(0)          # Колонка A (ANC) -> PART NO, спец. код запчастини
        qty = get_val(1)              # Колонка B -> QUANTITY, кількість в пачці
        # Колонка D (Сторінок) свідомо не використовується.
        # Виправляємо індекси для ваги:
        net_w = get_val(4)            # Колонка E (4) -> НЕТТО
        gross_w = get_val(5)          # Колонка F (5) -> ГРОС (Брутто)
        boxes = get_val(6)     # Колонка G (6) -> Бокскес (якщо пусто, ставимо 1)

        supp_part_no = ""  # Поле SUPPLIER'S PART NO наразі не заповнюється з таблиці
        advice_note = "" # Можна залишити порожнім або призначити іншу колонку

        # --- ДАТА ТА ІНШІ ДАНІ ---
        # Колонка C -> дата, до якої потрібно зробити поставку. Друкуємо її як є, з таблиці.
        current_date = DataLoader.format_date_to_str(get_val(2))
        serial_no = self._generate_serial()                # Рандомні 9 цифр

        # Малюємо рамку та сітку
        self.canvas.setLineWidth(1.5)
        self.canvas.rect(x + Config.MARGIN, y + Config.MARGIN, 200*mm, 138.5*mm)
        self._draw_grid(x, y)
        
        # Заповнюємо контент
        self._fill_content(
            x, y, 
            part_no,      # P
            qty,          # Q
            net_w,        # Net
            gross_w,      # Gross
            boxes,        # No of boxes
            advice_note,  # N
            supp_part_no, # SUPPLIER'S PART NO (тут буде дата з екселю)
            current_date, # Поле DATE (сьогодні)
            serial_no     # S
        )

    def _draw_grid(self, x, y):
        c = self.canvas
        c.setLineWidth(0.7)
        m = Config.MARGIN
        
        lines_y = [28, 45, 72, 101, 115, 127] 
        for ly in lines_y:
            if ly == 115:
                c.line(x + m + 100*mm, y + m + ly*mm, x + m + 200*mm, y + m + ly*mm)
            else:
                c.line(x + m, y + m + ly*mm, x + m + 200*mm, y + m + ly*mm)
        
        c.line(x + m + 100*mm, y + m + 58*mm, x + m + 200*mm, y + m + 58*mm)

        # Вертикальні лінії
        c.line(x + m + 100*mm, y + m + 138.5*mm, x + m + 100*mm, y + m + 127*mm)
        c.line(x + m + 100*mm, y + m + 127*mm, x + m + 100*mm, y + m + 115*mm)
        c.line(x + m + 100*mm, y + m + 115*mm, x + m + 100*mm, y + m + 101*mm)
        c.line(x + m + 135*mm, y + m + 115*mm, x + m + 135*mm, y + m + 101*mm)
        c.line(x + m + 168*mm, y + m + 115*mm, x + m + 168*mm, y + m + 101*mm)
        c.line(x + m + 100*mm, y + m + 72*mm, x + m + 100*mm, y + m + 0*mm)
        c.line(x + m + 135*mm, y + m + 45*mm, x + m + 135*mm, y + m + 28*mm)

    def _draw_wrapped_text(self, text, x, y, max_width, initial_size, font_type=FONT_BOLD, center=False):
        """Зменшує шрифт та малює текст (по лівому краю або по центру)"""
        c = self.canvas
        size = initial_size
        c.setFont(font_type, size)
        while c.stringWidth(text, font_type, size) > max_width and size > 6:
            size -= 1
            c.setFont(font_type, size)
        
        if center:
            c.drawCentredString(x, y, text)
        else:
            c.drawString(x, y, text)

    def _fill_content(self, x, y, part_no, qty, net_w, gross_w, boxes, advice, s_part, date, serial):
        c = self.canvas
        m = Config.MARGIN
        
        # Визначаємо центри колонок для зручності (відносно x + m)
        center_left = 50*mm   # Центр лівої половини (0-100мм)
        center_right = 150*mm # Центр правої половини (100-200мм)
        
        # Центри для вузьких колонок ваги (100-135, 135-168, 168-200)
        center_net = 117.5*mm
        center_gross = 151.5*mm
        center_boxes = 184*mm

        # 1. RECEIVER & DOCK
        c.setFont(FONT_NAME, 7)
        c.drawString(x + m + 1*mm, y + m + 135*mm, "RECEIVER:")
        self._draw_wrapped_text(Config.RECEIVER_NAME, x + m + center_left, y + m + 129*mm, 90*mm, 16, center=True)
        
        c.setFont(FONT_NAME, 7)
        c.drawString(x + m + 101*mm, y + m + 135*mm, "DOCK/GATE:")
        # Центруємо в межах 100-200мм
        text_w = c.stringWidth(Config.DOCK_GATE, FONT_NAME, 10)
        c.drawCentredString(x + m + center_right, y + m + 129*mm, Config.DOCK_GATE)

        # 2. ADVICE NOTE (N)
        c.setFont(FONT_NAME, 7)
        c.drawString(x + m + 1*mm, y + m + 123*mm, "ADVICE NOTE NO (N)")
        if advice: self._bc(f"N{advice}", x + m + 10*mm, y + m + 116*mm, 80*mm, 7*mm)
        
        # 3. SUPPLIER
        c.setFont(FONT_NAME, 7)
        c.drawString(x + m + 101*mm, y + m + 123*mm, "SUPPLIER'S NAME & ADDRESS")
        c.setFont(FONT_BOLD, 8)
        c.drawCentredString(x + m + center_right, y + m + 120*mm, Config.SUPPLIER_NAME)
        c.drawCentredString(x + m + center_right, y + m + 117*mm, Config.SUPPLIER_ADDRESS)

        # 4. WEIGHTS & BOXES (Вже були центровані, підправив координати)
        c.setFont(FONT_NAME, 6)
        c.drawString(x + m + 101*mm, y + m + 112*mm, "NET WEIGHT (KG)")
        c.drawString(x + m + 136*mm, y + m + 112*mm, "GROSS WEIGHT")
        c.drawString(x + m + 169*mm, y + m + 112*mm, "NO OF BOXES")
        c.setFont(FONT_BOLD, 10)
        c.drawCentredString(x + m + center_net, y + m + 105*mm, net_w)
        c.drawCentredString(x + m + center_gross, y + m + 105*mm, gross_w)
        c.drawCentredString(x + m + center_boxes, y + m + 105*mm, boxes)

        # 5. PART NO (P) - Головний номер по центру всієї етикетки
        c.setFont(FONT_NAME, 7)
        c.drawString(x + m + 1*mm, y + m + 98*mm, "PART NO (P)")
        # Використовуємо drawCentredString всередині draw_wrapped_text (див. нижче)
        self._draw_wrapped_text(part_no, x + m + 100*mm, y + m + 85*mm, 180*mm, 45, center=True)
        self._bc(f"P{part_no}", x + m + 10*mm, y + m + 73*mm, 180*mm, 10*mm)

        # 6. QUANTITY (Q)
        c.setFont(FONT_NAME, 7)
        c.drawString(x + m + 1*mm, y + m + 69*mm, "QUANTITY (Q)")
        c.setFont(FONT_BOLD, 40)
        c.drawCentredString(x + m + center_left, y + m + 56*mm, qty)
        self._bc(f"Q{qty}", x + m + 10*mm, y + m + 46*mm, 80*mm, 8*mm)

        # 7. DESCRIPTION & SUPPLIER PART
        c.setFont(FONT_NAME, 7)
        c.drawString(x + m + 101*mm, y + m + 69*mm, "DESCRIPTION")
        self._draw_wrapped_text(Config.DESCRIPTION, x + m + center_right, y + m + 62*mm, 90*mm, 12, center=True)
        
        c.setFont(FONT_NAME, 7)
        c.drawString(x + m + 101*mm, y + m + 55*mm, "SUPPLIER'S PART NO")
        c.setFont(FONT_BOLD, 14)
        c.drawCentredString(x + m + center_right, y + m + 48*mm, s_part)

        # 8. SUPPLIER CODE (V)
        c.setFont(FONT_NAME, 7)
        c.drawString(x + m + 1*mm, y + m + 42*mm, "SUPPLIER CODE (V)")
        c.setFont(FONT_BOLD, 12)
        c.drawCentredString(x + m + center_left, y + m + 39*mm, Config.SUPPLIER_CODE)
        self._bc(f"V{Config.SUPPLIER_CODE}", x + m + 10*mm, y + m + 29*mm, 100*mm, 9*mm)

        # 9. DATE & ENGINEERING
        c.setFont(FONT_NAME, 7)
        c.drawString(x + m + 101*mm, y + m + 42*mm, "DATE")
        c.setFont(FONT_BOLD, 12)
        c.drawCentredString(x + m + 117.5*mm, y + m + 36*mm, date) # Центр між 100 та 135
        
        c.setFont(FONT_NAME, 7)
        c.drawString(x + m + 136*mm, y + m + 42*mm, "ENGINEERING CHANGES")
        c.setFont(FONT_BOLD, 10)
        c.drawCentredString(x + m + 168*mm, y + m + 36*mm, Config.ENG_CHANGES)

        # 10. SERIAL (S)
        c.setFont(FONT_NAME, 7)
        c.drawString(x + m + 1*mm, y + m + 25*mm, "SERIAL NO (S)")
        c.setFont(FONT_BOLD, 12)
        c.drawCentredString(x + m + center_left, y + m + 20*mm, serial)
        self._bc(f"S{serial}", x + m + 10*mm, y + m + 2*mm, 80*mm, 14*mm)

        # 11. BATCH (M)
        c.setFont(FONT_NAME, 7)
        c.drawString(x + m + 101*mm, y + m + 25*mm, "BATCH NO (M)")
        c.setFont(FONT_BOLD, 10)
        c.drawCentredString(x + m + center_right, y + m + 20*mm, Config.BATCH_NO)
        self._bc(f"M{Config.BATCH_NO}", x + m + 110*mm, y + m + 2*mm, 80*mm, 14*mm)

    def _bc(self, val, x, y, max_width_mm, bh):
        if val:
            try:
                val_str = str(val)
                bc = code128.Code128(val_str, barHeight=bh, barWidth=0.1*mm, humanReadable=False)
                actual_width = bc.width
                target_width = max_width_mm * 0.95
                new_bw = (target_width / actual_width) * 0.1 * mm
                bc.barWidth = min(new_bw, 1.8)
                bc.drawOn(self.canvas, x, y)
            except Exception as e:
                print(f"Помилка штрих-коду: {e}")