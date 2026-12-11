"""Generate a realistic sample 2nd textbook DOCX in source_documents/sample_construction_law/ to prove Universal Multi-Textbook scalability without core code changes."""
from __future__ import annotations

from pathlib import Path
from docx import Document

ROOT_DIR = Path(__file__).resolve().parents[1]


def create_sample_law_book() -> Path:
    out_dir = ROOT_DIR / "source_documents" / "sample_construction_law"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "huong-dan-an-toan-phap-luat-thi-cong-C1.docx"

    doc = Document()
    doc.add_heading("Chương 1. Quy định chung về An toàn và Pháp luật Thi công Xây dựng", level=1)
    doc.add_paragraph(
        "Giáo trình mẫu dùng cho kiểm thử khả năng mở rộng đa ngành của nền tảng TLU SmartBook Studio "
        "(Nhóm Pháp luật & Quản lý dự án xây dựng)."
    )

    doc.add_heading("1.1. Phạm vi áp dụng và trách nhiệm nhà thầu", level=2)
    doc.add_paragraph(
        "Theo Luật Xây dựng và các quy chuẩn kỹ thuật quốc gia về an toàn trong thi công xây dựng công trình, "
        "nhà thầu thi công phải lập biện pháp bảo đảm an toàn cho người lao động, thiết bị thi công và công trình lân cận "
        "trước khi triển khai đào hố móng sâu, ép cọc hoặc khoan phụt."
    )

    doc.add_heading("1.2. Quản lý hồ sơ nhật ký thi công và nghiệm thu chuyển bước", level=2)
    doc.add_paragraph(
        "Mọi công đoạn khuất lấp như nghiệm thu hố khoan, lồng cốt thép, chiều sâu cừ chắn đất và kết quả quan trắc biến dạng "
        "phải được ghi nhận vào nhật ký thi công có chữ ký của tư vấn giám sát."
    )

    doc.add_heading("Câu hỏi ôn tập Chương 1", level=2)
    doc.add_paragraph("1. Trình bày các nội dung bắt buộc trong hồ sơ biện pháp bảo đảm an toàn trước khi đào hố móng sâu.")
    doc.add_paragraph("2. Phân biệt trách nhiệm nghiệm thu chuyển bước giữa nhà thầu thi công và tư vấn giám sát.")

    doc.save(str(out_path))
    return out_path


if __name__ == "__main__":
    p = create_sample_law_book()
    print(f"Created sample 2nd textbook DOCX: {p}")
