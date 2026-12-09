# config.py

# 1. ค่าคอนฟิกส่วนกลาง (Global Settings)
GLOBAL_CONFIG = {
    "PAGE_SIZE": "A4",
    "WIDTH_CM": 21.0,
    "HEIGHT_CM": 29.7,
    "MARGINS": {
        "LEFT_CM": 3.0,     # กั้นหน้า 3 ซม.
        "RIGHT_CM": 2.0,    # กั้นหลัง 2 ซม.
        "TOP_TO_GARUDA_CM": 1.5, # ระยะห่างจากขอบบนถึงตราครุฑ 1.5 ซม.
    },
    "TYPOGRAPHY": {
        "FONT_FAMILY": ["TH Sarabun PSK", "TH Sarabun New", "TH SarabunIT๙"], # ฟอนต์มาตรฐาน
        "SIZE_NORMAL": 16.0, # ขนาดฟอนต์เนื้อหาปกติ 16 pt
    },
    "TOLERANCE_CM": 0.15 # ค่าความคลาดเคลื่อนที่ยอมรับได้ ± 1.5 มม. (สแกนเอกสารจริงอาจไม่เป๊ะ 100%)
}

# 2. กฎการตรวจจับระยะและการย่อหน้าเฉพาะของหนังสือแต่ละประเภท (Document Type Rules)
DOC_RULES = {
    # 2.1 หนังสือภายนอก (แบบที่ 1)
    "EXTERNAL": {
        "has_garuda": True,
        "garuda_height_cm": 3.0,
        "garuda_align": "center",
        "first_line_indent_cm": 2.5,  # ย่อหน้าแรก 2 Tab (2.5 ซม.)
        "date_indent_cm": 0.0,        # วัน เดือน ปี อยู่กึ่งกลางกระดาษพอดี
        "closing_indent_cm": 5.0,     # คำลงท้าย "ขอแสดงความนับถือ" เยื้องขวา เริ่มที่ประมาณ 5 ซม. ขึ้นไป
        "required_metadata": ["ที่", "ส่วนราชการ", "เรื่อง", "เรียน", "ขอแสดงความนับถือ"],
    },
    
    # 2.2 หนังสือภายใน / บันทึกข้อความ (แบบที่ 2)
    "INTERNAL_MEMO": {
        "has_garuda": True,
        "garuda_height_cm": 1.5,
        "garuda_align": "left",
        "first_line_indent_cm": 2.5,
        "header_title_text": "บันทึกข้อความ",
        "header_title_size": 29.0,     # ขนาด 29 pt ตัวหนา
        "metadata_labels_size": 20.0,  # "ส่วนราชการ", "ที่", "วันที่", "เรื่อง" ขนาด 20 pt ตัวหนา
        "to_label_size": 16.0,         # "เรียน" ขนาด 16 pt ตัวหนา
        "forbidden_phrases": ["ขอแสดงความนับถือ"], # บันทึกข้อความต้องไม่มีคำลงท้าย
    },
    
    # 2.3 หนังสือประทับตรา (แบบที่ 3)
    "STAMPED": {
        "has_garuda": True,
        "garuda_height_cm": 3.0,
        "garuda_align": "center",
        "first_line_indent_cm": 2.5,
        "required_metadata": ["ที่", "ถึง"],
        "forbidden_phrases": ["เรียน", "เรื่อง"], # หนังสือประทับตราใช้ "ถึง" และไม่มีบรรทัด "เรื่อง"
        "stamp_outer_diameter_cm": 4.5,
        "stamp_inner_diameter_cm": 3.5,
    }
}
