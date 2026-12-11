"""Part 2 Extended Simulations (+14 -> 45 total) & Enriched 3D Equipment Library Metadata (35 items).

Grounded strictly in 'Giáo trình Công nghệ xử lý nền móng' (TLU) Chapters 1-6.
Covers missing sub-techniques, construction variants, field QC/testing protocols,
and textbook construction incidents/defects with sequential step-by-step workflows.
"""
from __future__ import annotations

PART2_SIMULATIONS_CATALOG = [
    # =========================================================================
    # CHAPTER 1 (+2 -> 3 total in Ch.1)
    # =========================================================================
    {
        "slug": "ch1-shallow-foundations-stress",
        "title": "Chương 1 (1.3.2–1.3.3): Các loại Móng nông (Đơn, Băng, Bè, Bè có sườn) & Phân bố Ứng suất",
        "chapter_number": 1,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Cấu tạo Móng nông & Bầu ứng suất dưới đáy móng",
        "description": "So sánh cấu tạo hình học và cơ chế truyền tải trọng công trình xuống nền đất của Móng đơn dưới cột, Móng băng giao thoa, Móng bè bản phẳng và Móng bè có gân/sườn chịu tải lớn.",
        "simplification_note": "Các bóng đẳng ứng suất (Boussinesq) là minh họa định tính phạm vi chiều sâu chịu ảnh hưởng z ≈ (1,5–2)B theo bề rộng móng B.",
        "source_ref": "Chương 1, Mục 1.3.2 – 1.3.3 (PDF tr. 25–30)",
        "steps": [
            {"step_index": 1, "title": "Bước 1: Chuẩn bị hố đào nông & lớp bê tông lót đáy", "purpose": "Tạo mặt phẳng sạch, giữ không mất nước xi măng khi đổ bê tông móng", "tasks": ["Đào đất tới cao trình đáy móng Hm", "Đổ lớp bê tông lót M100 dày 100 mm"], "equipment_used": ["Máy đào, đầm cóc, máy thủy bình"], "qc_checks": ["Cao độ đáy hố đào ±20 mm", "Đất đáy nguyên thổ không xáo động"], "technical_notes": "Chiều sâu chôn móng tối thiểu phụ thuộc điều kiện xói lở và ổn định.", "source_ref": "Mục 1.3.2.1"},
            {"step_index": 2, "title": "Bước 2: So sánh Móng đơn & Móng băng dưới tường / hàng cột", "purpose": "Hiểu phạm vi dùng khi diện tích đáy móng riêng lẻ < 50% diện tích nhà", "tasks": ["Bố trí móng đơn giật cấp tại chân cột tải nhỏ/nền tốt", "Liên kết dầm móng băng khi tải tăng hoặc nền không đồng đều"], "equipment_used": ["Cốt thép dầm/bản móng, cốp pha"], "qc_checks": ["Lớp bê tông bảo vệ cốt thép đáy móng ≥ 50–70 mm"], "technical_notes": "Móng băng giao thoa giúp giảm độ lún lệch giữa các trục cột.", "source_ref": "Mục 1.3.3.1"},
            {"step_index": 3, "title": "Bước 3: Móng bè bản phẳng & Móng bè có sườn tăng cứng", "purpose": "Phân bố tải trọng trên toàn diện tích đáy công trình giảm áp lực p xuống nền yếu", "tasks": ["Đổ bản móng bè dày toàn khối", "Bố trí sườn/dầm tăng cứng dưới các hàng cột chịu lực lớn"], "equipment_used": ["Xe bơm bê tông, đầm dùi"], "qc_checks": ["Kiểm tra chọc thủng cột & độ cứng bản bè"], "technical_notes": "Hình 1.7: Sườn giúp tăng mạnh độ cứng chống lún lệch cho nhà nhiều tầng.", "source_ref": "Mục 1.3.3.2"},
            {"step_index": 4, "title": "Bước 4: Quan sát vùng ảnh hưởng ứng suất truyền sâu xuống nền", "purpose": "Hiểu nguyên tắc bề rộng móng B lớn làm bầu ứng suất ăn sâu vào tầng đất yếu dưới sâu", "tasks": ["So sánh chiều sâu truyền ứng suất 1,5B–2B giữa móng đơn và móng bè rộng"], "equipment_used": ["Mô hình đối chiếu ứng suất"], "qc_checks": ["Đảm bảo p_tb ≤ R (cường độ tính toán của nền đất)"], "technical_notes": "Nếu tầng đất yếu nằm nông dưới bản bè vẫn vượt quá p cho phép phải chuyển sang xử lý nền hoặc móng sâu.", "source_ref": "Mục 1.3.4"},
        ],
        "parameters": [
            {"name": "foundation_focus", "label": "Loại nhấn mạnh (1:Đơn, 2:Băng, 3:Bè có sườn, 4:Tất cả)", "unit": "-", "min": 1, "max": 4, "default": 4},
        ],
    },
    {
        "slug": "ch1-weak-vs-permeable-soil",
        "title": "Chương 1 (1.2.2): Phân biệt Nền đất yếu (Lún/Trượt) và Nền thấm (Xói ngầm/Đẩy ngược)",
        "chapter_number": 1,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Cơ chế mất ổn định Nền yếu vs Nền thấm",
        "description": "Mô hình song song hai loại nền cần xử lý trọng tâm trong giáo trình: (Trái) Nền bùn sét yếu bão hòa độ rỗng cao dễ lún lớn & trồi trượt khi gia tải; (Phải) Nền cát sỏi/đá nứt nẻ chịu dòng thấm chênh cột nước gây xói ngầm và đẩy nổi.",
        "simplification_note": "So sánh định tính vector dòng thấm & mặt trượt cung tròn để sinh viên chọn đúng nhóm công nghệ Chương 2 (xử lý nền yếu) hay Chương 3 (xử lý nền thấm).",
        "source_ref": "Chương 1, Mục 1.2.2.1 – 1.2.2.2 (PDF tr. 19–24)",
        "steps": [
            {"step_index": 1, "title": "Nhận diện Nền đất yếu (Mục 1.2.2.1)", "purpose": "Xác định các chỉ tiêu đặc trưng: e > 1,0, độ ẩm gần giới hạn chảy, cu < 25 kPa", "tasks": ["Quan sát lớp bùn sét nhão mực nước ngầm cao", "Đánh giá hệ số thấm nhỏ (k = 10⁻⁷–10⁻⁹ cm/s) thoát nước chậm"], "equipment_used": ["Ống mẫu đất nguyên dạng, cắt cánh"], "qc_checks": ["Hệ số rỗng e, độ sệt B, lực dính cu"], "technical_notes": "Đặc trưng: sức chịu tải thấp, biến dạng lớn, cố kết kéo dài nhiều năm.", "source_ref": "Mục 1.2.2.1"},
            {"step_index": 2, "title": "Hiện tượng lún lớn & trượt trồi ở Nền đất yếu khi chất tải", "purpose": "Hiểu cơ chế áp lực nước lỗ rỗng tăng cao làm mất sức chống cắt", "tasks": ["Mô phỏng đắp tải nặng trực tiếp không gia cố dẫn tới cung trượt bên"], "equipment_used": ["Mốc quan trắc lún & ống đo nghiêng"], "qc_checks": ["Tốc độ lún & chuyển vị trồi hai bên chân khối đắp"], "technical_notes": "Định hướng xử lý Chương 2: bấc thấm, đầm nén, cọc cát, cọc xi măng đất.", "source_ref": "Mục 1.2.2.1"},
            {"step_index": 3, "title": "Nhận diện Nền thấm & dòng chảy dưới công trình thủy lợi (Mục 1.2.2.2)", "purpose": "Phân biệt đá nứt nẻ & tầng cuội sỏi cát có hệ số thấm k lớn", "tasks": ["Quan sát chênh lệch cột nước thượng – hạ lưu H tạo gradien thủy lực i"], "equipment_used": ["Thí nghiệm ép nước Lugeon (đá) / đổ nước (cát sỏi)"], "qc_checks": ["Lưu lượng thấm q (Lugeon) và gradien i"], "technical_notes": "Gây thất thoát nước hồ chứa và tạo áp lực đẩy ngược dưới đáy đập.", "source_ref": "Mục 1.2.2.2"},
            {"step_index": 4, "title": "Nguy cơ Xói ngầm (Piping) & Đẩy ngược (Uplift) cần chống thấm", "purpose": "Hiểu lý do phải cắt dòng thấm hoặc kéo dài đường thấm sang Chương 3", "tasks": ["Theo dõi gradien ra i_ra vượt giới hạn cuốn trôi hạt mịn hạ lưu (sủi mạch)"], "equipment_used": ["Ống đo áp lực thấm Piezometer"], "qc_checks": ["Kiểm tra i_ra < [i_cp] theo công thức chống xói"], "technical_notes": "Định hướng xử lý Chương 3: màn khoan phụt xi măng/sét, tường hào bentonite.", "source_ref": "Mục 1.2.2.2"},
        ],
        "parameters": [
            {"name": "hydraulic_head_m", "label": "Chênh cột nước thấm ΔH", "unit": "m", "min": 2, "max": 20, "default": 10},
        ],
    },

    # =========================================================================
    # CHAPTER 2 (+3 -> 15 total in Ch.2)
    # =========================================================================
    {
        "slug": "ch2-pvd-sand-drainage",
        "title": "Chương 2 (2.3.1): Thi công Bấc thấm đơn thuần (PVD) & Đệm cát thoát nước ngang",
        "chapter_number": 2,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Đúng 5 bước Mục 2.3.1.5 Giáo trình",
        "description": "Mô phỏng đúng trình tự Mục 2.3.1.5 thi công bấc thấm đứng thoát nước (không kéo màng chân không): dọn mặt bằng & đắp đệm cát hạt trung-thô -> cắm mốc lưới -> máy trục tâm chữ nhật 60×120 mm có quả dọi & vạch cm cắm bấc kèm bản neo thép -> rút trục để bấc nhô ≥ 20 cm -> phủ lớp đệm cát trên.",
        "simplification_note": "Tách riêng phần thi công bấc thấm (Mục 2.3.1) khỏi công nghệ hút chân không (Mục 2.3.2) để sinh viên nắm chắc chi tiết trục tâm 60×120 mm, quả dọi và neo đầu bấc.",
        "source_ref": "Chương 2, Mục 2.3.1.4 – 2.3.1.6 (PDF tr. 50–56)",
        "steps": [
            {"step_index": 1, "title": "B1: Dọn mặt bằng, đắp lớp đệm cát thoát nước dưới (0,5 m)", "purpose": "Tạo tầng làm việc cho xe cắm bấc và dẫn nước thoát ngang sau khi cắm", "tasks": ["Phát quang bóc hữu cơ", "Rải vải địa kỹ thuật & đắp lớp cát hạt trung đến thô hàm lượng bùn sét < 5%"], "equipment_used": ["Máy ủi, lu nhẹ"], "qc_checks": ["Hệ số thấm lớp đệm cát k ≥ 10⁻³ cm/s"], "technical_notes": "Khi khu vực rộng nước không tự thoát phải đào rãnh đá + giếng bơm.", "source_ref": "Mục 2.3.1.5a"},
            {"step_index": 2, "title": "B2: Định vị lưới cọc mốc (Ô vuông / Tam giác) & Lắp cuộn bấc thấm", "purpose": "Đảm bảo cự ly bấc đều đúng lưới tính toán (0,8–2,0 m)", "tasks": ["Cắm cọc tiêu vị trí bấc", "Luồn dải bấc 100×4 mm qua trục tâm 60×120 mm, gài bản neo thép gập đầu bấc"], "equipment_used": ["Thước thép, cuộn bấc PVD, bản neo tôn/thép"], "qc_checks": ["Sai số vị trí tim bấc ≤ ±15 cm"], "technical_notes": "Bản neo ngăn bấc bị rút ngược theo trục khi nhấc cần.", "source_ref": "Mục 2.3.1.5b"},
            {"step_index": 3, "title": "B3: Ép trục tâm xuống hết chiều sâu thiết kế (kiểm tra quả dọi & vạch cm)", "purpose": "Đưa dải thoát nước xuyên qua toàn bộ tầng bùn yếu tới lớp cát chịu nước", "tasks": ["Hạ trục cắm có quả dọi kiểm tra thẳng đứng", "Theo dõi vạch chia cm trên cần đạt đúng cao trình đáy thiết kế"], "equipment_used": ["Máy cắm bấc trục tâm 60×120 mm"], "qc_checks": ["Độ thẳng đứng ≤ 1,5%", "Không bị xoắn gãy vỏ lọc"], "technical_notes": "Nếu gặp lớp kẹp cứng phải khoan dẫn tránh uốn cong trục cắm.", "source_ref": "Mục 2.3.1.5c"},
            {"step_index": 4, "title": "B4: Rút trục cắm lên & cắt đầu bấc nhô cao ≥ 20 cm", "purpose": "Giữ đầu bấc liên thông vào lớp cát đệm ngang bên trên", "tasks": ["Kéo nhẹ trục tâm thẳng đứng (bản neo giữ chân bấc dưới đáy)", "Cắt bấc thừa nhô trên mặt lớp cát ≥ 20–30 cm"], "equipment_used": ["Kéo cắt chuyên dụng"], "qc_checks": ["Độ tuột bấc lên cùng trục ≤ 50 cm (nếu quá phải cắm bù)"], "technical_notes": "Đo chiều dài bấc tiêu thụ mỗi tim để nghiệm thu.", "source_ref": "Mục 2.3.1.5d"},
            {"step_index": 5, "title": "B5: Rải bổ sung cát đệm bảo vệ đầu bấc & nghiệm thu", "purpose": "Chôn kín đầu bấc vào tầng thoát nước ngang chống tắc bùn", "tasks": ["Đắp vùi đầu bấc vào lớp đệm cát thoát nước, kiểm tra thông thủy rãnh biên"], "equipment_used": ["Máy san, đầm nhẹ"], "qc_checks": ["Biên bản chiều sâu cắm & sơ đồ hoàn công lưới PVD"], "technical_notes": "Chuẩn bị sẵn sàng cho giai đoạn đắp gia tải hoặc hút chân không.", "source_ref": "Mục 2.3.1.6"},
        ],
        "parameters": [
            {"name": "pvd_spacing_m", "label": "Khoảng cách bấc thấm a", "unit": "m", "min": 0.9, "max": 2.0, "default": 1.2},
        ],
    },
    {
        "slug": "ch2-pvd-surcharge-embankment",
        "title": "Chương 2 (2.3.2): Bấc thấm kết hợp Gia tải trước bằng Đất đắp từng đợt & Quan trắc cố kết",
        "chapter_number": 2,
        "simulation_level": 2,
        "level_badge": "Cấp 2 – Đắp gia tải phân cấp & Quan trắc Bàn lún / Inclinometer",
        "description": "Mô phỏng quy trình gia tải truyền thống kết hợp PVD: lắp hệ thống quan trắc (bàn đo lún, ống nghiêng Inclinometer, đầu đo áp lực nước lỗ rỗng) -> đắp đất gia tải từng cấp chờ tiêu tán áp lực (tránh phá hoại trượt ngang) -> đạt độ cố kết U ≥ 85–90% -> dỡ tải thừa.",
        "simplification_note": "Thể hiện trực quan biến dạng lún theo 3 cấp đắp đất gia tải, dòng nước thoát lên qua đệm cát và bộ quan trắc cố kết hiện trường.",
        "source_ref": "Chương 2, Mục 2.3.2.5 – 2.3.2.6 (PDF tr. 57–67)",
        "steps": [
            {"step_index": 1, "title": "Lắp đặt thiết bị quan trắc cố kết tại mặt bằng đã cắm PVD", "purpose": "Kiểm soát độ lún, chuyển vị ngang biên & áp lực nước lỗ rỗng suốt thời gian đắp", "tasks": ["Đặt bàn đo lún gắn thanh dẫn thép nâng theo chiều cao đắp", "Khoan hạ ống dẫn hướng Inclinometer chân ta-luy & đầu đo áp lực lỗ rỗng điện"], "equipment_used": ["Bàn đo lún, Inclinometer, Piezometer"], "qc_checks": ["Kiểm tra kín mối nối ống nghiêng, đọc trị số 0 ban đầu"], "technical_notes": "Dây tín hiệu piezometer phải liền không nối trong khối đất.", "source_ref": "Mục 2.3.2.5"},
            {"step_index": 2, "title": "Đắp gia tải Đợt 1 (bằng đất đắp, tốc độ ≤ 10–15 cm/ngày)", "purpose": "Tăng ứng suất hữu hiệu dần để nền bùn kịp cố kết gia tăng cu", "tasks": ["Đắp lớp đất gia tải đợt 1 độ dày khống chế", "Đo lún và chuyển vị ngang hàng ngày; nước lỗ rỗng thoát lên đệm cát"], "equipment_used": ["Xe ben, máy ủi, máy lu rung nhẹ"], "qc_checks": ["Tốc độ lún < 10–15 mm/ngày", "Chuyển vị ngang chân ta-luy < 5 mm/ngày"], "technical_notes": "Nếu chuyển vị ngang tăng vọt báo hiệu nguy cơ mất ổn định trượt, phải ngừng đắp.", "source_ref": "Mục 2.3.2.6"},
            {"step_index": 3, "title": "Đắp gia tải Đợt 2 & Chờ cố kết dưới tải trọng thiết kế + bù", "purpose": "Đạt trước độ lún cố kết lớn để sau khi xây dựng công trình lún dư nằm trong giới hạn", "tasks": ["Tiếp tục đắp đợt 2–3 sau khi áp lực nước lỗ rỗng tiêu tán", "Duy trì chờ lún 3–6 tháng, nối dài cọc bàn đo lún theo từng lớp đất"], "equipment_used": ["Máy toàn đạc đo thủy chuẩn chính xác"], "qc_checks": ["Độ cố kết U(t) theo Asaoka đạt ≥ 85–90%"], "technical_notes": "Gắn bảo vệ thanh đo lún tránh xe máy va gãy.", "source_ref": "Mục 2.3.2.6"},
            {"step_index": 4, "title": "Dỡ bỏ phần đất gia tải phụ & Bàn giao nền sau cố kết", "purpose": "Chuyển nền sang trạng thái quá cố kết nhẹ, giảm lún thứ cấp dài hạn", "tasks": ["Xúc bỏ phần đất gia tải dư trên cao trình thiết kế", "Kiểm tra lại độ chặt, sức chịu tải nền đã cải tạo"], "equipment_used": ["Máy đào, xe vận chuyển"], "qc_checks": ["Độ lún dư còn lại đạt tiêu chuẩn công trình"], "technical_notes": "Có thể tận dụng đất gia tải dỡ bỏ cho hạng mục đắp kế tiếp.", "source_ref": "Mục 2.3.2.6"},
        ],
        "parameters": [
            {"name": "surcharge_stages", "label": "Số đợt đắp gia tải (1..3)", "unit": "đợt", "min": 1, "max": 3, "default": 3},
        ],
    },
    {
        "slug": "ch2-soil-cement-qc",
        "title": "Chương 2 (2.6.4): Kiểm tra Chất lượng Cọc xi măng đất (Khoan lấy lõi, SPT/CPT & Nén tĩnh)",
        "chapter_number": 2,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Đánh giá đồng nhất lõi & Sức chịu tải sau 28 ngày",
        "description": "Mô phỏng bộ công tác nghiệm thu cọc xi măng đất CDM/Jet Grouting theo Mục 2.6.4: kiểm tra vật liệu xi măng trước thi công -> theo dõi lưu lượng/vòng quay trong khi thi công -> sau 28 ngày khoan lấy lõi dọc thân cọc kiểm tra RQD/qu, xuyên CPT/SPT và thử nén tĩnh cọc đơn.",
        "simplification_note": "Minh họa vị trí hố khoan lấy mẫu lõi xiên/dọc thân cọc, mẫu thí nghiệm nén nở hông tự do (UCS) và giàn chất tải nén tĩnh kiểm tra lún.",
        "source_ref": "Chương 2, Mục 2.6.4 (PDF tr. 97–99)",
        "steps": [
            {"step_index": 1, "title": "Kiểm tra nhật ký tự động & mẫu vữa xi măng trong khi thi công", "purpose": "Khống chế tỷ lệ Nước/Xi măng, lưu lượng bơm và tốc độ kéo cần đúng thiết kế", "tasks": ["Đọc biểu đồ ghi tự động áp lực, lưu lượng, tốc độ xoay/kéo theo từng mét sâu"], "equipment_used": ["Cảm biến lưu lượng, máy đo tỷ trọng bùn vữa"], "qc_checks": ["Hàm lượng xi măng ≥ 150–250 kg/m³", "Kiểm tra đường kính mở rộng đầu cọc"], "technical_notes": "Đào lộ đầu cọc cao độ 0,5–1,0 m kiểm tra hình dạng thực tế và trùng khớp các cọc.", "source_ref": "Mục 2.6.4"},
            {"step_index": 2, "title": "Khoan lấy lõi liên tục dọc suốt chiều dài cọc sau ≥ 28 ngày", "purpose": "Đánh giá tỷ lệ thu hồi lõi (RQD ≥ 80–90%), độ đồng đều trộn vữa & lấy mẫu nén qu", "tasks": ["Đặt máy khoan lõi nòng đôi Ø75–100 mm chính tâm/lệch 1/4 D", "Đưa mẫu lõi về phòng thí nghiệm nén nở hông (qu / UCS)"], "equipment_used": ["Máy khoan lấy lõi địa chất nòng đôi, máy nén UCS"], "qc_checks": ["Không xuất hiện đoạn đất nguyên chưa trộn lẫn vữa", "Cường độ qu ≥ R thiết kế"], "technical_notes": "Nếu phát hiện đoạn lõi vụn phải khoan kiểm tra bổ sung lân cận.", "source_ref": "Mục 2.6.4"},
            {"step_index": 3, "title": "Thử xuyên SPT/CPT hoặc Thí nghiệm nén tĩnh cọc xi măng đất đơn/nhóm", "purpose": "Xác định trực tiếp đường cong tải trọng – độ lún và sức chịu tải thực tế của cọc", "tasks": ["Lắp dầm phản lực & kích thủy lực hoặc đối trọng chất tải từng cấp lên đầu cọc", "Đo chuyển vị đầu cọc bằng đồng hồ so 0,01 mm"], "equipment_used": ["Giàn nén tĩnh, kích thủy lực, đồng hồ chuyển vị"], "qc_checks": ["Độ lún ở cấp tải thiết kế trong giới hạn cho phép"], "technical_notes": "Tải trọng thử thường đạt 1,5–2 lần sức chịu tải thiết kế cọc xi măng đất.", "source_ref": "Mục 2.6.4"},
        ],
        "parameters": [
            {"name": "qc_method", "label": "Phương pháp (1:Lộ đầu cọc, 2:Khoan lõi UCS, 3:Nén tĩnh)", "unit": "-", "min": 1, "max": 3, "default": 2},
        ],
    },

    # =========================================================================
    # CHAPTER 3 (+2 -> 6 total in Ch.3)
    # =========================================================================
    {
        "slug": "ch3-grouting-topdown-circulating",
        "title": "Chương 3 (3.2.3 & 3.2.6): Khoan phụt phân đoạn Từ trên xuống vs Từ dưới lên & Phụt Tuần hoàn",
        "chapter_number": 3,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – So sánh công nghệ phụt Nền đá (Hồi vữa & Phân đoạn)",
        "description": "Minh họa sự khác biệt giữa phụt 1 chiều và phụt tuần hoàn (có ống cấp vữa + ống hồi vữa chống lắng đọng xi măng trong hố sâu); và trình tự phụt phân đoạn từ trên xuống (khoan 2,5–5 m -> ép nước -> phụt -> chờ 2–3h xói rửa -> khoan đoạn tiếp) so với phụt từ dưới lên dùng nút bịt.",
        "simplification_note": "Hiển thị tách lớp thành giếng khoan, đường vữa đi xuống, khe nứt ngang nhận vữa và đường ống hồi tuần hoàn về thùng trộn.",
        "source_ref": "Chương 3, Mục 3.2.3.1 – 3.2.3.5 & 3.2.6 (PDF tr. 107–119)",
        "steps": [
            {"step_index": 1, "title": "Phân biệt Phụt 1 chiều vs Phụt Tuần hoàn (Mục 3.2.3.1 – 3.2.3.2)", "purpose": "Hiểu tại sao hố khoan sâu phải dùng vòi tuần hoàn 2 đường ống tránh tắc lắng xi măng", "tasks": ["Lắp ống dẫn kép trong hố khoan: vữa bơm xuống đáy và phần dư quay ngược lên thùng khuấy theo van tiết lưu"], "equipment_used": ["Bơm vữa áp lực, van điều áp hồi vữa, đồng hồ áp suất kép"], "qc_checks": ["Lưu tốc dòng tuần hoàn đủ ngăn lắng hạt xi măng"], "technical_notes": "Phụt tuần hoàn điều chỉnh áp lực chính xác và không gây tắc ống cần.", "source_ref": "Mục 3.2.3.2"},
            {"step_index": 2, "title": "Quy trình Phụt Từ trên xuống (Top-Down) cho đá nứt nẻ mạnh sập thành", "purpose": "Gia cố từ tầng nông xuống tầng sâu tạo nút tự giữ để nâng áp lực phụt các tầng dưới", "tasks": ["Khoan đoạn 1 sâu 2,5–5 m -> xói ép nước kiểm tra Lugeon", "Phụt vữa đoạn 1 -> chờ 2–3 giờ đông kết sơ bộ rồi khoan phá lõi xuyên xuống đoạn 2"], "equipment_used": ["Máy khoan lõi xoay, nút bịt đơn miệng lỗ / đầu đoạn"], "qc_checks": ["Áp lực tăng dần theo chiều sâu mỗi phân đoạn"], "technical_notes": "Phụt xong mỗi đoạn phải xói rửa sạch nếu cần khoan tiếp khi vữa chưa quá cứng.", "source_ref": "Mục 3.2.3.4"},
            {"step_index": 3, "title": "Quy trình Phụt Từ dưới lên (Bottom-Up) cho đá bền thành hố", "purpose": "Rút ngắn thời gian thi công khi thành lỗ khoan không bị sập vách", "tasks": ["Khoan 1 mạch hết chiều sâu hố màn H", "Đặt nút bịt (packer) cô lập phân đoạn dưới cùng rồi nâng dần nút phụt từng đoạn lên tới mặt đất"], "equipment_used": ["Nút bịt cao su nở / cơ khí chịu áp cao"], "qc_checks": ["Kiểm tra kín nút bịt không cho vữa trào lên đoạn trên"], "technical_notes": "Năng suất cao gấp 2–3 lần phụt từ trên xuống trên nền đá cứng.", "source_ref": "Mục 3.2.3.5"},
        ],
        "parameters": [
            {"name": "stage_mode", "label": "Chế độ (1:Trên xuống, 2:Dưới lên tuần hoàn)", "unit": "-", "min": 1, "max": 2, "default": 2},
        ],
    },
    {
        "slug": "ch3-grouting-incidents-table37",
        "title": "Chương 3 (3.3.9 & Bảng 3.7): Sự cố Khoan phụt vữa (Trào vữa, Mất áp, Liên thông) & Xử lý",
        "chapter_number": 3,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Thư viện Sự cố Khoan phụt Bảng 3.7",
        "description": "Mô phỏng trực quan 4 sự cố điển hình nêu trong Bảng 3.7 giáo trình Chương 3: (1) Trào vữa dọc ngoài ống măng séc do vữa áo hỏng; (2) Trào vữa ra mặt đất / mái dốc khe nứt mở; (3) Liên thông sang lỗ khoan bên cạnh; (4) Tắc ống phụt / mất áp lực đột ngột — kèm nguyên nhân và biện pháp xử lý chuẩn.",
        "simplification_note": "Cho phép chuyển đổi 4 kịch bản sự cố để sinh viên quan sát hiện tượng ngầm gây sự cố và hành động khắc phục đúng nguyên tắc.",
        "source_ref": "Chương 3, Mục 3.3.9 – Bảng 3.7 & Mục 3.2.8 (PDF tr. 124–126, 142–144)",
        "steps": [
            {"step_index": 1, "title": "Sự cố 1: Trào vữa ngoài ống măng séc theo khe vữa áo", "purpose": "Nhận diện lỗi phụt sớm khi vữa áo chưa đạt cường độ hoặc rửa đáy hố chưa sạch", "tasks": ["Phát hiện vữa phụt trào ngược lên khe giữa ống thép và đất nền", "Ngừng phụt ngay, bơm bổ sung vữa chèn/vữa áo mác cao và chờ đủ 7 ngày trước khi phụt lại"], "equipment_used": ["Ống chèn miệng hố, bơm vữa đặc"], "qc_checks": ["Vữa áo đạt ~7,5 kG/cm² trước khi kích phá bằng tampon kép"], "technical_notes": "Xem Bảng 3.7 giáo trình Chương 3.", "source_ref": "Bảng 3.7"},
            {"step_index": 2, "title": "Sự cố 2: Trào vữa lên mặt đất / mái dốc khe nứt", "purpose": "Khắc phục đường thấm ưu tiên hoặc áp lực phụt vượt quá Pcp tầng nông", "tasks": ["Giảm ngay lưu lượng & áp lực phụt, chuyển sang vữa đặc có phụ gia đông kết nhanh/mùn cưa", "Đắp bịt khe trào mặt đất bằng nêm gỗ + vữa nhanh cứng rồi chuyển sang phụt gián đoạn"], "equipment_used": ["Phụ gia tăng đặc, đồng hồ chỉnh van giảm áp"], "qc_checks": ["Không vượt áp suất giới hạn nâng tầng đá/đất"], "technical_notes": "Áp dụng bơm từng đợt nghỉ (gián đoạn 30–60 phút) để vữa tự bít khe.", "source_ref": "Mục 3.2.8 & 3.3.9"},
            {"step_index": 3, "title": "Sự cố 3 & 4: Liên thông giữa các lỗ khoan & Tắc nghẽn dây dẫn", "purpose": "Xử lý hiện tượng thông mạch qua sỏi rỗng lớn hoặc dừng bơm đột ngột", "tasks": ["Khi thấy vữa chảy sang lỗ kế bên đang chờ: đậy van nút lỗ kia hoặc phụt đồng thời 2 lỗ", "Khi mất điện/tắc ống: lập tức xối rửa bằng nước sạch dưới áp thấp trước khi vữa đông cứng trong ống"], "equipment_used": ["Van khóa đầu hố phụ, bơm nước rửa dự phòng"], "qc_checks": ["Không để vữa đông cứng trong đoạn công tác chưa xong"], "technical_notes": "Luôn bố trí máy phát dự phòng và nguồn nước sạch xói rửa khẩn cấp tại trạm trộn.", "source_ref": "Mục 3.2.8"},
        ],
        "parameters": [
            {"name": "incident_type", "label": "Sự cố (1:Trào măng séc, 2:Trào mặt đất, 3:Thông lỗ kế)", "unit": "-", "min": 1, "max": 3, "default": 1},
        ],
    },

    # =========================================================================
    # CHAPTER 4 (+4 -> 10 total in Ch.4)
    # =========================================================================
    {
        "slug": "ch4-precast-lifting-splicing",
        "title": "Chương 4 (4.1.2): Chế tạo, Vận chuyển, Cẩu lắp 2 điểm (0,21L) & Hàn nối bản mã Cọc BTCT",
        "chapter_number": 4,
        "simulation_level": 2,
        "level_badge": "Cấp 2 – Sơ đồ mô-men cẩu cọc & Kê con kê vận chuyển",
        "description": "Mô phỏng quy trình chế tạo tại xưởng, đặt 2 con kê đúng điểm cẩu 0,21L (giảm mô-men uốn cân bằng âm/dương khi nâng hạ), cẩu dựng cọc vào giá búa và kiểm tra 2 máy kinh vĩ vuông góc trước khi hàn nối bản mã thân cọc.",
        "simplification_note": "Hiển thị vị trí móc cẩu chuẩn 0,207L ≈ 0,21L (cọc dài) hoặc 0,29L ≈ 0,3L (cọc ngắn) và con kê vận chuyển tránh nứt gãy cọc.",
        "source_ref": "Chương 4, Mục 4.1.2 (PDF tr. 153–155)",
        "steps": [
            {"step_index": 1, "title": "Đúc chế tạo cọc trên sân bãi phẳng & bảo dưỡng đạt cường độ", "purpose": "Đảm bảo kích thước hình học, bê tông mác thiết kế và độ thẳng trục cọc", "tasks": ["Lắp cốt thép chủ, đai xoắn, mũi cọc vát nhọn và bản mã thép đầu nối", "Đổ bê tông rung đầm đều, chỉ tháo cốp pha khi đạt ≥ 25% R28 và chỉ cẩu khi ≥ 70–100% R28"], "equipment_used": ["Khuôn thép định hình, đầm dùi (không chạm cốt thép)"], "qc_checks": ["Độ cong dọc thân cọc ≤ L/1000", "Chiều dày lớp bảo vệ ≥ 3 cm"], "technical_notes": "Kiểm tra kích thước bản mã đầu/đuôi cọc vuông góc với trục cọc.", "source_ref": "Mục 4.1.2.1"},
            {"step_index": 2, "title": "Xếp kho, Vận chuyển trên rơ-moóc kê đúng 2 điểm (0,21L)", "purpose": "Triệt tiêu mô-men uốn vượt khả năng kháng nứt của cọc đúc sẵn", "tasks": ["Đặt con kê gỗ phẳng dưới cọc tại hai vị trí cách hai đầu 0,207L (xếp ≤ 3–4 lớp chồng thẳng hàng gối kê)"], "equipment_used": ["Xe rơ-moóc dài, thanh gỗ kê chữ nhật"], "qc_checks": ["Hai gối kê cùng thẳng hàng giữa các tầng cọc chồng"], "technical_notes": "Cẩu sai điểm giữa cọc hay 1 đầu dễ làm gãy đôi cọc khi nhấc khỏi xe.", "source_ref": "Mục 4.1.2.2"},
            {"step_index": 3, "title": "Cẩu dựng 2 móc (0,21L) vào giá & Căn 2 máy kinh vĩ vuông góc", "purpose": "Đưa cọc vào tim hố thẳng đứng chuẩn ±0,5–1% trước khi hạ đoạn C1", "tasks": ["Buộc cáp qua 2 tai cẩu 0,21L để cân bằng nâng ngang rồi rút thẳng dựng đứng", "Đặt 2 máy kinh vĩ theo 2 phương X–Y vuông góc ngắm mép cọc"], "equipment_used": ["Cần trục, đòn gánh cẩu 2 điểm, 2 máy kinh vĩ"], "qc_checks": ["Kiểm tra vết nứt bề mặt trước khi dựng"], "technical_notes": "Thợ không đứng phía dưới đường quét ngang của đoạn cọc đang treo.", "source_ref": "Mục 4.1.2.2"},
            {"step_index": 4, "title": "Hàn nối bản mã cách mặt đất ~50 cm & Kiểm tra đường hàn", "purpose": "Truyền trọn lực dọc & mô-men giữa đoạn cọc dưới (C1) và đoạn trên (C2)", "tasks": ["Vệ sinh bản mã 4 mặt sạch gỉ, căn đồng trục bằng thước/kinh vĩ", "Hàn đối xứng 4 mặt tránh cong vênh cọc do co ngót nhiệt, gõ xỉ kiểm tra khuyết tật rồi sơn chống gỉ"], "equipment_used": ["2 máy hàn đối xứng, búa gõ xỉ, thước kiểm tra mối hàn"], "qc_checks": ["Bề mặt đường hàn liên tục đúng chiều cao thiết kế, không rỗ xỉ", "Chỉ đóng/ép tiếp sau khi mối hàn nguội tự nhiên"], "technical_notes": "Làm nguội mối hàn bằng nước lạnh sẽ gây giòn nứt thép nối!", "source_ref": "Mục 4.1.3.4"},
        ],
        "parameters": [
            {"name": "lift_angle", "label": "Góc cẩu dựng cọc (0° nằm -> 90° đứng)", "unit": "độ", "min": 0, "max": 90, "default": 45},
        ],
    },
    {
        "slug": "ch4-bored-pile-dry-method",
        "title": "Chương 4 (4.2.5 – Hình 4.19): Thi công Cọc khoan nhồi Phương pháp Khô / Toàn ống vách",
        "chapter_number": 4,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Trình tự Hình 4.19 (Không dung dịch Bentonite)",
        "description": "Mô phỏng phương pháp thi công cọc khoan nhồi không dùng dung dịch giữ thành (Phương pháp Khô trong đất sét dính ổn định trên MNN, hoặc dùng ống vách thép vặn/ép hạ suốt chiều sâu cọc Full Casing qua tầng sỏi/dòng chảy mạnh).",
        "simplification_note": "Thể hiện rõ trình tự Hình 4.19 giáo trình: a) Khoan tạo lỗ khô/ống vách suốt chiều sâu; b) Hạ lồng thép sạch khô; c) Đổ bê tông dâng; d) Rút ống vách hoàn thành.",
        "source_ref": "Chương 4, Mục 4.2.5 – Hình 4.19 (PDF tr. 187–190)",
        "steps": [
            {"step_index": 1, "title": "Hình 4.19a: Khoan tạo lỗ khô hoặc Hạ ống vách suốt chiều sâu (Full Casing)", "purpose": "Giữ thành lỗ bằng tự ổn định đất dính hoặc vách thép kín ngăn nước hoàn toàn", "tasks": ["Khoan ruột gà/gầu trong hố khô hoặc vừa khoan vừa xoay hạ từng đoạn ống thép nối ren tới đáy cọc", "Đáy hố sạch nước và không cần trạm trộn bentonite"], "equipment_used": ["Máy khoan guồng xoắn khô / Máy vặn ống vách Oscillator"], "qc_checks": ["Đáy hố khô ráo sạch mùn rời (< 5 cm)"], "technical_notes": "Rất phù hợp cầu vượt sông dòng chảy mạnh hoặc mặt bằng đô thị chật không đặt được bể bentonite.", "source_ref": "Mục 4.2.5"},
            {"step_index": 2, "title": "Hình 4.19b: Hạ lồng cốt thép vào hố khoan sạch", "purpose": "Đặt lồng thép đạt đúng tâm và cao độ không chạm vách đất hay bị kẹt bùn", "tasks": ["Treo hạ lồng thép có con kê định vị vòng ngoài", "Kiểm tra khe hở thông thoáng bên dưới trước khi đổ bê tông"], "equipment_used": ["Cần trục bánh xích, lồng thép có vòng đai"], "qc_checks": ["Lớp bê tông bảo vệ cốt thép đúng thiết kế 50–75 mm"], "technical_notes": "Thân bê tông đạt độ đồng nhất cao hơn do không tiếp xúc bùn dung dịch.", "source_ref": "Mục 4.2.5"},
            {"step_index": 3, "title": "Hình 4.19c: Đổ bê tông cọc qua ống dẫn hướng đáy & Rút dần ống vách", "purpose": "Đảm bảo bê tông đặc chắc không phân tầng khi rơi", "tasks": ["Đổ bê tông liên tục vào giữa lồng thép (dùng vòi phễu dẫn sâu chống phân tầng rơi tự do)", "Vừa đầm nhẹ vừa rút từng đoạn ống vách lên sao cho đáy ống luôn ngập dưới mặt bê tông"], "equipment_used": ["Xe trộn, phễu dẫn, kích rút ống vách"], "qc_checks": ["Bê tông không phân tầng, cao độ đỉnh đạt thiết kế"], "technical_notes": "Rút ống vách phải thẳng đứng tránh kéo lệch lồng thép.", "source_ref": "Mục 4.2.5"},
            {"step_index": 4, "title": "Hình 4.19d: Hoàn thiện đầu cọc sau khi rút hết ống vách", "purpose": "Cọc BTCT đặc chắc ngàm vững vào tầng đất chịu lực", "tasks": ["Vệ sinh mặt cọc, che chắn đầu cọc chờ thi công đài móng"], "equipment_used": ["Mốc nghiệm thu cao độ đầu cọc"], "qc_checks": ["Sai lệch tim cọc ≤ D/6 hoặc ≤ 75 mm"], "technical_notes": "Không có lớp vỏ bùn bentonite quanh thành cọc nên ma sát bên qs phát huy tốt.", "source_ref": "Mục 4.2.5"},
        ],
        "parameters": [
            {"name": "casing_mode", "label": "Kiểu hố (1:Đất khô tự ổn định, 2:Ống vách thép suốt chiều sâu)", "unit": "-", "min": 1, "max": 2, "default": 2},
        ],
    },
    {
        "slug": "ch4-bored-pile-qc-testing",
        "title": "Chương 4 (4.2.7.3): Kiểm tra Chất lượng Cọc (Siêu âm, PIT, PDA & Nén tĩnh / Osterberg)",
        "chapter_number": 4,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Cấu tạo 4 Thí nghiệm Nghiệm thu Cọc khoan nhồi",
        "description": "Mô hình mặt cắt dọc thân cọc khoan nhồi thể hiện nguyên lý 4 phương pháp thí nghiệm trọng tâm Mục 4.2.7.3: (1) Siêu âm truyền qua (Cross-Hole Sonic Logging) phát hiện rỗ/thắt eo; (2) Biến dạng nhỏ PIT (sóng ứng suất búa tay); (3) Biến dạng lớn PDA / CAPWAP (búa rơi nặng); (4) Nén tĩnh dàn chất tải / kích thủy lực ≥ 2×Ptk & Hộp kích Osterberg đặt gần mũi cọc.",
        "simplification_note": "Sơ đồ thiết bị và đường truyền sóng/tải mang tính trực quan nguyên lý để phân biệt thí nghiệm toàn vẹn thân cọc (PIT, Siêu âm) với thí nghiệm sức chịu tải (Nén tĩnh, PDA, O-cell).",
        "source_ref": "Chương 4, Mục 4.2.7.3 (PDF tr. 202–207)",
        "steps": [
            {"step_index": 1, "title": "1. Siêu âm truyền qua (CSL) kiểm tra độ đồng nhất thân cọc", "purpose": "Phát hiện khuyết tật rỗ tổ ong, lẫn bentonite, thắt eo dọc suốt chiều dài cọc", "tasks": ["Bơm đầy nước vào các ống siêu âm Ø40–60 mm đã gắn sẵn trên lồng thép", "Thả đồng thời đầu phát & đầu thu từ đáy kéo đều lên đo vận tốc xung siêu âm V(z)"], "equipment_used": ["Máy siêu âm đa kênh, 3–4 đầu dò tời đồng bộ"], "qc_checks": ["Vận tốc sóng giảm > 20–30% báo hiệu bê tông yếu/rỗ tại cao độ đó"], "technical_notes": "Kiểm tra ngay sau ≥ 7 ngày kể từ khi đổ bê tông.", "source_ref": "Mục 4.2.7.3"},
            {"step_index": 2, "title": "2. Thử biến dạng nhỏ PIT (Pile Integrity Test)", "purpose": "Kiểm tra nhanh hàng loạt tính liên tục & vị trí bất thường tiết diện/mũi cọc", "tasks": ["Mài phẳng đỉnh cọc gắn đầu đo gia tốc", "Gõ búa tay chuyên dụng và ghi sóng phản xạ theo chiều dài cọc L"], "equipment_used": ["Máy PIT, búa cầm tay, cảm biến gia tốc"], "qc_checks": ["Đồ thị sóng phản xạ đáy rõ nét, không có xung phản xạ dương/âm sớm bất thường"], "technical_notes": "Hạn chế ở cọc quá dài L/D > 30 hoặc vùng cọc quá sâu dưới lớp đất cứng.", "source_ref": "Mục 4.2.7.3"},
            {"step_index": 3, "title": "3. Thử biến dạng lớn PDA (CAPWAP) & Nén tĩnh cọc / Hộp kích Osterberg", "purpose": "Xác định sức chịu tải cực hạn tổng cộng và tách riêng ma sát thân Qs / mũi Qp", "tasks": ["Gắn cặp đầu đo biến dạng & gia tốc gần đầu cọc, thả búa nặng PDA (biến dạng lớn)", "Hoặc lắp dầm phản lực nén tĩnh / bơm kích thủy lực hộp Osterberg (O-cell) đẩy hai chiều"], "equipment_used": ["Hệ máy PDA, kích thủy lực nén tĩnh, hộp kích Osterberg"], "qc_checks": ["Sức chịu tải thử nghiệm đạt ≥ 2×P_tk thiết kế", "Biến dạng dư sau dỡ tải đạt tiêu chuẩn"], "technical_notes": "Osterberg rất hiệu quả cho cọc siêu lớn ở giữa sông không xếp được đối trọng lớn.", "source_ref": "Mục 4.2.7.3"},
        ],
        "parameters": [
            {"name": "qc_test_mode", "label": "Thí nghiệm (1:Siêu âm CSL, 2:PIT, 3:PDA, 4:Nén tĩnh & O-Cell)", "unit": "-", "min": 1, "max": 4, "default": 4},
        ],
    },
    {
        "slug": "ch4-bored-pile-defects",
        "title": "Chương 4 (4.2.8): Sự cố & Khuyết tật Cọc khoan nhồi (Sập vách, Kẹt lồng, Tắc Tremie, Thắt eo/Bùn đáy)",
        "chapter_number": 4,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Nhận diện Nguyên nhân & Cách xử lý 4 Nhóm Sự cố",
        "description": "Mô phỏng trực quan mặt cắt dọc hố khoan / thân cọc thể hiện 4 nhóm sự cố nghiêm trọng trong Mục 4.2.8 giáo trình: (1) Sập lở vách hố khoan do mực bentonite thấp hoặc kéo gầu quá nhanh gây hiệu ứng piston; (2) Mắc kẹt / Đẩy trồi lồng thép khi rút ống vách; (3) Tắc ống Tremie hoặc nhấc miệng ống thoát khỏi mặt bê tông làm kẹp bùn; (4) Đệm bùn đáy cọc & thắt eo thân cọc.",
        "simplification_note": "Mỗi kịch bản minh họa vị trí phát sinh khuyết tật ẩn trong lòng đất và các thao tác phòng ngừa/xử lý chuẩn theo giáo trình.",
        "source_ref": "Chương 4, Mục 4.2.8.1 – 4.2.8.4 (PDF tr. 208–211)",
        "steps": [
            {"step_index": 1, "title": "Nhóm 1 (Mục 4.2.8.1): Sập lở vách hố khoan khi khoan", "purpose": "Nhận diện tác hại của mất áp lực dung dịch (ΔH < 1,2m) hoặc kéo gầu nhanh 0,5 m/s", "tasks": ["Tăng độ nhớt/tỷ trọng bentonite, luôn duy trì mực cao hơn MNN ≥ 1,2–1,5 m", "Sập nặng: ngừng khoan lấp lại cát+sét và khoan lại sau ổn định"], "equipment_used": ["Ống vách sâu hơn, bơm tuần hoàn bentonite đậm đặc"], "qc_checks": ["Kiểm tra hàm lượng cát < 6% và tỷ trọng γ ≥ 1,05–1,2"], "technical_notes": "Tuyệt đối kéo gầu từ từ để bentonite kịp chảy bù xuống dưới gầu.", "source_ref": "Mục 4.2.8.1"},
            {"step_index": 2, "title": "Nhóm 2 (Mục 4.2.8.2): Kẹt lồng thép, Đẩy trồi lồng thép khi đổ bê tông", "purpose": "Khắc phục méo hố khoan hoặc bê tông dâng mạnh cuốn nổi lồng cốt thép", "tasks": ["Không dậm lồng thép mạnh làm bung sập vách -> nhấc lên nạo vét đáy sạch sẽ", "Neo chặt 6–8 thanh chủ vào giá ống vách và giảm tốc độ đổ khi bê tông qua chân lồng"], "equipment_used": ["Gầu vét đáy, thép neo giữ đầu lồng"], "qc_checks": ["Kiểm tra cao độ đỉnh lồng thép liên tục trong khi đổ bê tông"], "technical_notes": "Đẩy trồi lồng thép thường xảy ra do độ sụt bê tông thấp hoặc đổ quá nhanh.", "source_ref": "Mục 4.2.8.2"},
            {"step_index": 3, "title": "Nhóm 3 & 4 (Mục 4.2.8.3–4.2.8.4): Tắc ống Tremie, Kẹp bentonite thắt eo & Bùn đáy", "purpose": "Phòng ngừa đứt đoạn bê tông thân cọc và giảm sức chống mũi do không thổi rửa sạch đáy", "tasks": ["Giữ đáy ống tremie luôn ngập 1–3 m trong bê tông tươi, khống chế độ sụt 18 ± 1 cm", "Thổi rửa khí nén 20–30 phút tới khi cặn đáy ≤ 10 cm ngay trước khi đặt tremie"], "equipment_used": ["Máy nén khí thổi rửa đáy, cần trục nhấc nhẹ thông tắc ống"], "qc_checks": ["Đường kính & siêu âm/khoan lõi đối chứng thân cọc tại vị trí nghi ngờ"], "technical_notes": "Nhấc quá tay làm hở miệng tremie sẽ cuốn bùn bentonite vào giữa thân cọc gây thắt eo/gãy cọc.", "source_ref": "Mục 4.2.8.4"},
        ],
        "parameters": [
            {"name": "defect_case", "label": "Sự cố (1:Sập vách, 2:Trồi lồng thép, 3:Tắc/hở Tremie thắt eo, 4:Bùn đáy cọc)", "unit": "-", "min": 1, "max": 4, "default": 3},
        ],
    },

    # =========================================================================
    # CHAPTER 5 (+2 -> 8 total in Ch.5)
    # =========================================================================
    {
        "slug": "ch5-open-cut-slope-dewatering",
        "title": "Chương 5 (5.1 – 5.2.1): Đào Hố móng Mái dốc tự nhiên / Bậc thang, Thoát nước & Rào chắn",
        "chapter_number": 5,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Giải pháp Mở đào Hố móng Không cừ chắn",
        "description": "Mô phỏng giải pháp bảo vệ hố móng bằng mái dốc ổn định (1:m) và đào giật cấp có cơ bậc thang cho mặt bằng rộng; kết hợp mương rãnh chân ta-luy, hố thu nước bơm hạ mực nước ngầm bề mặt, đê chắn nước tràn miệng hố và rào chắn an toàn có đèn cảnh báo.",
        "simplification_note": "Áp dụng khi mặt bằng công trường rộng không sát công trình lân cận và mực đất ổn định dưới góc mái dốc tính toán.",
        "source_ref": "Chương 5, Mục 5.1 – 5.2.1 (PDF tr. 216–221)",
        "steps": [
            {"step_index": 1, "title": "Định vị trục móng, rào chắn an toàn & rãnh thoát nước mưa bề mặt", "purpose": "Bảo vệ biên hố đào không xói lở do nước mặt và đảm bảo an toàn người/xe cộ", "tasks": ["Cắm mốc tim hố móng vượt ngoài mép đào, lắp dựng hàng rào chắn sơn phản quang cách mép ≥ 1 m", "Đào rãnh thoát nước vòng ngoài ngăn nước mưa chảy tràn xuống mái dốc"], "equipment_used": ["Máy toàn đạc, hệ rào chắn cảnh báo, máy đào mini"], "qc_checks": ["Mặt bằng không đặt tải trọng/vật liệu nặng trong vùng lăng thể trượt mái dốc"], "technical_notes": "Xem Mục 5.1.1 & 5.1.2.2 giáo trình.", "source_ref": "Mục 5.1"},
            {"step_index": 2, "title": "Đào hố mở theo góc mái dốc 1:m hoặc Giật bậc thang (Benching)", "purpose": "Đảm bảo hệ số ổn định mái đất tự nhiên không cần tường cừ tốn kém", "tasks": ["Đào theo lớp từ trên xuống tạo mái ta-luy 1:1 tới 1:1,5 tùy loại đất", "Với hố sâu > 3–4 m đào giật cấp để giảm chiều cao mái dốc thẳng và đặt đường vận chuyển"], "equipment_used": ["Máy đào gầu nghịch, xe ben vận chuyển đất thừa đi đổ"], "qc_checks": ["Kiểm tra vết nứt rạn trên đỉnh mái dốc hàng ngày"], "technical_notes": "Khi gặp đất cát chảy hoặc sát nhà dân phải chuyển ngay sang cọc cừ chống đỡ (Mục 5.2.2).", "source_ref": "Mục 5.2.1"},
            {"step_index": 3, "title": "Đào rãnh thu nước chân mái dốc & Hố tụ bơm thoát nước", "purpose": "Thu gom nước thấm qua mái đất giữ hố đào khô ráo sạch sẽ thi công bê tông", "tasks": ["Bố trí rãnh đá/gạch chạy quanh chu vi đáy móng dẫn về hố ga tụ nước đặt góc hố", "Lắp đặt máy bơm chìm hút liên tục trong khi đổ bê tông lót và móng"], "equipment_used": ["Máy bơm chìm thoát nước, ống xả cao su"], "qc_checks": ["Mực nước hố tụ luôn thấp hơn đáy móng ≥ 0,5 m"], "technical_notes": "Không đặt hố bơm ngay sát cạnh đáy đài móng mới đào tránh xói đất chân móng.", "source_ref": "Mục 5.1.2"},
        ],
        "parameters": [
            {"name": "slope_ratio", "label": "Độ dốc mái 1:m (0.75..1.5)", "unit": "m", "min": 0.75, "max": 1.5, "default": 1.1},
        ],
    },
    {
        "slug": "ch5-excavation-topdown-hazards",
        "title": "Chương 5 (5.2.3.3 & 5.3.5): Biện pháp Top-Down & Nhận diện 3 Sự cố Hố móng Đô thị",
        "chapter_number": 5,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Giằng chống Sàn Top-Down & Phân tích Sự cố Hố đào",
        "description": "Mô phỏng song song: (Chế độ Top-Down 5.2.3.3) Tường Barrette + Cột chống tạm Kingpost + Đổ sàn tầng hầm trên xuống làm hệ văng chống cứng tuyệt đối; và (Chế độ Sự cố 5.3.5) 3 nguy cơ mất ổn định hố móng: Rò khớp cừ chảy cát/nước, Trồi bùn đáy hố sâu và Chuyển vị tường gây lún nứt công trình lân cận.",
        "simplification_note": "Minh họa hình học cơ chế sự cố nhằm hỗ trợ giảng dạy nhận diện nguy cơ và đọc tình huống Chương 5.",
        "source_ref": "Chương 5, Mục 5.2.3.3, 5.2.4 & 5.3.5 (PDF tr. 230–248)",
        "steps": [
            {"step_index": 1, "title": "Phương pháp Top-Down: Hạ cột Kingpost & Tường vây Barrette", "purpose": "Truyền tải sàn tầng hầm xuống cọc khoan nhồi giúp thi công vừa lên phần thân vừa đào sâu hầm", "tasks": ["Khoan cọc nhồi kết hợp hạ cột thép chữ H (Kingpost) chính xác ±10 mm", "Thi công xong vòng tường vây Barrette kín khít quanh chu vi tầng hầm"], "equipment_used": ["Gầu ngoạm Barrette, khung định vị Kingpost laser"], "qc_checks": ["Độ thẳng đứng & tâm cột Kingpost ≤ 10 mm"], "technical_notes": "Phù hợp hố đào siêu sâu trong phố chật hẹp cần rút ngắn tiến độ.", "source_ref": "Mục 5.2.3.3"},
            {"step_index": 2, "title": "Đào đất qua lỗ mở sàn tầng trệt -> hầm B1 -> hầm B2 (chống đỡ bằng bản sàn BTCT)", "purpose": "Thay thế hệ thanh chống thép tạm bằng chính sàn bê tông cốt thép vĩnh cửu độ cứng lớn", "tasks": ["Đổ sàn tầng trệt trên nền đất gọt phẳng rồi đào đất chui bên dưới qua ô sàn mở", "Hệ sàn vĩnh cửu chống ngang giữ tường vây hầu như không chuyển vị ngang"], "equipment_used": ["Máy đào gầu nhỏ dưới sàn, băng tải/gầu múc qua lỗ mở"], "qc_checks": ["Kiểm tra thông gió, chiếu sáng dưới hầm và độ kín khớp stop-end tường vây"], "technical_notes": "Giảm tối đa ảnh hưởng lún nứt nhà lân cận so với cừ + strut thông thường.", "source_ref": "Mục 5.2.3.3"},
            {"step_index": 3, "title": "Nhận diện Sự cố Mục 5.3.5: Rò khớp cừ chảy cát, Trồi đáy & Lún nhà lân cận", "purpose": "Phát hiện sớm dấu hiệu sụt đất ngoài tường và xử lý kịp thời", "tasks": ["Quan sát mạch nước đục cuốn cát phun qua khe khớp cừ lệch", "Theo dõi hiện tượng bùn đáy hố trồi lên và vết nứt kéo trên công trình nhà liền kề"], "equipment_used": ["Bao tải cát + bơm phụt vữa keo chặn khớp ngoài, tăng tải bịt đáy"], "qc_checks": ["Mốc lún nhà dân & ống nghiêng Inclinometer báo vượt ngưỡng cảnh báo"], "technical_notes": "Xử lý khẩn cấp bằng phụt vữa hóa chất bịt khớp ngoài cừ và lấp tạm cân bằng đáy nếu sắp sập.", "source_ref": "Mục 5.3.5"},
        ],
        "parameters": [
            {"name": "mode_5b", "label": "Chế độ (1:Top-Down bình thường, 2:Sự cố Rò khớp/Trồi đáy)", "unit": "-", "min": 1, "max": 2, "default": 1},
        ],
    },

    # =========================================================================
    # CHAPTER 6 (+1 -> 3 total in Ch.6)
    # =========================================================================
    {
        "slug": "ch6-iot-dms-gis-monitoring",
        "title": "Chương 6 (6.4 – 6.5): Hệ thống Quan trắc IoT Công trường (Lún, Inclinometer, Piezometer) & Liên kết DMS–GIS",
        "chapter_number": 6,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Mạng cảm biến IoT, Cảnh báo sớm & Quản lý Hồ sơ số",
        "description": "Mô phỏng trực quan kiến trúc hệ thống quan trắc tự động dựa trên IoT trên công trường nền móng: các cảm biến đầu vào (ống đo nghiêng Inclinometer, đầu đo áp lực lỗ rỗng Piezometer, mốc lún thủy chuẩn tự động, cảm biến rung chân nhà dân) -> bộ thu phát LoRaWAN dùng pin mặt trời -> truyền dữ liệu lên nền tảng Digital Twin liên kết bản đồ GIS và hồ sơ nghiệm thu DMS.",
        "simplification_note": "Toàn bộ chuỗi tín hiệu và ngưỡng cảnh báo trong cảnh là dữ liệu mô phỏng phục vụ học tập kiến trúc IoT–DMS–GIS (Mục 6.4–6.5).",
        "source_ref": "Chương 6, Mục 6.4 – 6.5 (PDF tr. 283–290)",
        "steps": [
            {"step_index": 1, "title": "Bố trí mạng cảm biến IoT tại các vị trí xung yếu nền móng", "purpose": "Thu thập liên tục chuyển vị, mực nước ngầm và rung chấn công trường", "tasks": ["Gắn Inclinometer dọc tường chắn, Piezometer tại tầng cát ngậm nước đáy hố", "Đặt cảm biến rung & lăng kính quang học tự động lên kết cấu nhà dân liền kề"], "equipment_used": ["Inclinometer đa tầng, Piezometer dây rung, Geophone đo rung"], "qc_checks": ["Chu kỳ lấy mẫu tự động 15–30 phút/lần liên tục 24/7"], "technical_notes": "Xem Hình kiến trúc 4 tầng IoT Mục 6.4.1.", "source_ref": "Mục 6.4.1"},
            {"step_index": 2, "title": "Truyền dữ liệu LoRaWAN & Cơ chế Cảnh báo Sớm 3 cấp (Vàng/Cam/Đỏ)", "purpose": "Phát hiện xu hướng gia tốc lún/chuyển vị bất thường trước khi xảy ra sự cố", "tasks": ["Gửi gói dữ liệu qua trạm cổng LoRaWAN năng lượng mặt trời về máy chủ", "So sánh tức thời với ngưỡng thiết kế (Ví dụ: δ_max, v_rung < 5 mm/s)"], "equipment_used": ["Trạm Gateway LoRaWAN Solar, Phần mềm cảnh báo sớm"], "qc_checks": ["Tự động gửi cảnh báo SMS/Dashboard khi chạm 70%–85%–100% ngưỡng"], "technical_notes": "Mục 6.4.3: Giá trị quan trắc phải được kỹ sư kiểm tra đối chiếu thủy chuẩn thực tế.", "source_ref": "Mục 6.4.3"},
            {"step_index": 3, "title": "Liên kết hồ sơ số DMS – GIS – BIM cho truy xuất pháp lý vòng đời công trình", "purpose": "Gắn nhật ký khoan, biên bản thí nghiệm, vị trí tọa độ GIS và chuỗi IoT lên từng cọc/tấm tường", "tasks": ["Đồng bộ biên bản siêu âm cọc & hồ sơ nghiệm thu vào hệ DMS", "Click cấu kiện bất kỳ trên mô hình số để tra cứu bản vẽ hoàn công + dữ liệu quan trắc"], "equipment_used": ["Hệ quản lý tài liệu DMS, Bản đồ tọa độ GIS công trường"], "qc_checks": ["100% hồ sơ hoàn công có mã truy xuất ID thống nhất"], "technical_notes": "Xem Mục 6.5.3: Liên kết DMS – BIM – IoT – GIS.", "source_ref": "Mục 6.5.3"},
        ],
        "parameters": [
            {"name": "alert_level", "label": "Mức tải cảnh báo IoT (1:An toàn, 2:Chú ý, 3:Vượt ngưỡng)", "unit": "-", "min": 1, "max": 3, "default": 2},
        ],
    },
]


