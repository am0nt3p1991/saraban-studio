# checker.py
import docx
import fitz  # PyMuPDF
from config import GLOBAL_CONFIG, DOC_RULES

class DocxChecker:
    def __init__(self, file_path, doc_type="EXTERNAL"):
        self.file_path = file_path
        self.doc_type = doc_type
        self.doc = docx.Document(file_path)
        self.rules = DOC_RULES.get(doc_type, {})
        self.errors = []

    def check_margins(self):
        """ตรวจขอบกระดาษ Margin ซ้าย 3.0 ซม. และ ขวา 2.0 ซม."""
        tolerance = GLOBAL_CONFIG["TOLERANCE_CM"]
        for i, section in enumerate(self.doc.sections):
            left_cm = section.left_margin.cm
            right_cm = section.right_margin.cm
            
            if abs(left_cm - GLOBAL_CONFIG["MARGINS"]["LEFT_CM"]) > tolerance:
                self.errors.append(f"❌ ส่วนที่ {i+1}: กั้นหน้าซ้ายวัดได้ {left_cm:.2f} ซม. (มาตรฐานคือ 3.00 ซม.)")
            if abs(right_cm - GLOBAL_CONFIG["MARGINS"]["RIGHT_CM"]) > tolerance:
                self.errors.append(f"❌ ส่วนที่ {i+1}: กั้นหลังขวาวัดได้ {right_cm:.2f} ซม. (มาตรฐานคือ 2.00 ซม.)")

    def check_paragraphs(self):
        """ตรวจย่อหน้า (Indent), ระยะห่าง Before, และคำต้องห้าม"""
        tolerance = GLOBAL_CONFIG["TOLERANCE_CM"]
        forbidden = self.rules.get("forbidden_phrases", [])
        
        for i, p in enumerate(self.doc.paragraphs):
            text = p.text.strip()
            if not text:
                continue

            # 1. ตรวจคำต้องห้ามตามชนิดเอกสาร
            for fb in forbidden:
                if fb in text:
                    self.errors.append(f"❌ ย่อหน้า {i+1}: พบข้อความต้องห้าม '{fb}' สำหรับหนังสือประเภท {self.doc_type}")

            # 2. ตรวจระยะย่อหน้าบรรทัดแรก (First Line Indent)
            if p.paragraph_format.first_line_indent:
                indent_cm = p.paragraph_format.first_line_indent.cm
                # ตรวจจับย่อหน้าเนื้อหาทั่วไป (2 Tab = 2.5 ซม.)
                if 1.8 <= indent_cm <= 3.2:
                    if abs(indent_cm - self.rules.get("first_line_indent_cm", 2.5)) > tolerance:
                        self.errors.append(f"⚠️ ย่อหน้า {i+1} ('{text[:20]}...'): ย่อหน้าวัดได้ {indent_cm:.2f} ซม. (ต้องเป็น 2.50 ซม.)")
                
                # ตรวจจับย่อหน้าวันสั่งการ/ประกาศ (5.0 ซม.)
                elif 4.2 <= indent_cm <= 5.8:
                    expected_date_indent = self.rules.get("date_indent_cm", 5.0)
                    if abs(indent_cm - expected_date_indent) > tolerance:
                        self.errors.append(f"⚠️ ย่อหน้า {i+1} ('{text[:20]}...'): ย่อหน้าวันประกาศวัดได้ {indent_cm:.2f} ซม. (ต้องเป็น 5.00 ซม.)")

    def run(self):
        self.errors.clear()
        self.check_margins()
        self.check_paragraphs()
        return self.errors


class PdfChecker:
    def __init__(self, file_path, doc_type="EXTERNAL"):
        self.file_path = file_path
        self.doc_type = doc_type
        self.doc = fitz.open(file_path)
        self.rules = DOC_RULES.get(doc_type, {})
        self.errors = []

    def pt_to_cm(self, pt):
        return (pt * 2.54) / 72.0

    def check_garuda_and_layout(self):
        """ตรวจตำแหน่งและขนาดรูปภาพตราครุฑในหน้าแรก"""
        if len(self.doc) == 0:
            return
        
        page = self.doc[0]
        images = page.get_images(full=True)
        tolerance = GLOBAL_CONFIG["TOLERANCE_CM"]

        # กรณีเอกสารห้ามมีครุฑ (เช่น ข่าว หรือ รายงานการประชุม)
        if not self.rules.get("has_garuda", True):
            if len(images) > 0:
                self.errors.append(f"❌ หนังสือประเภท {self.doc_type} ต้องไม่มีตราครุฑ แต่พบรูปภาพในหน้าเอกสาร")
            return

        # ตรวจกรณีต้องมีครุฑ
        if len(images) == 0:
            self.errors.append(f"❌ ไม่พบรูปภาพตราครุฑในหน้าแรกของหนังสือ {self.doc_type}")
            return

        # ตรวจสอบพิกัดของรูปภาพแรกที่อยู่ด้านบนสุด
        img_rects = []
        for img in images:
            xref = img[0]
            rects = page.get_image_rects(xref)
            img_rects.extend(rects)

        if img_rects:
            top_img = sorted(img_rects, key=lambda r: r.y0)[0]
            height_cm = self.pt_to_cm(top_img.height)
            top_gap_cm = self.pt_to_cm(top_img.y0)
            
            target_height = self.rules.get("garuda_height_cm", 3.0)
            if abs(height_cm - target_height) > tolerance:
                self.errors.append(f"⚠️ ความสูงตราครุฑวัดได้ {height_cm:.2f} ซม. (มาตรฐานคือ {target_height:.2f} ซม.)")
            
            if abs(top_gap_cm - GLOBAL_CONFIG["MARGINS"]["TOP_TO_GARUDA_CM"]) > tolerance:
                self.errors.append(f"⚠️ ครุฑห่างจากขอบบน {top_gap_cm:.2f} ซม. (มาตรฐานคือ 1.50 ซม.)")

    def run(self):
        self.errors.clear()
        self.check_garuda_and_layout()
        return self.errors
