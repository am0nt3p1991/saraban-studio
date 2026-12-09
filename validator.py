# validator.py
import docx
from docx.shared import Inches, Pt, Cm
from config import GLOBAL_CONFIG, DOC_RULES

class ThaiDocLinter:
    def __init__(self, file_path, doc_type="EXTERNAL"):
        """
        file_path: พาธไปยังไฟล์ .docx ที่ต้องการตรวจ
        doc_type: ประเภทหนังสือ เช่น 'EXTERNAL' (ภายนอก), 'INTERNAL_MEMO' (บันทึกข้อความ)
        """
        self.file_path = file_path
        self.doc_type = doc_type
        self.doc = docx.Document(file_path)
        self.errors = [] # เก็บรายการข้อผิดพลาดที่ตรวจเจอ
        self.rules = DOC_RULES.get(doc_type, DOC_RULES["EXTERNAL"])

    def check_font_and_size(self):
        """ตรวจประเภทฟอนต์และขนาดตัวอักษรของเนื้อหาปกติ"""
        print("🔍 กำลังตรวจสอบฟอนต์และขนาดตัวอักษร...")
        allowed_fonts = GLOBAL_CONFIG["TYPOGRAPHY"]["FONT_FAMILY"]
        default_size = GLOBAL_CONFIG["TYPOGRAPHY"]["SIZE_NORMAL"]

        for i, para in enumerate(self.doc.paragraphs):
            # ข้ามย่อหน้าว่าง
            if not para.text.strip():
                continue
                
            # ตรวจสอบตัวอักษรแต่ละช่วง (Run) ในย่อหน้า
            for run in para.runs:
                font_name = run.font.name
                font_size = run.font.size
                
                # ตรวจชื่อฟอนต์
                if font_name and font_name not in allowed_fonts:
                    self.errors.append(
                        f"⚠️ ย่อหน้า {i+1} [ข้อความ: '{para.text[:15]}...']: ใช้ฟอนต์ '{font_name}' (ระเบียบกำหนดให้ใช้ {allowed_fonts})"
                    )
                
                # ตรวจขนาดฟอนต์ปกติ (ยกเว้นหัวข้อเฉพาะในบันทึกข้อความ)
                if font_size and self.doc_type != "INTERNAL_MEMO":
                    size_pt = font_size.pt
                    if abs(size_pt - default_size) > 0.5: # ยอมให้ต่างกันได้ไม่เกิน 0.5 pt
                        self.errors.append(
                            f"⚠️ ย่อหน้า {i+1}: ขนาดฟอนต์ปกติคือ {size_pt} pt (ระเบียบกำหนดให้ใช้ {default_size} pt)"
                        )

    def check_indents_and_tabs(self):
        """ตรวจระยะร่นกั้นหน้า และระยะย่อหน้าทั่วไป"""
        print("🔍 กำลังตรวจสอบระยะกั้นหน้าและการย่อหน้า (Tab)...")
        target_indent_cm = self.rules["first_line_indent_cm"]
        tolerance = GLOBAL_CONFIG["TOLERANCE_CM"]

        for i, para in enumerate(self.doc.paragraphs):
            if not para.text.strip():
                continue
            
            # ตรวจสอบการย่อหน้าบรรทัดแรก (First Line Indent)
            # ตัวอย่าง: ตรวจสอบเฉพาะย่อหน้าที่มีเจตนาจะย่อหน้าเข้ามาระหว่าง 2.0 - 3.0 ซม. ว่าเป๊ะ 2.5 ซม. ไหม
            if para.paragraph_format.first_line_indent:
                indent_cm = para.paragraph_format.first_line_indent.cm
                
                # ถ้าอยู่ใกล้เคียง 2.5 ซม. แต่ไม่ตรงตามกฎเป๊ะๆ
                if 1.8 <= indent_cm <= 3.2:
                    if abs(indent_cm - target_indent_cm) > tolerance:
                        self.errors.append(
                            f"❌ ย่อหน้า {i+1} [ข้อความ: '{para.text[:15]}...']: ระยะย่อหน้าวัดได้ {indent_cm:.2f} ซม. (ระเบียบข้อ 11 กำหนดให้ห่าง 2.50 ซม.)"
                        )

    def run_all_checks(self):
        """รันตัวตรวจสอบทุกฟังก์ชัน"""
        self.errors = []
        self.check_font_and_size()
        self.check_indents_and_tabs()
        
        print("\n================ ผลการตรวจสอบ ================")
        if not self.errors:
            print("✅ ยอดเยี่ยม! ไม่พบข้อผิดพลาดตามระเบียบงานสารบรรณในระดับพื้นฐาน")
        else:
            print(f"พบข้อผิดพลาดทั้งหมด {len(self.errors)} จุดดังนี้:")
            for err in self.errors:
                print(err)
        print("==============================================")

# ลองสั่งรันตรวจสอบเบื้องต้น
if __name__ == "__main__":
    # ใส่ชื่อไฟล์เอกสารจริงของคุณเพื่อทดลองรันตรวจจับได้เลยครับ
    # linter = ThaiDocLinter("sample_doc.docx", doc_type="EXTERNAL")
    # linter.run_all_checks()
    print("โค้ด Validator พร้อมทำงานแล้วครับ! กรุณานำไฟล์ .docx จริงมาวางและเปิดใช้งานโค้ดเพื่อรันตรวจจับ")