# Additional equipment/structure assets to make ASSET_LIBRARY_CATALOG complete (35 total!)
PART2_ASSET_ITEMS = [
    ("eq_vibro_hammer", "Búa rung cao tần hạ cọc & cừ thép (Vibro Hammer)", "equipment", "Đầu kẹp thủy lực và hộp rung lệch tâm tạo lực kích thích dọc trục hạ cọc ống/thép hình/cừ Larsen.", {"freq_rpm": 1600, "centrifugal_kn": 850}),
    ("eq_vibratory_roller", "Xe lu rung đầm nén đất bề mặt (Vibratory Roller)", "equipment", "Xe lu bánh thép gắn bộ rung thủy lực đầm chặt từng lớp đất đắp dày 20–30 cm đạt độ chặt K ≥ 0,95.", {"weight_ton": 12.0, "drum_width_m": 2.1}),
    ("eq_dynamic_tamper", "Quả tạ thép đầm nện nặng & Móc nhả tự do 15–40T", "equipment", "Cẩu bánh xích hạng nặng nâng thả quả tạ thép bát giác từ độ cao 10–25 m nén chặt nền sâu 5–20 m.", {"weight_ton": 15.0, "drop_m": 16.0}),
    ("eq_slurry_bentonite_plant", "Trạm cấp, thu hồi & lắng lọc dung dịch Bentonite + Silo", "equipment", "Hệ bồn trộn sét bentonite, máy rây cát/ly tâm thu hồi bùn sạch cấp lại cho hố khoan cọc nhồi & tường barrette.", {"capacity_m3": 45.0}),
    ("eq_concrete_mixer_truck", "Xe bồn trộn vận chuyển bê tông thương phẩm (Mixer Truck)", "equipment", "Xe bồn quay cấp bê tông độ sụt 18 ± 1 cm liên tục vào phễu ống Tremie đổ cọc nhồi & bê tông bịt đáy.", {"drum_m3": 9.0}),
    ("eq_excavator_pit", "Máy đào gầu nghịch chuyên dụng thi công hố móng (Excavator)", "equipment", "Máy đào bánh xích đào bóc lớp đất yếu thế nền và đào phân tầng trong khung vây hố móng đô thị.", {"bucket_m3": 1.2, "reach_m": 9.2}),
    ("eq_pile_qc_kit", "Bộ thiết bị Kiểm tra chất lượng Cọc (Siêu âm CSL, PIT, PDA & O-Cell)", "equipment", "Tổ hợp đầu dò siêu âm đa kênh, búa đo PIT, bộ cảm biến biến dạng lớn PDA và hộp kích Osterberg.", {"channels": 4}),
]


# Rich metadata for ALL 35 AssetLibraryItems -> displayed in Equipment 3D Library & Inspectors!
ASSET_METADATA_BY_CODE = {
    "eq_bored_pile_rig": {
        "chapter_ref": "Chương 4, Mục 4.2.4 – 4.2.6",
        "related_sim_slug": "ch4-bored-pile-construction",
        "key_specs": "Mô-men xoắn 180–280 kN·m | Cần Kelly ống lồng L ≤ 60 m | Tốc độ quay 20–30 vòng/phút",
        "working_principle": "Xe bánh xích mang tháp khoan thẳng đứng dẫn hướng cần Kelly truyền mô-men và lực đẩy ép gầu khoan cắt đất từ đáy lỗ khoan trong môi trường giữ thành bentonite.",
        "parts_breakdown": ["Xích di chuyển & thân quay thủy lực", "Tháp dẫn hướng thăng bằng đứng", "Đầu quay Rotary Drive & Cần Kelly ống lồng", "Gầu khoan xoay đáy đóng mở"],
    },
    "eq_crawler_crane": {
        "chapter_ref": "Chương 4 & 5, Mục 4.2.6 / 5.5.2",
        "related_sim_slug": "ch4-precast-lifting-splicing",
        "key_specs": "Cần dàn thép ống không gian 22–45 m | Sức nâng 50–100 tấn | Đối trọng sau quay 360°",
        "working_principle": "Phục vụ cẩu lắp lồng cốt thép, lắp tháo ống vách thép, tổ hợp & rút từng đoạn ống Tremie và treo gầu ngoạm/búa rung ổn định trên nền đường công vụ.",
        "parts_breakdown": ["Bệ xích bánh rộng giảm áp lực nền", "Cabin điều khiển & cụm tời cáp đôi", "Hệ cần giàn không gian Lattice Truss", "Móc cẩu chính + đối trọng"],
    },
    "eq_pile_driver_rig": {
        "chapter_ref": "Chương 4, Mục 4.1.3",
        "related_sim_slug": "ch4-driven-precast-pile",
        "key_specs": "Chiều cao giá búa 18–26 m | Búa Diezen 2,5–7 tấn / Thủy lực | Đánh giá độ chối cuối",
        "working_principle": "Quả búa rơi nén khí-nhiên liệu hoặc thủy lực đập truyền xung lực qua mũ cọc (có đệm gỗ/nhựa) hạ cọc BTCT hoặc cọc thép xuyên đất tới lớp chịu lực.",
        "parts_breakdown": ["Khung giá dẫn hướng đứng puly đỉnh", "Thân búa Diezen/Thủy lực + Quả pit-tông", "Mũ chụp đầu cọc kèm đệm đàn hồi", "Cáp kéo dựng cọc & kẹp định hướng"],
    },
    "eq_static_pile_press": {
        "chapter_ref": "Chương 4, Mục 4.1.4",
        "related_sim_slug": "ch4-static-pile-pressing",
        "key_specs": "Lực ép 120–320 tấn | Hai xi-lanh thủy lực đối xứng | Độ nghiêng bệ ≤ 0,5%",
        "working_principle": "Dùng phản lực trọng lượng khối đối trọng gang/bê tông xếp hai bên truyền qua 2 kích thủy lực kẹp thân/đầu cọc ép êm xuống đất, không gây rung chấn nhà lân cận.",
        "parts_breakdown": ["Dầm đáy & hệ khung dẫn hướng", "Cặp kích thủy lực hành trình kép", "Ngàm kẹp ôm thân cọc / chụp đỉnh", "Khối đối trọng bê tông xếp tầng"],
    },
    "eq_vibro_hammer": {
        "chapter_ref": "Chương 4 (4.1.5) & Chương 5 (5.3.3.3)",
        "related_sim_slug": "ch4-vibratory-pile-driving",
        "key_specs": "Tần số 1.200–2.000 v/ph | Ngàm kẹp thủy lực đơn/đôi | Hạn chế ma sát đất rời",
        "working_principle": "Hai trục lệch tâm quay ngược chiều triệt tiêu lực ngang, cộng hưởng lực kích dọc trục tần số cao làm đất cát quanh mũi cọc giảm ma sát và chìm nhanh.",
        "parts_breakdown": ["Giá treo giảm chấn lò xo/cao su", "Hộp rung chứa cặp khối lệch tâm", "Ngàm kẹp thủy lực áp lực cao", "Trạm nguồn thủy lực / cáp điện"],
    },
    "eq_pvd_mandrel_rig": {
        "chapter_ref": "Chương 2, Mục 2.3.1.5",
        "related_sim_slug": "ch2-pvd-sand-drainage",
        "key_specs": "Trục tâm chữ nhật 60×120 mm | Vạch chia chiều sâu từng cm | Quả dọi kiểm thẳng",
        "working_principle": "Dải bấc thấm luồn bên trong lòng trục tâm thép chữ nhật rỗng được ép thẳng xuống tầng bùn yếu; tại đáy bản neo thép gập giữ bấc ở lại khi rút trục.",
        "parts_breakdown": ["Máy cơ sở bánh xích & tháp dẫn hướng", "Trục tâm chữ nhật 60×120 mm có vạch cm", "Cuộn băng bấc thấm PVD trên giá lăn", "Quả dọi căn đứng & neo giữ đầu bấc"],
    },
    "eq_dsm_mixer_rig": {
        "chapter_ref": "Chương 2, Mục 2.6.2",
        "related_sim_slug": "ch2-dsm-deep-soil-mixing",
        "key_specs": "Đường kính cánh trộn 0,6–1,2 m | Bơm vữa W/C = 0,8–1,2 | Không moi đất lên",
        "working_principle": "Khoan xuống bằng mũi xới rồi vừa xoay đảo chiều nâng lên vừa phun hồ xi măng trộn cưỡng bức với đất sét nhão tại chỗ thành cột xi măng đất đồng nhất.",
        "parts_breakdown": ["Xe cơ sở gắn tháp dẫn động", "Cụm động cơ đầu xoay trên tháp", "Cần trộn & các tầng cánh cắt-khuấy", "Silo xi măng + đầu đo lưu lượng vữa"],
    },
    "eq_jet_grout_rig": {
        "chapter_ref": "Chương 2, Mục 2.6.3",
        "related_sim_slug": "ch2-jet-grouting",
        "key_specs": "Áp lực phun 200–400 atm | 1 pha (S) / 2 pha (D) / 3 pha (T) | Vận tốc quay–rút chuẩn",
        "working_principle": "Phun tia nước/khí/vữa siêu áp qua lỗ vòi ngang cắt phá cấu trúc đất xung quanh lỗ khoan và hòa trộn thành cọc đất–xi măng đường kính tới 1,5–2,5 m.",
        "parts_breakdown": ["Giá khoan nhẹ linh hoạt trong hố hẹp", "Cần khoan kép 2–3 đường dẫn đồng trục", "Đầu phun béc tia ngang hợp kim cứng", "Bơm cao áp 400 atm + máy nén khí"],
    },
    "eq_vibratory_roller": {
        "chapter_ref": "Chương 2, Mục 2.1.4.1",
        "related_sim_slug": "ch2-surface-compaction",
        "key_specs": "Trọng lượng 10–14 tấn | Trống rung thép Ø1,5 m | Vận tốc 2–4 km/h",
        "working_principle": "Trống lăn thép vừa tải tĩnh vừa tạo xung rung nén chặt từng lớp đất rải 20–30 cm đạt độ chặt yêu cầu K ≥ 0,95 ở lân cận độ ẩm tối ưu Wopt.",
        "parts_breakdown": ["Khung gập khớp lái thủy lực", "Trống lu thép phía trước gắn trục rung", "Cabin che nắng / bảng điều khiển tần số", "Lốp cao su bám ma sát phía sau"],
    },
    "eq_dynamic_tamper": {
        "chapter_ref": "Chương 2, Mục 2.1.4.2",
        "related_sim_slug": "ch2-dynamic-compaction",
        "key_specs": "Quả tạ 10–40 tấn | Chiều cao rơi tự do 10–25 m | Năng lượng W·h ≤ 1000 t·m",
        "working_principle": "Nâng quả tạ thép nặng lên cao rồi nhả chốt rơi tự do truyền sóng xung kích phá vỡ kết cấu đất rời bão hòa hoặc đất đắp hỗn hợp sâu 5–20 m.",
        "parts_breakdown": ["Cần trục bánh xích siêu trọng gia cường", "Móc nhả chốt rơi tự do (Trip Hook)", "Cáp chịu lực chống xoắn", "Quả tạ thép đúc bát giác đặc có lỗ thông khí"],
    },
    "eq_vibroflot_probe": {
        "chapter_ref": "Chương 2, Mục 2.1.4.3",
        "related_sim_slug": "ch2-vibro-compaction",
        "key_specs": "Chiều sâu xử lý 10–20 m | Tia nước xói 4–6 bar | Rung ngang cưỡng bức",
        "working_principle": "Hạ đầu rung thủy lực kết hợp tia nước xói đáy xuống nền cát rời làm hóa lỏng cục bộ, rồi cấp bù cát sỏi và rung kéo lên tái sắp xếp chặt hạt đất.",
        "parts_breakdown": ["Cần treo & khớp chống rung", "Đoạn nối dẫn ống nước/dầu", "Đầu rung chứa mô-tơ lệch tâm quay ngang", "Mũi nón có các lỗ vòi phun tia nước áp lực"],
    },
    "eq_vacuum_pump_membrane": {
        "chapter_ref": "Chương 2, Mục 2.3.2",
        "related_sim_slug": "ch2-vacuum-consolidation",
        "key_specs": "Áp suất chân không ≥ 70–85 kPa | Màng HDPE kín khí 2 lớp | Rãnh bùn bịt biên",
        "working_principle": "Hệ bơm chân không vòng nước duy trì áp suất âm dưới lớp màng kín khí vùi mép vào rãnh sét bentonite, hút nước lỗ rỗng qua PVD và ống lọc ngang mà không gây trồi đất biên.",
        "parts_breakdown": ["Bơm chân không vòng nước & bình tách khí-nước", "Đồng hồ áp kế chân không (≥ 75 kPa)", "Màng kín khí HDPE + Vải địa bảo vệ", "Ống lọc ngang đục lỗ bọc màng lọc kết nối PVD"],
    },
    "eq_grout_pump_mixer": {
        "chapter_ref": "Chương 3, Mục 3.2.5 & 3.3.8",
        "related_sim_slug": "ch3-grouting-topdown-circulating",
        "key_specs": "Áp lực bơm ≥ 1,5–2×Ptk | Bồn trộn cánh khuấy có thước đo | Đồng hồ áp lực kép",
        "working_principle": "Trộn hồ xi măng–bentonite–phụ gia đúng nồng độ thiết kế, bơm đẩy vữa vào khe nứt đá hoặc qua ống măng séc nền cát sỏi và cho phép hồi tuần hoàn vữa dư.",
        "parts_breakdown": ["Silo chứa xi măng rời & cân định lượng", "Thùng trộn tốc độ cao & thùng chứa có khuấy", "Bơm pit-tông áp lực cao chống tắc hạt", "Đầu phân phối có van hồi tuần hoàn & áp kế"],
    },
    "eq_trench_grab": {
        "chapter_ref": "Chương 3 (3.4) & Chương 5 (5.5.2)",
        "related_sim_slug": "ch5-barrette-diaphragm-wall",
        "key_specs": "Bề rộng gầu 0,6–1,2 m | Chiều dài ngàm panel 2,5–3,2 m | Cân nghiêng điện tử",
        "working_principle": "Gầu ngoạm cáp/thủy lực đóng mở hai má đào thẳng đứng hố tường dẫn hướng trong dung dịch bentonite, có cánh dẫn hướng điều chỉnh độ thẳng đứng ≤ 1/300.",
        "parts_breakdown": ["Thân dẫn hướng nặng thép tấm", "Cáp treo / Xi-lanh thủy lực đóng mở gầu", "Cặp gầu ngoạm răng hợp kim chịu mòn", "Cảm biến đo nghiêng 2 trục trực tiếp"],
    },
    "eq_anchor_drill_jack": {
        "chapter_ref": "Chương 5, Mục 5.6.1 – 5.6.2",
        "related_sim_slug": "ch5-ground-anchors",
        "key_specs": "Góc nghiêng 15–35° | Khoan ống chống Ø110–150 mm | Kích căng thử 125%",
        "working_principle": "Máy khoan thủy lực xoay-đập tạo lỗ nghiêng xuyên tường chắn ra sau lăng thể trượt, lắp bó cáp ứng suất trước bơm vữa bầu neo rồi dùng kích rỗng tâm căng giữ và khóa nêm.",
        "parts_breakdown": ["Xe xích mang giá trượt điều góc 15–35°", "Đầu khoan xoay-đập kép + ống chống tạm", "Kích thủy lực rỗng tâm kéo cả bó cáp", "Khối neo + nêm côn + gối thép phân lực"],
    },
    "eq_slurry_bentonite_plant": {
        "chapter_ref": "Chương 4 (4.2.6.4) & Chương 5 (5.5.2)",
        "related_sim_slug": "ch4-bored-pile-construction",
        "key_specs": "Tỷ trọng γ = 1,05–1,20 | Độ nhớt 18–45s | Hàm lượng cát < 6% | pH 7–9",
        "working_principle": "Cung cấp dung dịch bentonite tươi tạo màng bùn giữ thành hố khoan/hào tường vây ổn định và tách lọc cát mùn trước khi tái sử dụng tuần hoàn.",
        "parts_breakdown": ["Silo bột Bentonite & máy trộn khuấy xoáy", "Hệ bồn lắng & tích trữ dung dịch", "Máy sàng rung & xyclon tách cát (Desander)", "Tuyến ống cấp & thu hồi bơm bùn"],
    },
    "eq_concrete_mixer_truck": {
        "chapter_ref": "Chương 4 (4.2.6.9) & Chương 5 (5.7.3)",
        "related_sim_slug": "ch4-bored-pile-construction",
        "key_specs": "Dung tích bồn 7–10 m³ | Bê tông cọc nhồi độ sụt 18 ± 1 cm | Thời gian đổ ≤ 4–5h",
        "working_principle": "Vận chuyển bê tông trộn sẵn bảo đảm liên tục nguồn cấp tốc độ ~0,6 m³/phút cho đổ bê tông dưới dung dịch bentonite hoặc bê tông bịt đáy.",
        "parts_breakdown": ["Khung xe tải nặng 3–4 cầu", "Bồn trộn xoắn ốc quay liên tục", "Hệ két nước rửa & mô-tơ thủy lực", "Máng xả xoay điều hướng vào phễu Tremie"],
    },
    "eq_excavator_pit": {
        "chapter_ref": "Chương 2 (2.2) & Chương 5 (5.1 – 5.2)",
        "related_sim_slug": "ch5-open-cut-slope-dewatering",
        "key_specs": "Dung tích gầu 0,8–1,6 m³ | Tầm với 8–10 m | Đào tầng 1,5–2 m dưới thanh chống",
        "working_principle": "Bốc xúc đất trong khu vực thế nền lớp đệm, đào mở mái dốc hoặc đào từng phân lớp hố móng có cừ chống và đưa ra khỏi khung vây.",
        "parts_breakdown": ["Bệ xích & bàn xoay 360°", "Cabin có khung FOPS bảo vệ an toàn", "Cần chính (Boom) + Tay đòn (Arm) thủy lực", "Gầu đào răng thép hợp kim"],
    },
    "eq_iot_sensors": {
        "chapter_ref": "Chương 6, Mục 6.4.1 – 6.4.3",
        "related_sim_slug": "ch6-iot-dms-gis-monitoring",
        "key_specs": "Inclinometer | Piezometer dây rung | Trạm Solar LoRaWAN truyền 15–30 ph/lần",
        "working_principle": "Tự động đo và gửi dữ liệu chuyển vị ngang tường vây theo chiều sâu, áp lực nước lỗ rỗng đáy hố và rung động nhà dân lên Digital Twin cảnh báo 3 cấp.",
        "parts_breakdown": ["Ống rãnh Inclinometer & đầu đo gia tốc", "Đầu đo áp lực nước lỗ rỗng Piezometer", "Lăng kính đo lún quang học tự động", "Trụ trạm LoRaWAN pin mặt trời"],
    },
    "eq_pile_qc_kit": {
        "chapter_ref": "Chương 4, Mục 4.2.7.3",
        "related_sim_slug": "ch4-bored-pile-qc-testing",
        "key_specs": "Siêu âm 2–4 kênh | PIT 0,1–20 kHz | PDA CAPWAP | Kích nén tĩnh / Osterberg",
        "working_principle": "Tập hợp các đầu dò không phá hủy kiểm tra tính toàn vẹn bê tông thân cọc (CSL, PIT) và kích/búa nặng xác định sức chịu tải cọc ngoài hiện trường (PDA, Nén tĩnh, O-cell).",
        "parts_breakdown": ["Bộ tời cáp đồng bộ & 2 đầu dò Siêu âm", "Máy ghi sóng PIT & búa gõ đỉnh cọc", "Đầu đo biến dạng lớn PDA & máy thu CAPWAP", "Kích thủy lực nén tĩnh / Hộp kích Osterberg"],
    },
    # Structures & Environments:
    "st_bored_pile": {"chapter_ref": "Chương 4, Mục 4.2", "related_sim_slug": "ch4-bored-pile-construction", "key_specs": "D = 0,6–2,0 m | L = 15–60 m | Đổ dưới bentonite / khô", "working_principle": "Cọc đường kính lớn đổ tại chỗ truyền tải nặng công trình xuống tầng sét cứng / đá gốc sâu.", "parts_breakdown": ["Đoạn ngàm đầu cọc vào đài", "Thân bê tông mác C30/37 chống phân tầng", "Mũi cọc tỳ vào tầng chịu lực tốt"]},
    "st_rebar_cage": {"chapter_ref": "Chương 4, Mục 4.2.6.7", "related_sim_slug": "ch4-bored-pile-construction", "key_specs": "Ống siêu âm D60 gắn trong | Con kê bảo vệ 5–7 cm | Đai gia cường 1,5–2 m", "working_principle": "Chịu lực uốn/nén của cọc khoan nhồi và làm khung treo 2–4 ống thăm dò siêu âm suốt chiều dài cọc.", "parts_breakdown": ["Thép chủ dọc + Đai xoắn liên tục", "Vòng đai gia cường định hình", "Con kê bê tông Ø15 cm giữ lớp bảo vệ", "Ống thép siêu âm Ø40–60 mm bịt đáy"]},
    "st_steel_casing": {"chapter_ref": "Chương 4, Mục 4.2.6.2", "related_sim_slug": "ch4-bored-pile-construction", "key_specs": "Thép dày 15–20 mm | Nhô cao ≥ 0,6 m | Sai số thẳng đứng ≤ 1%", "working_principle": "Định vị chính xác tâm cọc, chống sập lớp đất yếu mặt hố khoan và dẫn ống thoát dung dịch bentonite về bể lọc.", "parts_breakdown": ["Ống vách thép miệng hố (Casing)", "Mối tai treo giữ lồng thép", "Cửa ống thu hồi dung dịch Bentonite"]},
    "st_tremie_pipe": {"chapter_ref": "Chương 4, Mục 4.2.6.8 & 5.7.3", "related_sim_slug": "ch4-bored-pile-construction", "key_specs": "Ø25–30 cm | Nối kín ren/chốt | Luôn ngập 1–3 m trong bê tông tươi", "working_principle": "Dẫn dòng bê tông thẳng xuống đáy lỗ khoan/đáy hố ngập nước ngăn rửa trôi xi măng, khởi đầu bằng nút hãm xốp/cao su.", "parts_breakdown": ["Phễu tiếp nhận bê tông đầu trên", "Các đoạn ống thép nối kín gioăng cao su", "Nút hãm tách lớp dung dịch đầu mẻ"]},
    "st_pvd_drain": {"chapter_ref": "Chương 2, Mục 2.3.1", "related_sim_slug": "ch2-pvd-sand-drainage", "key_specs": "Rộng 100–200 mm × 4 mm | Lưới 0,8–2,0 m | Vỏ vải địa thấm lọc", "working_principle": "Tạo kênh dẫn nước dọc trục đứng rút ngắn cực mạnh chiều dài đường thấm nước lỗ rỗng trong bùn sét yếu.", "parts_breakdown": ["Lõi nhựa PP rãnh thoát nước", "Vỏ áo vải địa kỹ thuật không dệt", "Bản neo thép gập đáy cọc bấc"]},
    "st_sleeve_pipe": {"chapter_ref": "Chương 3, Mục 3.3.3 – 3.3.4", "related_sim_slug": "ch3-sleeve-pipe-sand-gravel", "key_specs": "Ống thép/nhựa Ø60–70 mm | Vòng cao su van 1 chiều 33–50 cm | Tampon kép", "working_principle": "Ống đục lỗ bọc màng cao su van 1 chiều đặt cố định trong vữa áo; khi phụt đưa tampon kép chặn trên–dưới kích mở từng tầng van từ dưới lên.", "parts_breakdown": ["Thân ống măng séc đục lỗ theo tầng", "Vòng cao su bọc ngoài đóng vai van 1 chiều", "Lớp vữa áo giòn bọc ngoài thành hố", "Bộ nút bịt kép (Tampon kép) ống cấp"]},
    "st_larsen_sheet_pile": {"chapter_ref": "Chương 5, Mục 5.3", "related_sim_slug": "ch5-larsen-sheet-pile-strut", "key_specs": "Thép hình chữ U / Z (SP-IV) | Ngàm khóa âm dương | Dài 10–18 m", "working_principle": "Tạo tường vây thép kín khít chịu uốn đất và ngăn dòng thấm ngầm vào hố móng đô thị.", "parts_breakdown": ["Bản bụng & 2 cánh thép chữ U", "Rãnh ngàm khóa khớp liên kết chống thấm"]},
    "st_pc_sheet_pile_jet": {"chapter_ref": "Chương 5, Mục 5.4", "related_sim_slug": "ch5-prestressed-concrete-sheet-pile", "key_specs": "Cừ DƯL SW350–SW700 | Mối âm dương bơm vữa | Kèm 2 ống xói nước mũi", "working_principle": "Cừ ván bê tông dự ứng lực cường độ cao có độ cứng lớn hơn cừ thép, thường hạ kết hợp xói nước áp lực cao xuyên tầng cát chặt.", "parts_breakdown": ["Thân cừ bê tông dự ứng lực đúc sẵn", "Khớp nối âm–dương trét vữa/gioăng", "Tuyến ống xói nước gắn kẹp hai bên sườn"]},
    "st_barrette_panel": {"chapter_ref": "Chương 5, Mục 5.5", "related_sim_slug": "ch5-barrette-diaphragm-wall", "key_specs": "Dày 0,6–1,2 m | Panel 2,8×25–45 m | Cừ Stop-end & Băng cản nước", "working_principle": "Đào các tấm tường BTCT đổ tại chỗ nối xen kẽ Primary–Secondary qua khớp khóa Stop-end làm tường chắn hố siêu sâu kiêm móng chịu tải trọng đứng.", "parts_breakdown": ["Tường dẫn hướng bê tông trên miệng hào", "Lồng thép Barrette gia cường 2 lớp", "Tấm/ống Stop-end tạo khớp nối kín nước"]},
    "st_ground_anchor": {"chapter_ref": "Chương 5, Mục 5.6 (Hình 5.9)", "related_sim_slug": "ch5-ground-anchors", "key_specs": "Góc 15–35° | Chiều dài 14–25 m | 3 đoạn: Đầu neo – Tự do – Bầu neo", "working_principle": "Neo kéo giữ thành tường chắn vào vùng đất đá ổn định phía sau mặt trượt giúp thông thoáng toàn bộ lòng hố móng không vướng thanh chống ngang.", "parts_breakdown": ["Đầu neo, bản đệm thép & nêm khóa tường vây", "Chiều dài tự do luồn ống HDPE trượt tự do", "Bầu neo vữa áp lực ngàm tầng đất tốt"]},
    "st_strut_bracing": {"chapter_ref": "Chương 5, Mục 5.2.3.1", "related_sim_slug": "ch5-larsen-sheet-pile-strut", "key_specs": "Dầm bo văng biên & thanh chống chữ H300–H400 | Kích kích ứng suất trước", "working_principle": "Hệ kết cấu dầm bo và thanh chống ngang/xiên góc truyền lực ngang từ tường vây hai đối diện triệt tiêu lẫn nhau.", "parts_breakdown": ["Dầm bo văng biên chạy dọc tường cừ (Waler)", "Thanh chống ngang chữ H / Ống thép (Strut)", "Bản mã góc & thanh chống xiên góc (Corner Brace)"]},
    "st_foundations": {"chapter_ref": "Chương 1, Mục 1.3.2 – 1.3.3", "related_sim_slug": "ch1-shallow-foundations-stress", "key_specs": "Móng đơn | Móng băng | Móng bè có gân | Móng đài cọc", "working_principle": "Minh họa toàn diện sự phân bổ tải trọng đứng xuống nền đất nông hay chuyển xuống tầng chịu lực sâu qua cọc.", "parts_breakdown": ["Móng đơn dưới cột đơn", "Móng băng giao thoa", "Móng bè bản dày + gân tăng cứng", "Đài cọc liên kết nhóm cọc sâu"]},
    "geo_stratified_soil": {"chapter_ref": "Chương 1, Mục 1.1 – 1.2", "related_sim_slug": "ch1-weak-vs-permeable-soil", "key_specs": "4 địa tầng chuẩn (Đắp / Bùn yếu / Cát ngậm nước / Đá-Sét cứng)", "working_principle": "Cho phép bật cắt lớp địa chất theo mặt phẳng X/Y/Z quan sát tường chắn, cọc, bấc thấm và dòng thấm sâu dưới mặt đất.", "parts_breakdown": ["Lớp 1: Đất đắp / Sét dẻo mềm bề mặt", "Lớp 2: Bùn sét yếu bão hòa độ rỗng cao", "Lớp 3: Cát hạt trung chứa nước áp lực", "Lớp 4: Sét cứng / Đá gốc chịu lực"]},
    "geo_urban_site": {"chapter_ref": "Chương 5, Mục 5.2.4", "related_sim_slug": "ch5-deep-excavation-urban", "key_specs": "Đường giao thông công vụ | Nhà lân cận nhiều tầng nhạy lún", "working_principle": "Tái hiện điều kiện ràng buộc công trường chật hẹp đô thị, giúp phân tích tầm quan trọng chống lún nứt công trình liền kề.", "parts_breakdown": ["Nhà dân nhiều tầng liền kề hố đào", "Tuyến đường công vụ tải trọng xe cộ", "Hệ rào chắn an toàn & toàn đạc quan trắc"]},
    "gr_flow_load_arrows": {"chapter_ref": "Chương 1, 3 & 5", "related_sim_slug": "ch3-rock-grouting-curtain", "key_specs": "Đường dòng thấm | Bầu ứng suất | Áp lực đẩy ngược / Trồi đáy", "working_principle": "Biểu diễn trực quan hướng tác dụng của dòng thấm, tải trọng đứng, áp lực đẩy nổi và các khu vực mất ổn định nguy hiểm.", "parts_breakdown": ["Mũi tên dòng thấm thủy lực", "Mũi tên tải trọng đứng công trình", "Cảnh báo áp lực đẩy ngược / xói ngầm"]},
}
