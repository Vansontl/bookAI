"""Extended Catalog of 22 Dedicated Construction Technique Simulations across Chapters 2-6.

Grounded strictly in the 6 chapters of 'Giáo trình Công nghệ xử lý nền móng' (TLU).
Combined with the 9 anchor simulations in seed_content_data.py -> 31 complete simulations
covering 100% of construction techniques and digital engineering workflows in the book.
"""
from __future__ import annotations

EXTENDED_SIMULATIONS_CATALOG = [
    # =========================================================================
    # CHAPTER 2: CÔNG NGHỆ XỬ LÝ NỀN YẾU (Additional Dedicated Techniques)
    # =========================================================================
    {
        "slug": "ch2-surface-compaction",
        "title": "Chương 2 (2.1.4.1): Đầm nén bề mặt (Lu tĩnh, Lu rung, Lu chân cừu)",
        "chapter_number": 2,
        "simulation_level": 2,
        "level_badge": "Cấp 2 – Nguyên lý đầm chặt & Độ ẩm tối ưu Wopt",
        "description": "Mô phỏng đầm chặt từng lớp đất đắp bề mặt dày 20–30 cm bằng lu bánh thép rung / lu chân cừu / lu lốp, khống chế độ ẩm tối ưu Wopt và số lượt lu đạt độ chặt K ≥ 0,95.",
        "simplification_note": "Biểu diễn định tính sự giảm khe rỗng lớp đất đắp theo số lượt đầm; đường cong đầm chặt Proctor xem tại công cụ tính Cấp 2.",
        "source_ref": "Chương 2, Mục 2.1.1 – 2.1.4.1 (PDF tr. 26–33, 37)",
        "steps": [
            {"step_index": 1, "title": "Chuẩn bị mặt bằng & kiểm tra độ ẩm đất (Wopt)", "purpose": "Loại bỏ hữu cơ, bùn nhão và điều chỉnh độ ẩm đất đạt lân cận Wopt", "tasks": ["Bóc lớp hữu cơ bề mặt", "Tưới ẩm nếu đất quá khô hoặc cày phơi nếu vượt quá độ ẩm tối ưu"], "equipment_used": ["Máy ủi, xe téc nước / máy xới"], "qc_checks": ["Độ ẩm đất hiện trường sai khác ≤ ±2% so với Wopt"], "technical_notes": "Đất quá ướt khi đầm dễ gây lún bùn/trồi đẩy, không tăng được γd.", "source_ref": "Mục 2.1.4.1 & 2.1.5"},
            {"step_index": 2, "title": "Rải đất thành lớp mỏng 20–30 cm & đầm sơ bộ", "purpose": "Đảm bảo chiều sâu tác dụng của lu truyền xuống hết chiều dày lớp đất", "tasks": ["San gạt bằng máy ủi/san thành lớp dày đều 25–30 cm", "Đi 2 lượt lu không rung định hình"], "equipment_used": ["Máy ủi, lu bánh thép tĩnh/chân cừu"], "qc_checks": ["Chiều dày lớp rải rời trước đầm"], "technical_notes": "Đất dính ưu tiên lu chân cừu/vấu vẹt; đất rời ưu tiên lu rung.", "source_ref": "Mục 2.1.4.1"},
            {"step_index": 3, "title": "Đầm rung chính thức theo dải chồng mép", "purpose": "Sắp xếp chặt hạt đất đẩy bớt khí rỗng tăng dung trọng khô γd", "tasks": ["Lu chạy tốc độ đều 2–4 km/h theo vệt chồng mí 20–30 cm từ biên vào tim", "Hoàn thiện 6–8 lượt đầm"], "equipment_used": ["Lu rung 10–14 tấn"], "qc_checks": ["Số lượt lu đầm thử", "Tần số rung & biên độ rung"], "technical_notes": "Không quay đầu xe đột ngột ngay trên lớp đất đang đầm.", "source_ref": "Mục 2.1.5"},
            {"step_index": 4, "title": "Nghiệm thu độ chặt hiện trường K = γd / γdmax", "purpose": "Xác nhận tầng đất đạt độ chặt K thiết kế trước khi rải lớp tiếp theo", "tasks": ["Thí nghiệm dao vòng / phễu rót cát / xuyên côn động tại các điểm lưới"], "equipment_used": ["Bộ dao vòng, phễu rót cát, SPT"], "qc_checks": ["Độ chặt K ≥ 0,95 (nền công trình)"], "technical_notes": "Nếu không đạt K phải cày xới điều chỉnh ẩm và đầm lại.", "source_ref": "Mục 2.1.1.2"},
        ],
        "parameters": [
            {"name": "roller_passes", "label": "Số lượt lu rung", "unit": "lượt", "min": 1, "max": 10, "default": 6},
            {"name": "moisture_ratio", "label": "Tỷ lệ độ ẩm W / Wopt", "unit": "-", "min": 0.7, "max": 1.3, "default": 1.0},
        ],
    },
    {
        "slug": "ch2-dynamic-compaction",
        "title": "Chương 2 (2.1.4.2): Đầm nện sâu (Heavy Dynamic Compaction)",
        "chapter_number": 2,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Tạ nặng thả rơi 10–25 m & Sóng xung kích",
        "description": "Cần trục bánh xích chuyên dụng nâng quả tạ thép nặng 10–40 tấn lên độ cao 10–25 m thả rơi tự do theo lưới điểm chính–phụ, nén chặt đất rời bão hòa/đất đắp chiều sâu tới 5–20 m.",
        "simplification_note": "Sóng ứng suất hình cầu/torus dưới hố đầm minh họa định tính chiều sâu ảnh hưởng H ≈ α·√(W·h).",
        "source_ref": "Chương 2, Mục 2.1.4.2 (PDF tr. 33–38)",
        "steps": [
            {"step_index": 1, "title": "Rải lớp đệm cát sỏi làm việc & định vị lưới điểm đợt 1", "purpose": "Tạo mặt bằng chịu tải cho cẩu nặng và thoát áp lực nước lỗ rỗng thặng dư", "tasks": ["Rải tầng đệm hạt thô dày 0,5–1,0 m nếu nền yếu mặt", "Định vị lưới hố đầm chính khoảng cách 5–10 m"], "equipment_used": ["Máy toàn đạc, máy ủi"], "qc_checks": ["Khoảng cách an toàn tới nhà lân cận"], "technical_notes": "Đo chấn động đất nền trước nếu gần khu dân cư.", "source_ref": "Mục 2.1.4.2"},
            {"step_index": 2, "title": "Nâng quả tạ thép nặng 10–40 tấn & thả rơi tự do đợt 1", "purpose": "Truyền năng lượng xung kích W·H phá vỡ cấu trúc rỗng rời rạc sâu bên dưới", "tasks": ["Nâng tạ bằng cơ cấu móc nhả tự do lên cao 10–25 m", "Thả rơi 5–12 nhát tại mỗi hố tới khi độ lún hố đầm giữa 2 nhát cuối đạt giới hạn"], "equipment_used": ["Cần trục bánh xích hạng nặng, quả tạ thép bát giác"], "qc_checks": ["Độ lún tích lũy mỗi hố", "Độ trồi đất quanh miệng hố < 10%"], "technical_notes": "Khi nước lỗ rỗng dâng cao không giảm lún được nữa phải chuyển sang điểm khác chờ tiêu tán áp lực.", "source_ref": "Mục 2.1.4.2"},
            {"step_index": 3, "title": "San lấp hố đầm, nghỉ chờ tiêu tán áp lực & nện đợt xen kẽ", "purpose": "Nén chặt đồng đều cả vùng đất giữa các điểm lưới chính", "tasks": ["San phẳng hố đầm đợt 1, chờ 1–4 tuần tiêu tán áp lực lỗ rỗng", "Thực hiện nện đợt 2–3 tại tim ô vuông"], "equipment_used": ["Máy ủi, đầu đo áp lực lỗ rỗng"], "qc_checks": ["Thời gian tiêu tán áp lực nước lỗ rỗng > 80%"], "technical_notes": "Không dùng cho đất bùn sét quá dẻo thấm kém.", "source_ref": "Mục 2.1.4.2"},
            {"step_index": 4, "title": "Đầm là bề mặt năng lượng thấp & kiểm tra SPT/CPT sau xử lý", "purpose": "Làm chặt tầng 1,5 m bề mặt bị xáo động sau các đợt nện sâu", "tasks": ["Thả tạ cao 3–5 m sát nhau kín mặt bằng (đầm là)", "Lu rung phẳng và thử xuyên SPT/CPT đối chứng"], "equipment_used": ["Cẩu thả tạ là, lu rung, máy SPT"], "qc_checks": ["Giá trị N_SPT tăng rõ rệt tới chiều sâu thiết kế"], "technical_notes": "Xác nhận độ lún đồng đều trên toàn ô nền.", "source_ref": "Mục 2.1.4.2"},
        ],
        "parameters": [
            {"name": "drop_height_m", "label": "Chiều cao thả tạ h", "unit": "m", "min": 6, "max": 25, "default": 16},
            {"name": "tamper_weight_t", "label": "Khối lượng quả tạ M", "unit": "tấn", "min": 8, "max": 40, "default": 15},
        ],
    },
    {
        "slug": "ch2-vibro-compaction",
        "title": "Chương 2 (2.1.4.3): Đầm chấn động sâu (Vibro-Compaction / Vibroflotation)",
        "chapter_number": 2,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Đầu rung thủy lực & Tia nước xói lèn cát",
        "description": "Hạ đầu đầm rung (Vibroflot) có khối lệch tâm quay ngang kết hợp tia nước/khí áp lực cao làm hóa lỏng cục bộ và tái sắp xếp chặt hạt cát rời bão hòa tới chiều sâu 10–20 m.",
        "simplification_note": "Minh họa hình phễu sụt cát bề mặt và bán kính vùng nén chặt quanh mũi đầm chấn động.",
        "source_ref": "Chương 2, Mục 2.1.4.3 (PDF tr. 34–38)",
        "steps": [
            {"step_index": 1, "title": "Định vị & hạ đầu rung Vibroflot kết hợp tia nước mũi", "purpose": "Xuyên nhanh xuống tầng cát rời cần xử lý nhờ hóa lỏng cục bộ quanh đầu rung", "tasks": ["Cẩu treo đầu rung đúng tim lưới tam giác", "Bơm tia nước mũi 0,4–0,8 MPa kết hợp rung ngang hạ xuống đáy thiết kế"], "equipment_used": ["Cần trục bánh xích, đầu rung Vibroflot 120–180 kW, bơm nước cao áp"], "qc_checks": ["Tốc độ hạ mũi rung", "Cường độ dòng điện mô-tơ rung"], "technical_notes": "Tia nước giúp phá ma sát thành và đưa đầu rung đi thẳng đứng.", "source_ref": "Mục 2.1.4.3"},
            {"step_index": 2, "title": "Giữ rung tại đáy & chuyển sang tia nước biên (hoặc khí nén)", "purpose": "Khởi tạo vùng hạt cát tái sắp xếp chặt từ đáy hố rung lên", "tasks": ["Giảm lưu lượng tia mũi, giữ rung 30–60 giây tại đáy đến khi dòng điện Ampe kế tăng đạt ngưỡng chặt"], "equipment_used": ["Ampe kế theo dõi lực cản đất, bộ điều áp nước/khí"], "qc_checks": ["Dòng điện làm việc đạt định mức thiết kế"], "technical_notes": "Cát hạt sạch chứa < 12–15% hạt mịn đạt hiệu quả cao nhất.", "source_ref": "Mục 2.1.4.3"},
            {"step_index": 3, "title": "Lèn bù cát/sỏi & kéo rút đầu rung từng phân đoạn 0,5 m", "purpose": "Bù phần thể tích đất cát giảm rỗng và tạo cột cát nén chặt tới mặt đất", "tasks": ["Đổ bổ sung cát sạch vào miệng phễu hố", "Rút nâng đầu rung từng nấc 0,3–0,5 m theo nhịp Ampe kế tăng đủ tải"], "equipment_used": ["Máy xúc lật cấp cát, đầu rung"], "qc_checks": ["Lượng cát bù tiêu hao từng mét dài", "Biểu đồ Ampe–chiều sâu"], "technical_notes": "Nâng quá nhanh sẽ bỏ sót lớp cát chưa chặt.", "source_ref": "Mục 2.1.4.3"},
            {"step_index": 4, "title": "Lu là lớp mặt 1,0 m & thí nghiệm CPT/SPT nghiệm thu", "purpose": "Đầm chặt lại tầng cát mặt bị xáo trộn bởi nước tràn", "tasks": ["San phẳng, dùng lu rung đầm chặt bề mặt", "Khoan CPT/SPT giữa tâm lưới các điểm rung"], "equipment_used": ["Lu rung 12 tấn, xe CPT"], "qc_checks": ["Độ chặt tương đối Dr ≥ 75–80%"], "technical_notes": "Thu gom lắng lọc nước xói tránh bùn tràn ra ngoài.", "source_ref": "Mục 2.1.4.3"},
        ],
        "parameters": [
            {"name": "grid_spacing_m", "label": "Khoảng cách lưới điểm rung", "unit": "m", "min": 1.5, "max": 3.5, "default": 2.2},
            {"name": "depth_m", "label": "Chiều sâu đầm rung", "unit": "m", "min": 5, "max": 18, "default": 12},
        ],
    },
    {
        "slug": "ch2-soil-replacement-cushion",
        "title": "Chương 2 (2.2): Thay thế nền bằng Lớp đệm Cát/Đá dăm & Vải địa kỹ thuật",
        "chapter_number": 2,
        "simulation_level": 2,
        "level_badge": "Cấp 2 – Đào thay nền + Vải địa + Đệm cát đầm chặt",
        "description": "Minh họa biện pháp thế nền nông (hố đào thay tầng đất yếu 1–5 m): đào bóc đất yếu toàn phần/một phần, trải vải địa kỹ thuật chống lẫn bùn, đắp & lu rung từng lớp đệm cát/cấp phối đá dăm phân bố ứng suất dưới đáy móng.",
        "simplification_note": "Góc phân bố ứng suất qua lớp đệm hiển thị sơ đồ truyền tải ~30–45° theo giáo trình; kết hợp tính kiểm tra độ dày lớp đệm.",
        "source_ref": "Chương 2, Mục 2.2 (PDF tr. 39–46)",
        "steps": [
            {"step_index": 1, "title": "Đào bóc tầng đất yếu tới cao trình đáy đệm", "purpose": "Loại bỏ hoàn toàn hoặc một phần tầng đất yếu chịu tải kém sát đáy móng", "tasks": ["Đào mở mái taluy an toàn và bơm thoát nước đáy hố", "San phẳng đáy hố đào đúng cao độ"], "equipment_used": ["Máy đào gầu nghịch, máy bơm hố móng"], "qc_checks": ["Cao độ và độ phẳng đáy hố đào", "Không đọng bùn nhão"], "technical_notes": "Giữ đáy hố không bị sũng nước trước khi rải vải/đệm.", "source_ref": "Mục 2.2.7"},
            {"step_index": 2, "title": "Trải vải địa kỹ thuật phân cách & neo mép", "purpose": "Ngăn đất bùn yếu bên dưới trồi lẫn vào hạt cát/đá dăm lớp đệm và tăng gia cường kéo", "tasks": ["Trải phẳng vải địa chồng mép tối thiểu 30–50 cm hoặc may nối", "Gấp mép vải vén lên hai thành hố đào"], "equipment_used": ["Cuộn vải địa kỹ thuật PP/PET cường độ cao"], "qc_checks": ["Mối nối vải", "Không rách thủng"], "technical_notes": "Không để bánh xích chạy trực tiếp trên vải khi chưa có lớp cát phủ ≥ 30 cm.", "source_ref": "Mục 2.2.5.5"},
            {"step_index": 3, "title": "Đắp và đầm chặt từng lớp đệm cát / cấp phối đá dăm (25–30 cm)", "purpose": "Tạo tầng đệm cứng hơn phân tán ứng suất đáy móng giảm áp lực xuống lớp yếu bên dưới", "tasks": ["Rải từng lớp cát hạt trung/thô hoặc đá dăm 25–30 cm", "Tưới nước bão hòa ẩm và lu rung / đầm cóc đạt K ≥ 0,95"], "equipment_used": ["Máy ủi, lu rung / đầm bàn, xe cấp nước"], "qc_checks": ["Độ dày mỗi lớp ≤ 30 cm", "Độ chặt K từng lớp"], "technical_notes": "Có thể kết hợp trộn xi măng/vôi (2.2.5.6) nếu tăng môđun biến dạng.", "source_ref": "Mục 2.2.5–2.2.7"},
            {"step_index": 4, "title": "Nghiệm thu lớp đệm & thi công bê tông lót móng", "purpose": "Xác nhận sức chịu tải quy ước R_đệm đủ đặt móng nông", "tasks": ["Kiểm tra E0/K bằng tấm nén tĩnh hoặc dao vòng", "Đổ bê tông lót M100 đặt móng nông lên lớp đệm"], "equipment_used": ["Thiết bị nén tĩnh tấm phẳng, bê tông lót"], "qc_checks": ["Hệ số đầm chặt K", "Kích thước bề rộng đệm vượt mép móng ≥ c"], "technical_notes": "Chiều rộng đệm phải vượt mép đáy móng theo góc truyền ứng suất.", "source_ref": "Mục 2.2.6"},
        ],
        "parameters": [
            {"name": "cushion_thick_m", "label": "Chiều dày lớp đệm hc", "unit": "m", "min": 0.8, "max": 4.0, "default": 2.0},
            {"name": "use_geotextile", "label": "Có lớp vải địa phân cách (0/1)", "unit": "-", "min": 0, "max": 1, "default": 1},
        ],
    },
    {
        "slug": "ch2-vacuum-consolidation",
        "title": "Chương 2 (2.3.2): Cố kết Chân không (Vacuum Consolidation + Màng kín khí)",
        "chapter_number": 2,
        "simulation_level": 2,
        "level_badge": "Cấp 2 – Bơm hút áp lực âm 70–85 kPa không gây trượt ngang",
        "description": "Trực quan hệ thống cố kết chân không khép kín gồm lưới bấc thấm PVD, hệ ống lọc ngang đục lỗ, rãnh tường sét/bentonite khóa kín khí xung quanh bãi, màng HDPE/PVC nhiều lớp và trạm bơm hút chân không tạo chênh áp âm ép co ngót nền đất yếu hướng tâm.",
        "simplification_note": "Độ võng màng kín khí tỷ lệ định tính với áp suất chân không (kPa); mô phỏng cơ chế nén đẳng hướng giúp đất co vào tâm không bị trồi biên.",
        "source_ref": "Chương 2, Mục 2.3.2 (PDF tr. 58–71)",
        "steps": [
            {"step_index": 1, "title": "Trải đệm cát, cắm bấc thấm PVD & đặt ống thu ngang đục lỗ", "purpose": "Tạo mạng đường dẫn thu nước liên thông giữa bấc đứng và các tuyến ống lọc nằm ngang", "tasks": ["Rải đệm cát sạch 40–50 cm", "Cắm lưới bấc thấm PVD", "Đào rãnh nông trải ống lọc PVC gợn sóng bọc vải địa nối chữ T vào đầu bấc"], "equipment_used": ["Máy cắm bấc mandrel, ống thu nước đục lỗ PVC Ø60–90 mm"], "qc_checks": ["Liên kết đầu bấc–ống ngang kín chắc", "Độ dốc thủy lực ống"], "technical_notes": "Đắp phủ lớp cát mịn bảo vệ ống trước khi trải màng.", "source_ref": "Mục 2.3.2.5"},
            {"step_index": 2, "title": "Đào rãnh khóa biên ngập bùn & phủ vải địa đệm + màng kín khí HDPE/PVC", "purpose": "Cách ly hoàn toàn bãi xử lý với áp suất khí quyển và rò rỉ nước ngầm ngang", "tasks": ["Đào rãnh neo xung quanh bãi sâu cắt qua lớp thấm mặt đổ bùn bentonite", "Trải 2 lớp vải bảo vệ và hàn kép 2–3 lớp màng kín khí PVC/HDPE ngàm mép vào rãnh bùn"], "equipment_used": ["Máy đào rãnh, máy hàn kép nhiệt màng HDPE, đồng hồ đo chân không"], "qc_checks": ["Kiểm tra kín mối hàn màng bằng áp suất khí", "Mực nước bịt rãnh biên"], "technical_notes": "Rò rỉ màng khiến áp lực chân không không đạt được 70–80 kPa.", "source_ref": "Mục 2.3.2.6"},
            {"step_index": 3, "title": "Khởi động trạm bơm chân không tạo áp suất âm 70–85 kPa", "purpose": "Giảm áp lực nước lỗ rỗng âm nhanh chóng làm tăng ứng suất hiệu quả đẳng hướng", "tasks": ["Lắp nối ống hút tới cụm bơm chân không vòng nước có bình tách khí–nước", "Hút thử rò rỉ 7 ngày đạt ≥ 75–80 kPa ổn định dưới màng"], "equipment_used": ["Trạm bơm chân không vòng nước 10–15 kW/1000m², cảm biến piezometer"], "qc_checks": ["Áp lực chân không đạt ≥ 70–80 kPa liên tục", "Chuyển vị ngang co VÀO tâm bãi"], "technical_notes": "Do tạo ứng suất đẳng hướng nên có thể tăng tải nhanh hơn đắp đất thông thường mà không lo trượt trồi biên.", "source_ref": "Mục 2.3.2.1 & 2.3.2.6"},
            {"step_index": 4, "title": "Quan trắc độ cố kết & kết hợp đắp thêm đất nhẹ nếu cần", "purpose": "Đạt độ lún cố kết mục tiêu U ≥ 85–90% trước khi cắt bơm", "tasks": ["Theo dõi lún bề mặt (≤ 1–2 mm/ngày trong 10 ngày cuối)", "Đo lún sâu & áp lực lỗ rỗng âm"], "equipment_used": ["Bàn đo lún, ống inclinometer, áp kế chân không"], "qc_checks": ["Tỷ lệ cố kết thực tế (phương pháp Asaoka) đạt thiết kế"], "technical_notes": "Ngừng bơm kiểm tra hồi đàn hồi trước khi nghiệm thu.", "source_ref": "Mục 2.3.2.6"},
        ],
        "parameters": [
            {"name": "vacuum_kpa", "label": "Áp suất chân không dưới màng", "unit": "kPa", "min": 20, "max": 85, "default": 78},
            {"name": "pvd_spacing_m", "label": "Khoảng cách bấc PVD", "unit": "m", "min": 0.8, "max": 1.4, "default": 1.0},
        ],
    },
    {
        "slug": "ch2-sand-piles",
        "title": "Chương 2 (2.4): Thi công xử lý nền bằng Cọc cát đầm chặt (Sand Piles)",
        "chapter_number": 2,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Ống vách mũi kín, Nhồi cát từng mẻ & Rút ống đầm chặt",
        "description": "Minh họa thi công cọc cát đường kính 30–80 cm: hạ ống vách thép có van mũi/nút cát tới đáy tầng đất yếu, cấp cát hạt trung–thô sạch vào ống, vừa rung/đầm chày vừa rút ống lên tạo trụ cát đầm chặt vừa gia cố tải vừa dẫn thoát nước.",
        "simplification_note": "Minh họa quy trình nhồi cát & mở van mũi đáy ống vách theo Hình 2.21–2.26 giáo trình.",
        "source_ref": "Chương 2, Mục 2.4 (PDF tr. 72–80)",
        "steps": [
            {"step_index": 1, "title": "Định vị lưới cọc & kiểm tra vật liệu cát hạt trung–thô", "purpose": "Bố trí lưới tam giác/vuông đúng tỷ lệ thay thế diện tích Ac/At", "tasks": ["Sàng rửa thử nghiệm cát sạch (hạt 0,2–2,0 mm, hàm lượng bùn sét < 3%)", "Đóng cọc tre/mốc đánh dấu tim cọc"], "equipment_used": ["Bộ sàng hạt cát, thước dây định vị"], "qc_checks": ["Tạp chất hữu cơ = 0", "Độ đồng đều hạt cát"], "technical_notes": "Cát lẫn sét mịn sẽ mất tác dụng dẫn thoát nước nhanh.", "source_ref": "Mục 2.4.4 & 2.4.5"},
            {"step_index": 2, "title": "Hạ ống vách thép đường kính 30–80 cm tới đáy tầng yếu", "purpose": "Tạo khuôn giữ vách xuyên đất yếu mà không làm sập bùn vào lòng ống", "tasks": ["Đóng nắp/van mũi kín đáy ống vách (hoặc nút sỏi nén chặt)", "Đóng/rung ống vách thẳng đứng tới độ sâu thiết kế"], "equipment_used": ["Máy đóng/rung hạ ống vách gắn gầu cấp cát"], "qc_checks": ["Độ sâu mũi ống", "Độ nghiêng ống vách ≤ 1,5%"], "technical_notes": "Đóng tuần tự từ ngoài vào trong hoặc đối xứng để nén chặt đều đất rời.", "source_ref": "Mục 2.4.6.3"},
            {"step_index": 3, "title": "Nhồi từng mẻ cát bão hòa & đầm rung vừa rút dần ống vách", "purpose": "Bung mở van mũi, ép cát nở ngang chèn chặt thành vách tạo trụ cát đặc", "tasks": ["Đổ cát + nước vào phễu đỉnh ống vách từng đợt 1,0–1,5 m", "Rút ống vách lên ~0,5–0,8 m rồi hạ dập đầm rung ép cát chặt ngang"], "equipment_used": ["Phễu cấp cát, đầu rung / quả đầm trong ống"], "qc_checks": ["Hệ số nhồi cát thực tế (thường > 1,15–1,3 lần thể tích lý thuyết)", "Tốc độ rút ống"], "technical_notes": "Không rút ống vượt quá mặt cát bên trong tránh đất sập thắt cổ chai cọc.", "source_ref": "Mục 2.4.6.4–2.4.6.5"},
            {"step_index": 4, "title": "Rải lớp đệm cát mặt & nghiệm thu SPT / Thử tải cọc cát", "purpose": "Kết nối đầu cọc cát với đệm thoát nước ngang và kiểm tra cường độ nền hỗn hợp", "tasks": ["San lu lớp đệm cát dày 30–50 cm phủ đỉnh các cọc cát", "Khoan SPT giữa các cọc và giữa tim cọc cát đối chứng"], "equipment_used": ["Lu rung, máy thí nghiệm xuyên SPT"], "qc_checks": ["Hệ số rỗng nền giảm, sức chịu tải tăng đúng dự kiến"], "technical_notes": "Có thể kết hợp đắp gia tải sau thi công cọc cát.", "source_ref": "Mục 2.4.7"},
        ],
        "parameters": [
            {"name": "pile_diam_cm", "label": "Đường kính cọc cát", "unit": "cm", "min": 30, "max": 80, "default": 50},
            {"name": "spacing_m", "label": "Khoảng cách giữa các tim cọc", "unit": "m", "min": 1.0, "max": 2.5, "default": 1.6},
        ],
    },
    {
        "slug": "ch2-bamboo-melaleuca-piles",
        "title": "Chương 2 (2.5): Thi công xử lý nền bằng Cọc tre, Cọc gỗ & Cọc tràm",
        "chapter_number": 2,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Điều kiện bắt buộc ngập dưới MNN & Mật độ 16–40 cọc/m²",
        "description": "Minh họa thi công gia cố đất sét yếu bão hòa nông bằng cọc tre (2–4 m, vát nhọn đầu gốc xuống dưới) hoặc cọc tràm tươi ĐBSCL: đào hố tới dưới mực nước ngầm thấp nhất (MNN), đóng lưới cọc dày từ ngoài vào tâm, chặt phẳng đầu cọc, rải đệm cát dày 20–50 cm trước khi đổ bê tông lót.",
        "simplification_note": "Cảnh báo nổi bật mực nước ngầm: phần cọc nằm trên MNN bị khô–ẩm luân phiên sẽ mục nát sau vài năm.",
        "source_ref": "Chương 2, Mục 2.5 (PDF tr. 80–88)",
        "steps": [
            {"step_index": 1, "title": "Đào hố móng xuống thấp hơn mực nước ngầm (MNN) & chọn vật liệu", "purpose": "Đảm bảo cọc tre/tràm làm việc vĩnh viễn trong đất sét bão hòa nước không bị mục", "tasks": ["Đào hố đạt cao trình dưới MNN min (lưu ý mực kiệt mùa khô)", "Kiểm tra tre già đốt ngắn đường kính ≥ 6–8 cm hoặc tràm tươi thẳng đường kính gốc ≥ 8–10 cm, vát nhọn đầu gốc cắm xuống"], "equipment_used": ["Máy đào, bơm thoát nước tạm, thước kiểm đường kính"], "qc_checks": ["Cao trình đáy hố < MNN min", "Đất nền là đất sét bão hòa (không đóng trong cát khô)"], "technical_notes": "Cọc tre/tràm ngâm ngập nước liên tục có tuổi thọ trên 50–60 năm.", "source_ref": "Mục 2.5.1 & 2.5.3.1"},
            {"step_index": 2, "title": "Đóng lưới cọc mật độ 16–40 cọc/m² theo thứ tự từ ngoài vào trong", "purpose": "Nén chặt dần khối đất giữa các cọc hướng vào tâm móng", "tasks": ["Đóng theo vòng xoắn ốc từ chu vi đáy móng vào tâm", "Dùng búa thủ công/búa máy nhẹ kết hợp mũ chụp đầu tre tránh dập tòe mắt tre"], "equipment_used": ["Búa đóng nhẹ trên khung máy đào / búa hơi nhẹ, chụp thép bảo vệ đầu"], "qc_checks": ["Mật độ 16–25 cọc/m² (nhà nhẹ) đến 30–40 cọc/m²", "Khoảng cách 20–40 cm"], "technical_notes": "Gặp cọc bị nứt vỡ hoặc nghiêng > 5% phải nhổ bỏ đóng bù bên cạnh.", "source_ref": "Mục 2.5.3.2 & 2.5.4.2"},
            {"step_index": 3, "title": "Cắt bằng đầu cọc & rải lớp đệm cát/đá dăm 20–50 cm", "purpose": "San đều lực truyền từ đáy móng xuống từng đầu cọc tre/tràm", "tasks": ["Cưa bằng các đầu cọc nhô cao thống nhất ở cao độ cắt cọc", "Rải và đầm chặt lớp đệm cát vàng hạt trung dày 20–50 cm"], "equipment_used": ["Cưa máy, đầm cóc / bàn rung nhẹ"], "qc_checks": ["Đầu cọc không bị nứt toác", "Độ chặt lớp đệm cát"], "technical_notes": "Đầu cọc nhô vào lớp đệm cát khoảng 5–10 cm tạo ngàm.", "source_ref": "Mục 2.5.3.4 & 2.5.4.4"},
            {"step_index": 4, "title": "Đổ bê tông lót & xây dựng kết cấu móng nông phía trên", "purpose": "Khóa kín hệ nền cọc–đệm cát, tiến hành thi công móng băng hoặc móng đơn", "tasks": ["Trải bạt/đổ bê tông lót M100 dày 10 cm", "Lắp thép và đổ bê tông đài móng"], "equipment_used": ["Xe bơm bê tông, đầm dùi"], "qc_checks": ["Nghiệm thu nghiệm thử xuyên hoặc bàn nén kiểm tra"], "technical_notes": "Áp dụng cho công trình tải trọng vừa và nhẹ, chiều sâu đất yếu ≤ 3–4 m.", "source_ref": "Mục 2.5.3.5"},
        ],
        "parameters": [
            {"name": "pile_variant", "label": "Loại cọc (1: Cọc tre, 2: Cọc tràm)", "unit": "-", "min": 1, "max": 2, "default": 1},
            {"name": "density_per_m2", "label": "Mật độ đóng cọc", "unit": "cọc/m²", "min": 16, "max": 40, "default": 25},
        ],
    },
    {
        "slug": "ch2-dsm-deep-soil-mixing",
        "title": "Chương 2 (2.6.2): Cọc xi măng đất bằng Khoan trộn sâu (CDM / DSM)",
        "chapter_number": 2,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Trục đôi cánh khuấy cơ học & Không lấy đất lên",
        "description": "Mô phỏng chuyên sâu máy khoan trộn sâu trục đôi (Twin-Shaft CDM) kết nối trạm silo cân định lượng tự động và bơm vữa áp lực trung bình: hạ cần phá tơi cấu trúc bùn sét yếu, bơm vữa xi măng trộn đồng đều tại chỗ qua nhiều tầng cánh khuấy tạo trụ hoặc hàng tường cọc xi măng đất cắt nhau liên hoàn.",
        "simplification_note": "Minh họa mô hình hình học đường kính cọc trùng nhau (0,6–1,0 m) tạo tường chắn/khối gia cố CDM; không thay thế thiết kế hàm lượng xi măng thực tế.",
        "source_ref": "Chương 2, Mục 2.6.1 – 2.6.2 & 2.6.4 (PDF tr. 88–92, 97)",
        "steps": [
            {"step_index": 1, "title": "Cân định lượng trạm trộn xi măng & định vị máy khoan trục đôi", "purpose": "Chuẩn bị vữa xi măng tỷ lệ N/X 60–120% (250–350 kg XM/m³ đất) và căn đứng cần", "tasks": ["Cấp xi măng từ silo vào bồn trộn định lượng tự động", "Đưa máy khoan CDM vào đúng tim cọc, kiểm tra thẳng đứng trục"], "equipment_used": ["Silo xi măng + cân điện tử, máy bơm vữa, máy khoan trộn sâu trục đôi"], "qc_checks": ["Tỷ trọng vữa xi măng", "Độ nghiêng tháp khoan ≤ 1%"], "technical_notes": "Gắn đồng hồ lưu lượng kế theo dõi liên tục lượng xi măng/mét.", "source_ref": "Mục 2.6.2"},
            {"step_index": 2, "title": "Khoan hạ cần phá tơi cấu trúc đất kết hợp bơm mồi vữa", "purpose": "Cắt tơi đất sét/bùn tại chỗ bằng cánh dao đến cao trình đáy thiết kế (tới 20–35 m)", "tasks": ["Xoay cần hạ xuống tốc độ 0,5–1,0 m/phút kèm tia vữa mồi tránh nghẹt đầu phun"], "equipment_used": ["Trục cần khoan, cánh cắt đất xoắn"], "qc_checks": ["Áp lực mô-men xoắn khi chạm tầng đất chịu lực mũi cọc"], "technical_notes": "Đất yếu nguyên trạng được giữ lại trong hố để trộn với xi măng.", "source_ref": "Mục 2.6.2"},
            {"step_index": 3, "title": "Vừa xoay đảo chiều vừa rút nâng cần bơm phun trộn kỹ", "purpose": "Hòa quyện đồng nhất xi măng và đất yếu thành thân cọc rắn chắc khi thủy hóa", "tasks": ["Rút nâng cần đều 0,5–0,8 m/phút trong khi xoay cánh khuấy liên tục", "Bơm đủ định mức vữa trên từng đoạn 1 m, dừng phun cách mặt đất 0,5–1,0 m"], "equipment_used": ["Hệ cánh trộn ngược pha, bơm vữa piston"], "qc_checks": ["Tổng lượng xi măng/mét dài", "Vận tốc nâng rút ổn định"], "technical_notes": "Với tường cọc chống thấm, các cột giao cắt chồng nhau 15–20 cm.", "source_ref": "Mục 2.6.2"},
            {"step_index": 4, "title": "Dưỡng hộ 28 ngày, khoan lấy lõi & thử xuyên cường độ thân cọc", "purpose": "Kiểm tra tính liên tục toàn thân và cường độ nén nở hông qu ≥ yêu cầu", "tasks": ["Khoan rút lõi đường kính ≥ 75 mm lấy mẫu thí nghiệm nén sau 28 ngày", "Thí nghiệm xuyên hoặc kéo cáp kiểm tra"], "equipment_used": ["Máy khoan lõi xoay, máy nén mẫu, đầu dò kéo thân cọc"], "qc_checks": ["Tỷ lệ thu hồi lõi ≥ 80–85%", "Cường độ qu đạt chỉ tiêu thiết kế"], "technical_notes": "Đất nhiều bùn hữu cơ/axit humic cần thử cấp phối trong phòng trước.", "source_ref": "Mục 2.6.4"},
        ],
        "parameters": [
            {"name": "cement_kg_m3", "label": "Hàm lượng xi măng", "unit": "kg/m³", "min": 180, "max": 400, "default": 280},
            {"name": "overlap_walls", "label": "Kiểu bố trí (1: Cọc đơn rời, 2: Tường cắt nhau)", "unit": "-", "min": 1, "max": 2, "default": 2},
        ],
    },
    {
        "slug": "ch2-jet-grouting",
        "title": "Chương 2 (2.6.3): Cọc xi măng đất bằng Phụt vữa áp lực cao (Jet Grouting S / D / T)",
        "chapter_number": 2,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Công nghệ 1/2/3 tia (S/D/T) áp suất 200–400 atm",
        "description": "Mô phỏng máy khoan phụt áp lực cao có bộ cần đa đường ống và đầu phun (monitor): khoan dẫn tới đáy -> xoay và rút nâng dần từ dưới lên kết hợp phun tia cắt xói siêu âm 200–400 atm theo 3 công nghệ (S: đơn pha vữa; D: hai pha vữa + khí nén; T: ba pha nước + khí cắt đất rồi phụt vữa) tạo trụ soilcrete Ø 0,8–2,5 m.",
        "simplification_note": "Cho phép chuyển đổi trực tiếp giữa 3 biến thể S (1 tia), D (2 tia khí bọc), T (3 tia nước-khí-vữa) để thấy rõ sự mở rộng đường kính cọc.",
        "source_ref": "Chương 2, Mục 2.6.3 (PDF tr. 92–97)",
        "steps": [
            {"step_index": 1, "title": "Lắp đặt trạm bơm siêu cao áp (200–400 atm) & đào hố thu bùn trào", "purpose": "Chuẩn bị cụm bơm triplex, máy nén khí và hào thu hồi bùn xi măng trào lên cổ hố", "tasks": ["Bố trí máy bơm vữa cao áp 20–45 MPa và máy nén khí", "Đào rãnh thu bùn thừa quanh điểm khoan"], "equipment_used": ["Trạm trộn & bơm siêu cao áp 400 atm, máy nén khí 0,7–1,0 MPa"], "qc_checks": ["Áp lực thử van vòi phun", "Độ kín khớp xoay cấp liệu đa kênh"], "technical_notes": "Nếu nghẹt vòi phun áp suất tăng đột biến gây mất an toàn ống mềm.", "source_ref": "Mục 2.6.3.4"},
            {"step_index": 2, "title": "Khoan dẫn lỗ đường kính nhỏ tới đáy cọc thiết kế", "purpose": "Đưa đầu vòi phun (monitor) qua các lớp địa tầng cứng/chật hẹp xuống cao độ đáy", "tasks": ["Khoan xoay tuần hoàn bùn bentonite/nước tới cao trình đáy cọc", "Kiểm tra đường kính tia thông thoáng"], "equipment_used": ["Máy khoan Jet Grouting nhỏ gọn, cần khoan 1/2/3 đường ống"], "qc_checks": ["Độ thẳng đứng ≤ 1%", "Cao độ đáy lỗ khoan"], "technical_notes": "Thiết bị gọn giúp thi công ngay cả nơi tĩnh không thấp dưới gầm cầu/nhà xưởng.", "source_ref": "Mục 2.6.3.5"},
            {"step_index": 3, "title": "Phụt tia siêu cao áp cắt xói xoay nâng dần từ dưới lên (S / D / T)", "purpose": "Phá vỡ cấu trúc đất xung quanh và thay trộn thành khối soilcrete đường kính lớn", "tasks": ["Chuyển van đáy sang bép phun ngang (vận tốc tia ≥ 100 m/s)", "Xoay đều 5–20 vòng/phút đồng thời nâng cần từng nấc 2–5 cm từ dưới lên", "Quan sát bùn trào ngược liên tục lên mặt đất"], "equipment_used": ["Đầu phun Monitor (S: 1 tia; D: vữa+khí; T: nước+khí+vữa)"], "qc_checks": ["Áp lực vữa/khí/nước từng giây", "Tốc độ nâng & vòng quay", "Đo đường kính thực tế"], "technical_notes": "Phải giữ dòng bùn trào ngược thông thoát; tắc bùn trào sẽ làm phồng trồi mặt đường & móng nhà kế bên.", "source_ref": "Mục 2.6.3.3 & 2.6.3.6"},
            {"step_index": 4, "title": "Hoàn thiện cọc & khoan kiểm tra lõi / cắt mẫu đáy", "purpose": "Xác nhận đường kính vùng gia cố và cường độ soilcrete đạt yêu cầu", "tasks": ["Khoan lấy lõi xiên qua mép ngoài cọc để kiểm chứng đường kính hiệu dụng", "Nén thử mẫu thu hồi và lõi khoan sau 28 ngày"], "equipment_used": ["Máy khoan lõi xiên, thiết bị siêu âm"], "qc_checks": ["Đường kính tạo cột S (~0,7m), D (~1,3m), T (~2,0–2,5m)"], "technical_notes": "Công nghệ ba pha (T) cho đường kính lớn nhất trong đất sét chặt.", "source_ref": "Mục 2.6.3 & 2.6.4"},
        ],
        "parameters": [
            {"name": "jet_system", "label": "Số đường tia (1: Đơn pha S, 2: Hai pha D, 3: Ba pha T)", "unit": "-", "min": 1, "max": 3, "default": 2},
            {"name": "pressure_mpa", "label": "Áp lực phun tia vữa", "unit": "MPa", "min": 15, "max": 45, "default": 32},
        ],
    },

    # =========================================================================
    # CHAPTER 3: CÔNG NGHỆ XỬ LÝ NỀN THẤM (3.2, 3.3, 3.4)
    # =========================================================================
    {
        "slug": "ch3-rock-grouting-curtain",
        "title": "Chương 3 (3.2): Khoan phụt vữa màn chống thấm trong Nền đá nứt nẻ",
        "chapter_number": 3,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Phản áp, Lỗ cấp I–II–III, Phụt trên xuống / dưới lên",
        "description": "Mô phỏng khoan phụt vữa xi măng trong nền đá có hệ khe nứt dưới đập bê tông: thi công lớp bê tông phản áp ≥ 0,6 m, khoan các hàng lỗ hoa mai theo thứ tự cấp I → cấp II → cấp III, rửa khe nứt & thí nghiệm ép nước Lugeon, sau đó bơm phụt vữa 1 chiều hoặc tuần hoàn khép kín màn chống thấm kéo dài đường thấm đáy đập.",
        "simplification_note": "Minh họa hình học lấp đầy khe nứt đá và giảm véc-tơ dòng thấm qua thân màn sau khi hoàn tất phụt các cấp lỗ.",
        "source_ref": "Chương 3, Mục 3.2 (PDF tr. 101–129)",
        "steps": [
            {"step_index": 1, "title": "Đổ tầng phản áp bê tông (≥ 0,6 m) & định vị mạng lưới lỗ hoa mai", "purpose": "Tạo nắp đè trọng lực chống nứt trồi đá tầng mặt và trào vữa khi bơm áp lực cao", "tasks": ["Đổ bản phản áp bê tông M200–250 dày ≥ 0,6 m", "Bố trí tuyến lỗ khoan cấp I thưa trước, cấp II–III xen kẽ ở tim sau"], "equipment_used": ["Trạm trộn bê tông, máy toàn đạc"], "qc_checks": ["Chiều dày & cường độ phản áp", "Khoảng cách giữa các hàng/lỗ"], "technical_notes": "Luôn phụt hàng biên trước để khóa vùng phụt, sau đó mới phụt hàng tim.", "source_ref": "Mục 3.2.6.a"},
            {"step_index": 2, "title": "Khoan tạo lỗ xuyên tầng phản áp xuống phân đoạn đá nứt nẻ", "purpose": "Mở lỗ khoan đường kính Ø59–76 mm đúng chiều sâu từng đoạn phụt (3–5 m/đoạn)", "tasks": ["Khoan xoay lấy lõi xác định khe nứt, mất nước khi khoan", "Ghi log RQD từng hiệp khoan"], "equipment_used": ["Máy khoan lõi xoay KC50 / thủy lực"], "qc_checks": ["Sai lệch vị trí ≤ 10 cm", "Độ lệch góc lỗ < 1–2%"], "technical_notes": "Không dùng dung dịch bùn sét khi khoan đá chống thấm vì làm bít khe nứt cản vữa xi măng.", "source_ref": "Mục 3.2.5–3.2.6"},
            {"step_index": 3, "title": "Rửa khe nứt & Thí nghiệm ép nước Lugeon (Lu)", "purpose": "Đẩy sạch đất sét lấp khe nứt và đo độ thấm đơn vị q trước khi chọn nồng độ vữa", "tasks": ["Đặt nút bịt packer trên miệng đoạn thí nghiệm", "Rửa nước áp lực 0,8× P_phụt đến khi nước hồi trong", "Đo lưu lượng thấm Q qua 3 cấp áp lực"], "equipment_used": ["Bơm nước, đầu packer bịt lỗ, đồng hồ đo lưu lượng & áp lực"], "qc_checks": ["Chỉ số Lugeon q = Q/(L·H) làm căn cứ pha tỷ lệ N:X (8:1 xuống 0,6:1)"], "technical_notes": "Lỗ thấm ít dùng vữa loãng trước rồi đặc dần để vữa đi sâu vào khe nứt mảnh.", "source_ref": "Mục 3.2.6.e & 3.2.4"},
            {"step_index": 4, "title": "Phụt vữa từng phân đoạn (Một chiều / Tuần hoàn, Trên xuống / Dưới lên)", "purpose": "Điền đầy vữa xi măng đóng rắn vào hệ thống khe nứt đá đạt tiêu chuẩn dừng phụt", "tasks": ["Đá nứt nẻ kém ổn định phụt từ trên xuống từng đoạn; đá nguyên khối phụt từ dưới lên", "Duy trì tuần hoàn vữa cho lỗ sâu chống tắc ống", "Đạt độ chối dừng phụt trong 30 phút"], "equipment_used": ["Máy trộn tốc độ cao, máy bơm vữa áp lực P = P0 + P·Z, ống hồi lưu"], "qc_checks": ["Áp lực không vượt Pcp tránh đẩy trồi khe đá", "Nghiệm thu bằng lỗ khoan kiểm tra giữa tim 5–10%"], "technical_notes": "Nếu vữa trào lên mặt đá lân cận, giảm áp / tăng độ đặc hoặc trộn thủy tinh lỏng.", "source_ref": "Mục 3.2.3 & 3.2.7–3.2.10"},
        ],
        "parameters": [
            {"name": "grout_dir", "label": "Phương pháp (1: Từ trên xuống, 2: Từ dưới lên tuần hoàn)", "unit": "-", "min": 1, "max": 2, "default": 2},
            {"name": "stage_holes", "label": "Cấp lỗ khoan phụt (1: Cấp I, 2: Cấp I+II, 3: Khép kín Cấp III)", "unit": "-", "min": 1, "max": 3, "default": 3},
        ],
    },
    {
        "slug": "ch3-sleeve-pipe-sand-gravel",
        "title": "Chương 3 (3.3): Khoan phụt Nền cát sỏi bằng Ống măng séc & Tampon kép",
        "chapter_number": 3,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Cấu tạo Van 1 chiều Ống măng séc & Đầu Tampon kép",
        "description": "Mô phỏng cấu tạo chi tiết và trình tự thi công khoan phụt chống thấm trong nền cát sỏi rời dễ sập thành: khoan chống thành bằng vữa khoan -> hạ ống măng séc Ø60–70 mm (Tube-à-manchette có vòng cao su van 1 chiều cách 33–50 cm) -> bơm vữa áo ~7,5 kG/cm² -> hạ bộ tampon kép bịt cô lập từng đoạn 50 cm phụt phá vỡ vữa áo nén thâm nhập vào cát sỏi.",
        "simplification_note": "Hiển thị mặt cắt dọc phóng đại lỗ khoan thể hiện đồng thời lớp vữa áo mỏng, ống măng séc, vòng cao su đàn hồi và hai nút bịt của tampon kép.",
        "source_ref": "Chương 3, Mục 3.3 (PDF tr. 130–143)",
        "steps": [
            {"step_index": 1, "title": "Khoan tạo lỗ xuyên tầng cát sỏi bằng vữa khoan / ống vách", "purpose": "Giữ ổn định vách lỗ khoan trong đất cát sỏi rời rạc không bị sạt lấp", "tasks": ["Khoan xoay kết hợp bơm vữa khoan sét-bentonite giữ thành tới đáy thiết kế", "Thay dung dịch khoan loãng sạch cặn đá trước khi hạ ống"], "equipment_used": ["Máy khoan xoay thủy lực, hệ thống cấp vữa khoan"], "qc_checks": ["Độ sâu toàn lỗ", "Độ thẳng đứng hố khoan"], "technical_notes": "Độ sâu phụt phải vượt qua tầng thấm cát sỏi ngàm vào tầng ít thấm tối thiểu 1–2 m.", "source_ref": "Mục 3.3.6.1 & 3.3.8.3"},
            {"step_index": 2, "title": "Hạ ống măng séc Ø60–70 mm có van cao su 1 chiều mỗi 33–50 cm", "purpose": "Đặt ống dẫn có van đóng mở lặp lại nhiều lần tại các cao trình phụt định sẵn", "tasks": ["Lắp nối từng đoạn ống thép/PVC dày chịu áp có hàng lỗ thoát bọc cao su kín nước", "Đóng nút bịt đáy ống và thả tâm lỗ khoan"], "equipment_used": ["Ống măng séc (Tube-à-manchette) Ø60–70 mm"], "qc_checks": ["Khoảng cách các cụm van măng séc 33,3–50 cm", "Kiểm tra vòng cao su nguyên vẹn"], "technical_notes": "Vòng cao su cho vữa đi ra khi áp lực trong ống thắng áp đất + vữa áo và tự đóng ngăn cát sập ngược.", "source_ref": "Mục 3.3.3 & 3.3.8.4"},
            {"step_index": 3, "title": "Bơm đẩy vữa áo giòn lấp kín khoảng hở vành ngoài ống măng séc", "purpose": "Khóa chặt thân lỗ chống vữa phụt chạy dọc theo thành lỗ lên trên", "tasks": ["Đưa ống dẫn vào đáy ống măng séc bơm vữa xi măng-bentonite-sét R7 ≈ 7,5 kG/cm²", "Để vữa áo dâng từ đáy lên đẩy sạch dung dịch khoan ra ngoài miệng lỗ", "Rửa sạch lòng trong ống măng séc"], "equipment_used": ["Bơm vữa áo, thước đo mức"], "qc_checks": ["Cường độ vữa áo vừa đủ giòn (~7,5 kG/cm²) để nứt khi bơm áp cao"], "technical_notes": "Chờ vữa áo ninh kết sơ bộ 24–48 giờ trước khi tiến hành phụt chính.", "source_ref": "Mục 3.3.6.2 & 3.3.8.5"},
            {"step_index": 4, "title": "Hạ bộ Tampon kép phụt từng đốt từ dưới lên & phụt lặp lại khi cần", "purpose": "Cô lập chính xác từng cửa van 50 cm, phá vỡ vữa áo ép vữa xâm nhập lỗ rỗng cát sỏi", "tasks": ["Hạ bộ tampon kép có hai nút nở cao su cách nhau 50 cm tới đốt đáy", "Bơm giãn nở nút kép, phụt vữa phá vữa áo (áp suất vọt lên rồi giảm xuống thấm ổn định)", "Nâng từng bước 50 cm từ dưới lên; kiểm tra lỗ bằng đổ nước thí nghiệm"], "equipment_used": ["Đầu phụt Tampon kép, bơm vữa cao áp 2 máy (chính/dự phòng)"], "qc_checks": ["Lượng vữa tiêu hao từng đốt", "Ghi đường cong P–Q, có thể quay lại đốt yếu phụt lần 2"], "technical_notes": "Ưu điểm vượt trội của ống măng séc là có thể quay lại phụt tăng cường vào đốt bất kỳ ở lần 2–3 mà không phải khoan lại!", "source_ref": "Mục 3.3.8.6 & 3.3.10"},
        ],
        "parameters": [
            {"name": "packer_elevation", "label": "Vị trí nâng Tampon kép (Từ đáy lên mặt)", "unit": "đốt", "min": 1, "max": 6, "default": 4},
            {"name": "grout_pressure_bar", "label": "Áp lực phụt mở van & phá vữa áo", "unit": "bar", "min": 5, "max": 35, "default": 18},
        ],
    },
    {
        "slug": "ch3-bentonite-slurry-trench",
        "title": "Chương 3 (3.4): Chống thấm bằng Tường hào Bentonite (Slurry Trench)",
        "chapter_number": 3,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Gầu ngoạm đào dưới Benotnite + Tường đất/vữa chống thấm",
        "description": "Mô phỏng công nghệ đào rãnh liên tục bằng gầu ngoạm thủy lực hoặc máy đào gầu sâu giữ thành tuyệt đối bằng dung dịch sét bentonite cao hơn MNN tối thiểu 90 cm, vệ sinh khí nén đáy hào, trộn đất–bentonite (hoặc xi măng–bentonite) lấp hào trượt đều theo dốc tự nhiên tạo màn tường chống thấm liên tục qua tầng thấm sâu.",
        "simplification_note": "Minh họa rãnh hào đào liên tục không có khớp nối rời như cừ thép, phù hợp chống thấm đê/đập vùng cát pha sỏi.",
        "source_ref": "Chương 3, Mục 3.4 (PDF tr. 144–147)",
        "steps": [
            {"step_index": 1, "title": "Đắp tường dẫn hướng miệng hào & vận hành trạm trộn Bentonite", "purpose": "Định hướng chính xác tuyến hào, chống sập mép mặt và cấp dung dịch giữ thành", "tasks": ["Xây 2 tường dẫn hướng dọc tuyến hào", "Khuấy trộn bentonite cấp cho hồ chứa trương nở ≥ 24 giờ đạt tỷ trọng 1,03–1,12"], "equipment_used": ["Trạm trộn bồn thủy lực bentonite, đồng hồ cân tỷ trọng & phễu Marsh"], "qc_checks": ["Độ nhớt Marsh 32–45 giây", "Độ pH 7–10"], "technical_notes": "Mặt thoáng bentonite trong hào phải luôn duy trì cao hơn MNN ≥ 0,9–1,2 m.", "source_ref": "Mục 3.4.1"},
            {"step_index": 2, "title": "Đào hào liên tục tới tầng không thấm kết hợp bơm bù Bentonite", "purpose": "Tạo khe hào liên hoàn không bị sạt vách nhờ áp lực thủy tĩnh của dung dịch", "tasks": ["Đào liên tiếp một hướng bằng gầu ngoạm / máy đào cần dài ngàm xuống tầng sét/đá đáy ≥ 1,0 m", "Vừa múc đất lên vừa bơm dung dịch bù giữ đầy mực"], "equipment_used": ["Cần trục gắn gầu ngoạm thủy lực / máy đào cần vươn dài", "Bơm bùn tuần hoàn"], "qc_checks": ["Kiểm tra mực dung dịch liên tục", "Chiều sâu ngàm tầng cách nước"], "technical_notes": "Hướng vòi bơm bentonite tránh thổi trực tiếp làm xói lở vách hào.", "source_ref": "Mục 3.4.1"},
            {"step_index": 3, "title": "Vệ sinh làm sạch đáy hào bằng thổi rửa khí nén (Airlift)", "purpose": "Loại bỏ hoàn toàn lớp cát lắng tụ dưới đáy hào tránh tạo kẽ hở thấm tập trung", "tasks": ["Hạ ống thổi lắng hoặc đầu gầu rà đáy hào", "Lọc tách cát lẫn trong bentonite đáy trước khi lấp tường"], "equipment_used": ["Máy nén khí, bơm hút cặn lắng tuần hoàn, sàng tách cát"], "qc_checks": ["Hàm lượng cát trong dung dịch đáy < 4%", "Chiều dày cặn lắng đáy < 10 cm"], "technical_notes": "Nếu bỏ sót cặn cát dưới đáy, dòng thấm sẽ luồn dưới chân tường.", "source_ref": "Mục 3.4.2"},
            {"step_index": 4, "title": "Trộn vật liệu đất–bentonite / xi măng–bentonite & lấp hào từ một đầu", "purpose": "Đẩy nhẹ dung dịch bentonite lên trên, lấp kín hào bằng hỗn hợp chống thấm dẻo", "tasks": ["Trộn đất đắp + bentonite (+ xi măng) đạt độ sụt 10–15 cm", "Đổ lấp ban đầu qua ống tremie chạm đáy rồi ủi trượt tiến dần đẩy bentonite đi trước, đắp đất sét phủ đỉnh hào"], "equipment_used": ["Máy trộn vật liệu tường hào, ống tremie, máy ủi"], "qc_checks": ["Hệ số thấm K mẫu đúc tường ≤ 10⁻⁶ – 10⁻⁷ cm/s", "Độ sụt vật liệu lấp"], "technical_notes": "Phủ đỉnh hào bằng lớp đất sét đầm chặt giữ ẩm lâu dài.", "source_ref": "Mục 3.4.3–3.4.7"},
        ],
        "parameters": [
            {"name": "trench_width_cm", "label": "Bề rộng tường hào", "unit": "cm", "min": 40, "max": 120, "default": 80},
            {"name": "backfill_mode", "label": "Vật liệu lấp (1: Đất-Bentonite, 2: Xi măng-Bentonite)", "unit": "-", "min": 1, "max": 2, "default": 1},
        ],
    },

    # =========================================================================
    # CHAPTER 4: CÔNG NGHỆ THI CÔNG MÓNG CỌC (Solo Detailed Process Scenes)
    # =========================================================================
    {
        "slug": "ch4-driven-precast-pile",
        "title": "Chương 4 (4.1.3): Hạ cọc BTCT đúc sẵn bằng Búa đóng cọc (Diezen / Thủy lực)",
        "chapter_number": 4,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Cẩu 0,21L, Kinh vĩ 2 phương, Hàn bản mã & Độ chối",
        "description": "Mô phỏng chi tiết công nghệ đóng cọc bê tông cốt thép vuông hoặc tròn ly tâm: chế tạo & móc cẩu 2 điểm 0,21L tránh gãy nứt, dựng dẫn hướng lên giá búa, căn thẳng đứng bằng 2 máy kinh vĩ vuông góc, đóng đoạn mũi bằng búa Diezen/Thủy lực kèm đệm gỗ, hàn nối bản mã thép cách mặt đất ~50 cm và kiểm soát độ chối / chối giả tạo.",
        "simplification_note": "Minh họa rõ đệm mũ cọc, nhịp nện pittông búa Diezen và chi tiết bản mã hàn nối giữa đốt mũi C1 và đốt nối C2.",
        "source_ref": "Chương 4, Mục 4.1.2 – 4.1.3 (PDF tr. 153–168)",
        "steps": [
            {"step_index": 1, "title": "Chế tạo, vận chuyển & móc cẩu cọc tại điểm chuẩn 0,21L", "purpose": "Triệt tiêu mômen uốn cực đại, ngăn ngừa rạn nứt thân cọc trước khi hạ", "tasks": ["Kiểm tra mác bê tông (đạt 100% tuổi thiết kế), độ cong và chi tiết mặt bích thép", "Đặt 2 con kê và móc cáp cẩu đúng vị trí 0,21L (cọc 1 móc ở 0,294L)"], "equipment_used": ["Xe đầu kéo rơ-moóc, cẩu phục vụ"], "qc_checks": ["Không có vết nứt bề ngang thân cọc > 0,15 mm", "Chiều dài và tiết diện đúng bản vẽ"], "technical_notes": "Tháo ván khuôn sớm nhưng chỉ vận chuyển khi bê tông đủ cường độ cẩu lắp.", "source_ref": "Mục 4.1.2"},
            {"step_index": 2, "title": "Dựng đoạn cọc C1 vào giá búa & căn thẳng đứng bằng 2 máy kinh vĩ", "purpose": "Giữ thân cọc đồng trục với búa đóng, tránh lực xiên gây vỡ đầu cọc", "tasks": ["Đưa cọc vào ngàm mũ búa lắp đệm gỗ đàn hồi bảo vệ đầu", "Đặt 2 máy kinh vĩ hai phương vuông góc chỉnh độ nghiêng ≤ 1%"], "equipment_used": ["Giá búa đóng trên máy xích, búa Diezen/Thủy lực, 2 máy kinh vĩ"], "qc_checks": ["Sai số tim cọc ≤ 1–2 cm", "Độ nghiêng thân cọc ≤ 1/75–1/100"], "technical_notes": "Chú ý trình tự đóng từ tim ra ngoài hoặc lùi dần tránh nền đất chèn khít làm trồi cọc.", "source_ref": "Mục 4.1.3.3"},
            {"step_index": 3, "title": "Đóng hạ đốt mũi C1 & hàn nối bản mã đối xứng (cách mặt đất ~0,5 m)", "purpose": "Đưa cọc xuống sâu và nối tiếp đốt cọc C2 đồng trục liên tục", "tasks": ["Đóng nhẹ những nhát đầu dẫn hướng sau đó tăng chiều cao rơi búa", "Dừng đóng khi đầu đốt C1 còn cách mặt đất ~0,5–0,8 m", "Cẩu nối đốt C2 thẳng tâm, làm sạch bản mã và hàn đối xứng đều quanh 4 cạnh"], "equipment_used": ["Máy hàn điện, ke góc kiểm đồng trục, búa đóng"], "qc_checks": ["Kiểm tra khuyết tật đường hàn bằng siêu âm/thẩm thấu", "Chờ nguội mối hàn trước khi đóng tiếp"], "technical_notes": "Mối hàn kém chất lượng sẽ gãy gục khi búa đập tiếp hoặc cọc chịu nhổ.", "source_ref": "Mục 4.1.3.4"},
            {"step_index": 4, "title": "Đóng đạt độ chối thiết kế e & kiểm tra hiện tượng Chối giả tạo", "purpose": "Bảo đảm mũi cọc ngàm chặt vào tầng đất chịu lực đúng sức kháng thiết kế", "tasks": ["Đo độ lún cọc từng đợt 10 nhát búa cuối cùng xác định độ chối e", "Nếu chưa tới độ sâu thiết kế đã đạt độ chối: nghỉ 3–4 ngày rồi đóng kiểm tra lại xác định chối giả"], "equipment_used": ["Thước đo độ chối gắn giấy milimét, búa đóng"], "qc_checks": ["Độ chối e ≤ [e] và chiều sâu mũi đạt quy định"], "technical_notes": "Theo dõi cao trình đầu các cọc bên cạnh xem có bị trồi lên khi đóng dày không.", "source_ref": "Mục 4.1.3.5–4.1.3.7"},
        ],
        "parameters": [
            {"name": "hammer_energy", "label": "Chiều cao tung pittông búa", "unit": "m", "min": 1.0, "max": 3.0, "default": 2.2},
            {"name": "include_splice", "label": "Hiển thị mối hàn nối bản mã (0/1)", "unit": "-", "min": 0, "max": 1, "default": 1},
        ],
    },
    {
        "slug": "ch4-static-pile-pressing",
        "title": "Chương 4 (4.1.4): Hạ cọc BTCT / PHC bằng Máy ép cọc tĩnh đối trọng",
        "chapter_number": 4,
        "simulation_level": 2,
        "level_badge": "Cấp 2 – Kích thủy lực song hành không rung đô thị & P_ep",
        "description": "Mô phỏng robot/giàn máy ép cọc tĩnh chất khối đối trọng (80–300 tấn) thi công ngay cạnh công trình xây chen: sử dụng cặp kích thủy lực ôm chặt hông hoặc đè đỉnh ép êm đoạn cọc vuông BTCT / cọc tròn dự ứng lực PHC vào nền đất yếu theo đồng hồ áp lực dầu quy đổi lực ép P_ép min – P_ép max.",
        "simplification_note": "Hiển thị rõ phân bố tải trọng phản lực khối đối trọng bê tông/gang qua dầm phụ–dầm chính truyền sang 2 xy-lanh ép cọc.",
        "source_ref": "Chương 4, Mục 4.1.4 (PDF tr. 168–182)",
        "steps": [
            {"step_index": 1, "title": "Đặt dầm sàn dàn ép & xếp đối trọng P_đt ≥ 1,2 × P_ep max", "purpose": "Tạo khối phản lực ổn định chống lật máy khi lực kích ép tăng tối đa", "tasks": ["Cân chỉnh cân bằng thăng bằng thủy của dàn ép bằng kích nâng chân", "Xếp đối xứng các khối đối trọng bê tông/gang lên dầm phụ hai bên"], "equipment_used": ["Dàn máy ép thủy lực (đỉnh hoặc ôm hông), cần trục xếp tải đối trọng"], "qc_checks": ["Độ thăng bằng bệ ép ≤ 0,5%", "Tổng khối lượng đối trọng đủ ≥ 1,2–1,5× lực ép Max"], "technical_notes": "Nếu nền mặt mềm phải lót tôn dày 10–15 mm phân áp lực dưới dầm ép.", "source_ref": "Mục 4.1.4.6–4.1.4.7"},
            {"step_index": 2, "title": "Định vị đoạn cọc mũi C1 & tăng áp lực kích nhẹ giai đoạn dẫn hướng", "purpose": "Đảm bảo cọc không bị trượt lệch tim trong những mét ép đầu tiên", "tasks": ["Đưa cọc C1 vào lồng kẹp / mũi định vị tim móng", "Kiểm tra đứng thẳng theo 2 phương bằng quả dọi / máy kinh vĩ", "Ép chậm đoạn 1 m đầu với tốc độ ≤ 1 cm/s"], "equipment_used": ["Cặp kích thủy lực hành trình 1,5–2 m, bảng đồng hồ đo áp lực dầu"], "qc_checks": ["Độ lệch tim ≤ 1–2 cm", "Độ nghiêng ≤ 0,5–1%"], "technical_notes": "Ép tĩnh hoàn toàn không gây tiếng ồn hay chấn động vỡ nhà hàng xóm.", "source_ref": "Mục 4.1.4.8"},
            {"step_index": 3, "title": "Ép tuần tự từng hành trình, ghi áp lực mỗi mét & hàn nối đốt cọc C2", "purpose": "Kiểm soát diễn biến sức cản mũi/ma sát thành dọc chiều sâu cọc", "tasks": ["Ghi số đọc đồng hồ áp suất (MPa/kg/cm²) tại mỗi mét chiều sâu ép", "Nâng ngàm kẹp lắp đốt cọc C2 trùng trục C1, hàn nối liên tục 4 mặt bản mã/mặt bích cọc PHC"], "equipment_used": ["Cẩu phục vụ nạp cọc, máy hàn 3 pha, nhật ký ghi P_ep"], "qc_checks": ["Tải ép không vượt sức bền vật liệu thân cọc [P_vl]", "Độ đồng trục đốt nối ≤ 1 mm/m"], "technical_notes": "Trong khu đô thị ép dày cọc gây ép trồi đất nên phải ép các điểm khó trước và quan trắc lún nghiêng nhà kế cận.", "source_ref": "Mục 4.1.4.8–4.1.4.9"},
            {"step_index": 4, "title": "Đạt lực ép thiết kế (P_ep min ≤ P_ep ≤ P_ep max) & giữ áp 5 giây nghiệm thu", "purpose": "Xác nhận cọc đạt sức chịu tải và độ lún ổn định dưới tải tĩnh trực tiếp", "tasks": ["Khi tới chiều sâu thiết kế và lực ép đạt P_ep max (thường ≥ 2× P_tk): giữ áp lực 5–10 giây kiểm tra không tụt áp", "Dùng cọc phụ ép âm xuống cốt đầu đài nếu cốt đất tự nhiên cao hơn đáy đài"], "equipment_used": ["Cọc phụ thép ép âm, máy toàn đạc đo cao độ đỉnh cọc"], "qc_checks": ["Biểu đồ quan hệ Lực ép – Chiều sâu toàn cọc", "Thí nghiệm nén tĩnh đối chứng 1–2% số cọc"], "technical_notes": "Cọc ngàm nông đột ngột tăng P_ep max ở tầng cát kẹp cần khoan dẫn nếu chưa đủ chiều sâu.", "source_ref": "Mục 4.1.4.10"},
        ],
        "parameters": [
            {"name": "press_force_t", "label": "Áp lực kích ép tĩnh P_ep", "unit": "tấn", "min": 60, "max": 260, "default": 180},
            {"name": "pile_shape", "label": "Tiết diện (1: Cọc vuông BTCT, 2: Cọc tròn PHC)", "unit": "-", "min": 1, "max": 2, "default": 2},
        ],
    },
    {
        "slug": "ch4-vibratory-pile-driving",
        "title": "Chương 4 (4.1.5): Hạ cọc bằng Búa rung cao tần (Vibratory Pile Driver)",
        "chapter_number": 4,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Dao động lệch tâm triệt tiêu ma sát thành đất cát",
        "description": "Mô phỏng cần trục bánh xích hoặc máy đào chuyên dụng treo búa rung thủy lực/điện ngàm kẹp trực tiếp đầu cọc BTCT / cọc thép / cọc ống: cặp búa lệch tâm quay ngược chiều phát ra lực rung dọc trục 1.000–2.400 nhịp/phút làm giảm đột ngột lực ma sát thành đất rời (cát, cát pha bão hòa), đẩy cọc trôi nhanh xuống cao độ thiết kế.",
        "simplification_note": "Biểu diễn trực quan rung động vi biên theo phương đứng quanh mũi & thân cọc trong tầng cát rời bão hòa.",
        "source_ref": "Chương 4, Mục 4.1.5 (PDF tr. 182 & 211–215)",
        "steps": [
            {"step_index": 1, "title": "Kiểm tra ngàm kẹp thủy lực búa rung & định vị cọc tại tim", "purpose": "Kẹp cứng đầu cọc tránh trượt dập đầu hoặc tuột cọc khi búa rung tần số cao", "tasks": ["Mở má kẹp răng thủy lực ôm sát đầu cọc hoặc mặt bích đầu cọc thép", "Treo cân bằng búa rung thẳng hàng trục cọc qua lò xo giảm chấn cần cẩu"], "equipment_used": ["Búa rung điện/thủy lực tần số cao, trạm nguồn thủy lực Powerpack, cần trục xích"], "qc_checks": ["Áp suất giữ má kẹp thủy lực", "Trọng lượng tổ hợp búa–cọc < tải an toàn cần trục"], "technical_notes": "Không rung cọc trong khu có nhà cổ dễ lún cát bão hòa do hóa lỏng rung.", "source_ref": "Mục 4.1.5"},
            {"step_index": 2, "title": "Bật chế độ khởi động mềm qua tần số cộng hưởng & rung hạ cọc", "purpose": "Triệt tiêu ma sát dính bám dọc thân cọc bằng dao động dọc trục tần số cao", "tasks": ["Cho cặp trục lệch tâm quay đạt tần số định mức làm giảm ma sát thành xuống 10–30%", "Hạ dần cáp cẩu để cọc tụt nhanh qua tầng cát rời bão hòa"], "equipment_used": ["Đồng hồ tần số rung / biên độ rung, ống xói hỗ trợ nếu gặp lớp cát rất chặt"], "qc_checks": ["Vận tốc tụt của cọc (m/phút)", "Độ thẳng đứng theo 2 phương"], "technical_notes": "Búa rung cao tần ít truyền chấn động đất xung quanh hơn búa rung tần thấp.", "source_ref": "Mục 4.1.5"},
            {"step_index": 3, "title": "Đóng chốt / rung đạt cao độ cuối hoặc kết hợp búa đóng chốt đáy", "purpose": "Khôi phục chặt lại nền cát xung quanh mũi cọc đảm bảo sức kháng mũi thiết kế", "tasks": ["Khi cọc gần tới độ sâu thiết kế trong tầng đất tốt: giảm tốc độ hạ, kiểm soát biên độ cuối hoặc dùng búa đóng nhẹ 10 nhát cuối chốt độ chối"], "equipment_used": ["Máy toàn đạc đo độ tụt cuối trong 1 phút rung"], "qc_checks": ["Độ lún trung bình trong phút cuối ≤ giới hạn", "Cao độ đầu cọc"], "technical_notes": "Thử nghiệm động PDA hoặc nén tĩnh kiểm chứng lại sức chịu tải cho cọc hạ bằng phương pháp rung.", "source_ref": "Mục 4.1.5"},
        ],
        "parameters": [
            {"name": "vibro_freq_hz", "label": "Tần số dao động búa rung", "unit": "Hz", "min": 18, "max": 45, "default": 32},
            {"name": "soil_resistance", "label": "Mức độ chặt tầng cát", "unit": "%", "min": 20, "max": 90, "default": 55},
        ],
    },
    {
        "slug": "ch4-steel-pile-construction",
        "title": "Chương 4 (4.3): Thi công Cọc thép hình H & Cọc ống thép (Steel Piles)",
        "chapter_number": 4,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Chống uốn ngang lớn, Mũi tăng cứng & Chống ăn mòn",
        "description": "Mô phỏng thi công cọc ống thép đường kính lớn (Ø 600–1.500 mm) và cọc thép hình H (H350–H400) cho công trình cầu cảng, thủy lợi và kết cấu chịu tải nặng/lực ngang lớn: sơn phủ epoxy chống ăn mòn vùng ngập thủy triều, hàn nối ống bằng bản đệm lót trong (backing ring), hạ cọc qua tầng đất cứng bằng búa đóng/búa rung và nhồi bê tông bịt đầu liên kết vào đài.",
        "simplification_note": "Minh họa song song cọc ống thép mũi hở/bịt vát và cọc thép chữ H xuyên vào tầng cát cuội/đá phong hóa chịu tải mũi cao.",
        "source_ref": "Chương 4, Mục 4.3 (PDF tr. 211–215)",
        "steps": [
            {"step_index": 1, "title": "Gia công mũi tăng cứng, hàn vòng nối & sơn phủ chống ăn mòn", "purpose": "Bảo vệ đầu mũi không bị móp méo khi xuyên tầng sỏi sạn và tăng tuổi thọ vùng dao động nước", "tasks": ["Hàn đai thép tăng dày đầu mũi cọc ống / mũi nhọn chữ H", "Sơn phủ epoxy kẽm hoặc gắn anốt hy sinh bảo vệ vùng mực nước thay đổi (-2m đến +2m)"], "equipment_used": ["Máy hàn tự động hồ quang chìm, máy siêu âm kiểm đường hàn"], "qc_checks": ["Độ dày lớp sơn bảo vệ ≥ 300–400 μm", "Kiểm tra đường hàn nối 100% không khuyết tật"], "technical_notes": "Cọc thép có khả năng chịu tải trọng uốn/nhổ và va đập vận chuyển vượt trội cọc BTCT.", "source_ref": "Mục 4.3.2 & 4.3.4"},
            {"step_index": 2, "title": "Dựng khung dẫn hướng định vị cọc thép trên mặt bằng / cầu tạm", "purpose": "Cố định vị trí chính xác và bảo đảm hướng thẳng đứng hoặc cọc xiên theo thiết kế cầu cảng", "tasks": ["Đặt khung dẫn hướng thép 2 tầng giữ cọc đúng tim", "Cẩu cọc thép lắp vào đầu búa đóng Diezen/Thủy lực hoặc ngàm kẹp búa rung"], "equipment_used": ["Khung dẫn hướng thép, cẩu xích 80–150T, máy toàn đạc"], "qc_checks": ["Độ lệch vị trí tim cọc ≤ 50–75 mm (cảng)", "Độ nghiêng thân cọc ≤ 1%"], "technical_notes": "Sử dụng ống đệm đầu cọc vừa khớp tránh dập bẹp thành ống thép.", "source_ref": "Mục 4.3.4–4.3.5"},
            {"step_index": 3, "title": "Hạ cọc xuyên tầng đất cứng, nối ống tại chỗ & đạt độ sâu chối", "purpose": "Đưa mũi cọc thép ngàm sâu vào lớp cát cuội sỏi hoặc tầng đá chịu lực", "tasks": ["Đóng/rung đốt C1 xuống cách sàn thao tác 0,8 m", "Lồng vòng đệm trong (backing ring), vát mép chữ V hàn nối tiếp đốt C2", "Đóng tới độ chối thiết kế hoặc kiểm tra PDA theo dõi ứng suất dập cọc"], "equipment_used": ["Búa thủy lực năng lượng cao, máy đo PDA, máy hàn hiện trường"], "qc_checks": ["Ứng suất nén kéo khi đóng < 0,9 fy thép", "Chiều dài nút đất trong lòng cọc mũi hở"], "technical_notes": "Trường hợp cọc ống hở mũi vướng cuội tảng lớn cần khoan lấy lõi đất trong lòng rồi đóng tiếp.", "source_ref": "Mục 4.3.5–4.3.6"},
            {"step_index": 4, "title": "Cắt cao độ đầu cọc, lắp cốt thép râu & đổ nút bê tông ngàm đài", "purpose": "Liên kết ngàm chặt cọc thép với bản đài BTCT phía trên", "tasks": ["Cắt plasma phẳng đầu cọc tại cao trình thiết kế", "Hàn bản thép chặn & thả lồng thép râu sâu 1,5–2,0 m vào lòng ống đổ bê tông nút đầu cọc"], "equipment_used": ["Đèn cắt hơi/plasma, lồng thép đầu cọc, bê tông mác cao"], "qc_checks": ["Số thanh và chiều dài neo cốt thép râu", "Chiều dài nút bê tông trong lòng ống thép"], "technical_notes": "Nếu công trình biển xâm thực mạnh cần bọc áo FRP/bê tông vùng dao động thủy triều.", "source_ref": "Mục 4.3.4"},
        ],
        "parameters": [
            {"name": "steel_type", "label": "Dạng tiết diện (1: Cọc ống thép D800, 2: Cọc thép hình H350)", "unit": "-", "min": 1, "max": 2, "default": 1},
            {"name": "pile_batter_deg", "label": "Góc nghiêng hạ cọc (0° thẳng đứng)", "unit": "độ", "min": 0, "max": 15, "default": 0},
        ],
    },

    # =========================================================================
    # CHAPTER 5: GIẢI PHÁP BẢO VỆ HỐ MÓNG (Solo Detailed Solutions 5.3 - 5.7)
    # =========================================================================
    {
        "slug": "ch5-larsen-sheet-pile-strut",
        "title": "Chương 5 (5.2–5.3): Thi công Tường cừ thép Larsen & Hệ giằng chống ngang",
        "chapter_number": 5,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Khóa khớp U/Z chống thấm, Kingpost, Văng biên & Strut H",
        "description": "Mô phỏng đầy đủ quy trình bảo vệ hố móng bằng cừ ván thép Larsen (chữ U/Z): ép tĩnh hoặc rung hạ cừ theo cữ dẫn hướng dọc chu vi kết hợp khóa góc kín nước, sau đó đóng cọc H-Kingpost trung tâm, đào phân tầng lắp dầm văng biên (Wale), thanh chống ngang H350 (Strut) và thanh chống góc chịu áp lực ngang đất–nước.",
        "simplification_note": "Minh họa trực quan từng bước đào đất đi kèm lắp đặt giằng chống theo quy tắc: không bao giờ đào vượt quá cao độ chống trước khi lắp xong hệ chống tầng trên.",
        "source_ref": "Chương 5, Mục 5.2.2, 5.2.3.1 & 5.3 (PDF tr. 220–245)",
        "steps": [
            {"step_index": 1, "title": "Đóng thử nghiệm & ép tĩnh/rung cừ thép Larsen có khung dẫn hướng", "purpose": "Khóa kín chu vi hố đào cắt dòng nước ngầm và chống trượt sập thành đất", "tasks": ["Dùng vữa/mỡ bentonite bôi trơn rãnh khóa khớp nối cừ chữ U/Z", "Hạ thử nghiệm 1–2 cụm cừ, sau đó hạ tuần tự dạng bậc thang (panel driving) bằng máy ép tĩnh (gần nhà dân) hoặc búa rung", "Hạ góc cừ đặc biệt khóa kín vòng"], "equipment_used": ["Robot ép tĩnh cừ / Búa rung thủy lực, cừ Larsen SP-IV dài 12–16 m"], "qc_checks": ["Độ thẳng đứng cừ ≤ 1%", "Không tuột khớp (declutching) dưới lòng đất"], "technical_notes": "Luôn hạ cừ cuốn chiếu 1 phần theo bậc để giảm nguy cơ cừ xiên lệch rách khớp.", "source_ref": "Mục 5.3.2–5.3.3"},
            {"step_index": 2, "title": "Đóng cột chống tạm H-Kingpost đỡ hệ thanh chống nhịp lớn", "purpose": "Chống oằn võng các thanh giằng ngang dài và làm gối đỡ cho tầng sàn/dầm văng", "tasks": ["Khoan/ép cột thép hình H300–H350 tại các giao điểm lưới giằng chống", "Cố định đầu bản mã đỡ lên thân Kingpost"], "equipment_used": ["Búa rung, cọc thép Kingpost"], "qc_checks": ["Cao độ bản kê tầng giằng chống", "Độ lệch tim Kingpost"], "technical_notes": "Kingpost thường tháo thu hồi hoặc chôn ngậm vào kết cấu tầng hầm có băng chặn nước.", "source_ref": "Mục 5.2.3.1"},
            {"step_index": 3, "title": "Đào lớp đất đợt 1, lắp Văng biên (Wale) & Giằng chống H-Strut tầng 1", "purpose": "Tiếp nhận lực xô ngang đất–nước ngay từ giai đoạn đầu giảm chuyển vị đỉnh cừ", "tasks": ["Đào đất xuống dưới cao độ thanh chống 0,5 m, bơm giếng thu hạ MNN bên trong", "Lắp đặt văng biên sát hàng cừ và chống ngang H350, kích ứng suất trước 20–30% tải trọng thiết kế"], "equipment_used": ["Máy đào gầu nghịch, cần trục lắp ghép thép, kích thủy lực ứng suất trước thanh chống"], "qc_checks": ["Lực kích ép trước thanh chống", "Chèn chặt khe giữa văng biên và cừ thép lõm"], "technical_notes": "Chèn vữa xi măng hoặc nêm thép lấp đầy khoảng lõm sóng cừ tiếp xúc dầm văng.", "source_ref": "Mục 5.2.3.1"},
            {"step_index": 4, "title": "Đào đợt 2 sâu tới đáy, lắp tầng giằng chống 2 & quan trắc rò nước khớp", "purpose": "Khống chế chuyển vị bụng tường vây đạt ngưỡng an toàn nhà dân xung quanh", "tasks": ["Tiếp tục đào tới lớp sâu, lắp tầng dầm văng & giằng chống thứ 2 + chống góc", "Trám bơm hóa chất polyurethane ngay nếu phát hiện tia thấm rò qua khóa khớp cừ"], "equipment_used": ["Máy đào nhỏ dưới hầm, ống Inclinometer đo chuyển vị ngang tường cừ"], "qc_checks": ["Độ chuyển vị ngang Inclinometer < ngưỡng báo động", "Kiểm soát rung & lún công trình kế cận"], "technical_notes": "Tháo bỏ tầng chống chỉ được thực hiện sau khi đổ bê tông tầng sàn chịu lực thay thế.", "source_ref": "Mục 5.3.4–5.3.5"},
        ],
        "parameters": [
            {"name": "exc_stage", "label": "Giai đoạn đào & lắp chống (1: Ép cừ, 2: Tầng 1, 3: Tầng 2)", "unit": "bước", "min": 1, "max": 3, "default": 3},
            {"name": "strut_tiers", "label": "Số tầng hệ thanh chống", "unit": "tầng", "min": 1, "max": 2, "default": 2},
        ],
    },
    {
        "slug": "ch5-prestressed-concrete-sheet-pile",
        "title": "Chương 5 (5.4): Thi công Cừ ván Bê tông Dự ứng lực (SW/SP) & Xói nước",
        "chapter_number": 5,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Khung dẫn hướng 2 tầng, Xói nước mũi cừ & Bơm vữa khóa mối nối",
        "description": "Mô phỏng công nghệ hạ cừ ván BTCT dự ứng lực vĩnh cửu hình máng sóng (SW) / phẳng (SP) phục vụ kè thủy lợi và hố đào sát đô thị: lắp khung dẫn hướng 2 tầng cực vững, lắp cặp ống xói nước áp lực cao có đầu bép phun dọc xuống mũi cừ, cẩu nâng cọc kết hợp búa rung hạ cừ đồng trục và bơm vữa chèn rãnh âm-dương chống thấm mạch nối.",
        "simplification_note": "Minh họa rõ hai tuyến ống xói áp lực cao đi kèm hai bên thân cừ tạo vùng bùn cát loãng quanh mũi giúp cừ BTDUL hạ không bị nứt gãy đầu cọc.",
        "source_ref": "Chương 5, Mục 5.2.2.1 & 5.4 (PDF tr. 224–227, 246–250)",
        "steps": [
            {"step_index": 1, "title": "Kiểm tra cọc ván BT DƯL, cẩu bằng đòn treo & dựng khung dẫn hướng 2 tầng", "purpose": "Bảo vệ khớp nối mộng âm dương mảnh và đảm bảo tuyến tường cừ thẳng tắp", "tasks": ["Cẩu cọc BTDUL bằng xà ngang 2–4 điểm móc tránh vặn xoắn", "Lắp đặt hệ sàn đạo dẫn hướng thép chắc chắn với gông kẹp 2 cao trình"], "equipment_used": ["Cần trục bánh xích, khung dẫn hướng dầm thép 2 tầng, cừ SW300–SW600"], "qc_checks": ["Không sứt mẻ cạnh khớp âm dương cọc", "Độ phẳng tim khung dẫn hướng ≤ 5 mm"], "technical_notes": "Cọc ván BTDUL nặng và chịu uốn lớn hơn cừ thép cùng tiết diện nhưng ròn với xung va đập mạnh.", "source_ref": "Mục 5.4.1–5.4.2"},
            {"step_index": 2, "title": "Lắp đầu nối ống xói, kiểm tra bép phun mũi & kẹp búa rung có đệm đầu", "purpose": "Giảm lực cản mũi cọc ở tầng cát chặt bằng tia nước cao áp, tránh vỡ đầu cọc khi rung", "tasks": ["Gắn cặp ống thép cấp nước áp lực cao dọc hai rãnh hông cừ dẫn xuống bép mũi", "Bật máy bơm kiểm tra các tia bép xói mũi phun đều trước khi hạ", "Lắp mũ chụp búa rung có đệm gỗ/cao su tổng hợp bảo vệ đầu cừ BTDUL"], "equipment_used": ["Máy bơm nước cao áp 10–18 bar, búa rung thủy lực, ống xói mũi cọc"], "qc_checks": ["Lưu lượng tia xói thông thoáng cả 2 bên", "Độ kín mặt đệm đầu cừ"], "technical_notes": "Luôn giữ khoảng cách cọc mũi dừng xói 1,0–1,5 m trước cao độ thiết kế để rung chốt vào lớp đất nguyên dạng!", "source_ref": "Mục 5.4.2 (Bước 3)"},
            {"step_index": 3, "title": "Hạ cừ bằng rung kết hợp xói nước & chốt cao độ bằng rung thuần", "purpose": "Đưa cọc BTDUL trượt êm qua cát chặt và đóng kín khóa khớp mộng vào cọc trước", "tasks": ["Cho tia nước xói trước mềm tầng cát đồng thời bật búa rung từ tốn đưa cừ xuống", "Ngắt vòi xói khi cách mũi thiết kế ~1,0 m, chỉ rung êm để mũi cọc tựa chắc vào nền không bị rỗng"], "equipment_used": ["Búa rung + cẩu phục vụ + 2 máy kinh vĩ kiểm nghiêng dọc tuyến"], "qc_checks": ["Khớp âm–dương vào khớp khít, độ thẳng đứng ≤ 1%", "Cao độ đỉnh tường đồng nhất"], "technical_notes": "Dị vật cát đá kẹt trong khớp sẽ gây nứt văng cừ; phải rút kiểm làm sạch nếu cừ lệch đột ngột.", "source_ref": "Mục 5.4.2–5.4.4"},
            {"step_index": 4, "title": "Làm sạch rãnh khóa mạch & bơm vữa xi măng chống thấm mối nối", "purpose": "Biến hàng cừ đơn lẻ thành tường kè / tường vây ngăn nước liền kín tuyệt đối", "tasks": ["Xối rửa rãnh mạch nối hình tròn giữa hai cọc liền kề", "Thả ống dẫn vữa chạm đáy rãnh bơm vữa xi măng không co ngót điền kín từ đáy lên trên"], "equipment_used": ["Máy bơm vữa áp lực nhỏ, băng trương nở / vữa hóa chất khóa khớp"], "qc_checks": ["Kiểm tra không có khe rò dòng thấm sau khi đào bên trong"], "technical_notes": "Thi công mũ dầm bê tông nối liền các đầu cọc BTDUL tăng cứng toàn tuyến.", "source_ref": "Mục 5.4.3"},
        ],
        "parameters": [
            {"name": "jetting_active", "label": "Hoạt động tia xói nước mũi cọc (0/1)", "unit": "-", "min": 0, "max": 1, "default": 1},
            {"name": "panel_count", "label": "Số đốt cừ SW/SP đã lắp khép kín", "unit": "thanh", "min": 2, "max": 8, "default": 6},
        ],
    },
    {
        "slug": "ch5-barrette-diaphragm-wall",
        "title": "Chương 5 (5.5): Thi công Tường trong đất (Tường Barrette / Diaphragm Wall)",
        "chapter_number": 5,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Gầu ngoạm thủy lực, Tường dẫn, Stop-end & Hai ống Tremie",
        "description": "Mô phỏng dây chuyền thi công tường vây BTCT dày 0,6–1,2 m cho tầng hầm sâu đô thị sát nhà cao tầng: thi công tường dẫn hướng BTCT chữ L, đào từng tấm panel (Primary trước – Secondary sau) bằng gầu ngoạm thủy lực dưới dung dịch bentonite tuần hoàn sàng rung tách cát, đặt thanh cữ Stop-end / băng chặn nước PVC, thổi rửa đáy, cẩu lồng thép tấm lớn và đổ bê tông đồng thời qua hai ống Tremie.",
        "simplification_note": "Minh họa mặt cắt panel chữ nhật dài 2,8–6,0 m với tấm cữ khớp nối Stop-end và lồng cốt thép kép.",
        "source_ref": "Chương 5, Mục 5.2.2.2 & 5.5 (PDF tr. 228, 250–259)",
        "steps": [
            {"step_index": 1, "title": "Thi công tường dẫn hướng BTCT & trạm xử lý Bentonite tuần hoàn", "purpose": "Cố định trục tường barrette, dẫn gầu ngoạm thẳng đứng và dự trữ bentonite cấp hố đào", "tasks": ["Đào rãnh nông đổ cặp tường dẫn hướng BTCT dày 20–30 cm cao 1–1,5 m đúng khổ rộng + khe hở 4–5 cm", "Vận hành trạm sàng rung, xyclon lọc cát bentonite đạt γ = 1,03–1,12"], "equipment_used": ["Tường dẫn hướng BTCT, máy sàng bùn rung, máy trộn bentonite"], "qc_checks": ["Tỷ trọng, độ nhớt, tách nước ≤ 15–20 ml", "Tim trục tường dẫn hướng ±10 mm"], "technical_notes": "Thấp hoặc lệch tường dẫn sẽ làm kẹt gầu đào.", "source_ref": "Mục 5.5.2.2"},
            {"step_index": 2, "title": "Đào panel xen kẽ (Primary → Secondary) bằng Gầu ngoạm thủy lực", "purpose": "Tạo khe rãnh sâu 20–45 m thẳng đứng dưới áp lực giữ vách bentonite không gây rung nhà hàng xóm", "tasks": ["Đào cách quãng tấm chẵn (Primary) trước bằng gầu ngoạm thủy lực kẹp đóng 2 hàm", "Kiểm tra độ thẳng đứng bằng đầu dò Koden / siêu âm thành hào", "Thổi rửa tuần hoàn thay bentonite sạch đáy hào"], "equipment_used": ["Cần trục nặng gắn gầu ngoạm thủy lực, máy thổi rửa cát tách lọc Koden"], "qc_checks": ["Độ thẳng đứng vách tường ≤ 1/300 – 1/500", "Độ lắng đáy < 5–10 cm"], "technical_notes": "Mực bentonite phải luôn giữ ≥ 1,2 m cao hơn MNN tại tường dẫn.", "source_ref": "Mục 5.5.2.2.c"},
            {"step_index": 3, "title": "Đặt thanh cữ khớp nối Stop-end & hạ lồng cốt thép tường Barrette", "purpose": "Tạo khớp liên kết kín nước PVC Waterstop giữa các panel cạnh nhau và đặt cốt thép chịu uốn", "tasks": ["Hạ 2 thanh cừ đầu hồi (Stop-end thép tròn/khớp I có gắn băng chặn nước PVC) ở hai đầu tấm Primary", "Cẩu nối lồng cốt thép tấm lớn có đặt sẵn ống chờ coupler nối dầm sàn (cho Top-Down) và ống siêu âm"], "equipment_used": ["Thanh cừ Stop-end + kích rút, lồng thép kép panel 2,8–6 m, cần trục chính+phụ"], "qc_checks": ["Chiều dày lớp bảo vệ con kê 75 mm", "Khớp waterstop thẳng liên tục"], "technical_notes": "Không làm va rách thành đất khi hạ lồng thép rộng 2,8 m.", "source_ref": "Mục 5.5.2.2.d–e"},
            {"step_index": 4, "title": "Đổ bê tông qua Hai ống Tremie song song & Rút dần thanh cừ Stop-end", "purpose": "Đảm bảo mặt bê tông dâng đồng đều trong khe hẹp tránh kẹt rỗ bùn hai đầu panel", "tasks": ["Đặt 2 ống Tremie bố trí đều trên chiều dài tấm panel đổ đồng thời nhịp nhàng", "Khi bê tông ninh kết sơ bộ đầu hồi (sau 4–6h): dùng kích thủy lực rút nhấc thanh cừ Stop-end theo nhịp thời gian kiểm soát"], "equipment_used": ["2 hệ ống Tremie, xe bơm/trộn bê tông độ sụt 18–22 cm, kích rút Stop-end"], "qc_checks": ["Chênh lệch cao trình bê tông giữa 2 ống Tremie ≤ 0,5 m", "Siêu âm kiểm tra khe nối tường sau khi xong toàn tuyến"], "technical_notes": "Rút Stop-end quá sớm làm bục bê tông tươi; rút quá muộn kẹt cứng khớp nối không rút được.", "source_ref": "Mục 5.5.2.2.f & 5.5.3"},
        ],
        "parameters": [
            {"name": "panel_thickness_m", "label": "Chiều dày tường Barrette", "unit": "m", "min": 0.6, "max": 1.2, "default": 0.8},
            {"name": "panel_phase", "label": "Trình tự tấm (1: Tấm Primary, 2: Tấm Secondary khép mạch)", "unit": "-", "min": 1, "max": 2, "default": 2},
        ],
    },
    {
        "slug": "ch5-ground-anchors",
        "title": "Chương 5 (5.6): Thi công Neo trong đất dự ứng lực (Ground Anchors)",
        "chapter_number": 5,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Khoan xiên 20°, Bầu neo vữa cao áp & Căng thử kích rỗng tâm",
        "description": "Mô phỏng giải pháp giữ tường vây hố móng sâu hoàn toàn không dùng thanh chống vướng bên trong: máy khoan neo bánh xích khoan lỗ xiên 15°–30° từ trong hố xuyên qua tường vây vào tầng đất tốt phía sau, luồn bó cáp tao thép 7 sợi gồm vùng chiều dài tự do (bọc ống mỡ HDPE) và vùng bầu neo ngàm đất, bơm vữa xi măng áp lực cao tạo bầu neo, rồi kích căng thử đạt 125% tải trọng thiết kế và khóa nêm đầu neo.",
        "simplification_note": "Hiển thị rõ phân tách 3 bộ phận neo: Đầu neo & bản đệm trên tường vây, Chiều dài tự do xuyên qua mặt trượt giả định, và Bầu neo gồ nhám trong vùng đất ổn định.",
        "source_ref": "Chương 5, Mục 5.2.3.2 & 5.6 (PDF tr. 229–232, 259–265)",
        "steps": [
            {"step_index": 1, "title": "Đào tới tầng lắp neo & khoan lỗ xiên 15°–30° xuyên qua tường vây", "purpose": "Tạo lỗ neo sâu vượt ra ngoài lăng thể trượt chủ động của hố móng", "tasks": ["Đào dưới cao độ tim neo ~0,5 m", "Dựng máy khoan thủy lực khoan lỗ xiên 15°–30° (ĐK ≥ 80–150 mm) có ống chống tạm (casing) giữ thành cát/nước"], "equipment_used": ["Máy khoan neo chuyên dụng cần xiên thủy lực, ống chống xoay"], "qc_checks": ["Góc nghiêng & cao trình tim lỗ", "Không khoan cắt trúng cáp thép / công trình ngầm hàng xóm"], "technical_notes": "Bắt buộc kiểm tra hành lang pháp lý ranh giới đất ngầm khi mũi neo dài vươn ra ngoài lô đất.", "source_ref": "Mục 5.6.2.a"},
            {"step_index": 2, "title": "Thổi rửa lỗ, luồn bó cáp neo 3 vùng & bơm vữa tạo Bầu neo áp lực cao", "purpose": "Tạo vùng bám dính vữa–cáp–đất lớn ở phần bầu neo trong khi chiều dài tự do trượt tự do", "tasks": ["Lắp bó cáp 3–7 tao thép D12,7/D15,2: phần tự do bọc ống nhựa trơn mỡ; phần bầu neo để trần có vòng giãn cách", "Thổi sạch lỗ, hạ cáp vào đáy lỗ rồi bơm vữa xi măng N/X ≈ 0,4–0,5 (2 giai đoạn sơ bộ + áp lực cao qua ống phụt tái nạp)"], "equipment_used": ["Trạm trộn bơm vữa áp lực 1–3 MPa, ống phụt bầu neo, bó cáp DƯL"], "qc_checks": ["Lượng vữa bơm vào bầu neo", "Lực ma sát thành bầu neo sau 7 ngày ninh kết đạt ≥ 30–35 MPa"], "technical_notes": "Vữa vùng tự do không được gây kẹt bó cáp lúc căng kéo.", "source_ref": "Mục 5.6.2.b–c"},
            {"step_index": 3, "title": "Lắp đặt dầm văng bản đệm & Kích thủy lực căng kéo thử tải 125%", "purpose": "Kiểm tra sức chịu nhổ thực tế của bầu neo và tạo lực nén giữ trước cho tường chắn", "tasks": ["Đặt dầm văng thép chữ C/I đỡ bản đệm truyền lực phân đều lên tường cừ", "Lắp kích rỗng tâm tăng từng cấp lực tới P_test (125%–150% tải làm việc), đo độ giãn dài dây cáp đối chiếu lý thuyết"], "equipment_used": ["Kích thủy lực lỗ rỗng tâm (Hollow-ram jack), bơm dầu đồng hồ kiểm định, thước đo giãn dài"], "qc_checks": ["Độ giãn dài cáp nằm trong miền đàn hồi lý thuyết", "Độ từ biến (creep) đạt tiêu chuẩn 15 phút"], "technical_notes": "Thử nghiệm 100% các neo (Acceptance test) trước khi khóa công tác.", "source_ref": "Mục 5.6.2.d & 5.6.3"},
            {"step_index": 4, "title": "Khóa nêm neo ở lực thiết kế P0 & tiếp tục đào các tầng dưới", "purpose": "Duy trì lực neo ổn định giữ thành hố mở thông thoáng cho máy đào thi công nhanh bên trong", "tasks": ["Nhả kích khóa chặt bộ nêm 3 mảnh tại lực neo công tác (lock-off load)", "Lắp mũ bảo vệ đầu neo chống gỉ rồi tiến hành đào tầng tiếp theo"], "equipment_used": ["Đầu neo nêm khóa thủy lực, cảm biến lực loadcell (trên neo quan trắc)"], "qc_checks": ["Tụt nêm đầu neo < 6 mm", "Chuyển vị đỉnh tường vây không tăng vượt giới hạn"], "technical_notes": "Nếu tháo bỏ neo sau thi công xong hầm phải dùng loại neo rút được tao thép (removable anchor).", "source_ref": "Mục 5.6.3"},
        ],
        "parameters": [
            {"name": "anchor_angle_deg", "label": "Góc nghiêng khoan neo", "unit": "độ", "min": 15, "max": 35, "default": 22},
            {"name": "tension_pct", "label": "Mức căng kéo thử tải (% tải làm việc)", "unit": "%", "min": 0, "max": 125, "default": 100},
        ],
    },
    {
        "slug": "ch5-bottom-sealing-plug",
        "title": "Chương 5 (5.7): Biện pháp Bảo vệ Đáy Hố móng (Bê tông bịt đáy dưới nước)",
        "chapter_number": 5,
        "simulation_level": 2,
        "level_badge": "Cấp 2 – Chống đẩy bục đáy áp lực nước cao & Đổ bê tông Tremie ngập nước",
        "description": "Mô phỏng giải pháp bảo vệ đáy hố đào sâu trong nền thấm mực nước ngầm cao / mực nước sông lũ (trụ cầu, âu tàu, hố móng thủy lợi): thay vì bơm khô trực tiếp gây bục trồi cát chảy đẩy nổi đáy, tiến hành đào ngập nước giữ cân bằng cột nước trong lồng cừ thép/barrette -> lắp nhiều ống Tremie đổ liên tục bản bê tông bịt đáy dày ≥ 1,15 m có phụ gia chống rửa trôi -> chờ đóng rắn đạt cường độ rồi mới bơm hút cạn hoàn toàn hố móng thi công khô.",
        "simplification_note": "So sánh rõ hai kịch bản đáy hố khi chịu áp lực đẩy nổi hướng lên của cột nước ngầm trước và sau khi hình thành bản bịt đáy.",
        "source_ref": "Chương 5, Mục 5.7 (PDF tr. 265–272)",
        "steps": [
            {"step_index": 1, "title": "Kiểm tra điều kiện đẩy bục đáy & giữ cột nước cân bằng trong hố vây", "purpose": "Ngăn hiện tượng nước đẩy bục cát chảy làm sập chân cừ khi hạ mực nước bên trong", "tasks": ["Kiểm tra chiều dày tầng đất đáy còn lại và áp lực đẩy nổi q_đẩy", "Giữ nguyên mực nước ngập trong khung vây cừ cân bằng cột áp thủy tĩnh ngoài thành"], "equipment_used": ["Piezometer đáy tầng thấm, bảng kiểm tra cân bằng tải bản bịt đáy"], "qc_checks": ["Hệ số an toàn chống bục K ≥ 1,2–1,5"], "technical_notes": "Đào khô khi áp lực thấm dưới đáy lớn hơn trọng lượng tầng phủ sẽ gây trào cát sập tường vây lập tức!", "source_ref": "Mục 5.7.1–5.7.2"},
            {"step_index": 2, "title": "Đào ngập nước đạt cao độ đáy thiết kế & làm sạch bùn bằng gầu ngoạm/thổi khí", "purpose": "Làm phẳng đáy hố móng dưới nước, tạo liên kết ma sát bám sạch vào mặt cừ thép & đầu cọc", "tasks": ["Dùng gầu ngoạm dây cáp đào đất dưới nước đạt đúng cốt đáy bản bịt đáy", "Thổi khí nén dọn lớp bùn lỏng bề mặt đáy và chà rỉ mặt trong hàng cừ xung quanh"], "equipment_used": ["Cần trục gắn gầu ngoạm dây, thợ lặn / máy thổi khí làm sạch"], "qc_checks": ["Đo hồi âm kiểm cao độ toàn bộ đáy hố ngập nước", "Cặn bùn < 5 cm"], "technical_notes": "Thợ lặn kiểm tra chân khóa khớp cừ bị rò hở để chèn bịt trước khi đổ bê tông.", "source_ref": "Mục 5.7.3.1"},
            {"step_index": 3, "title": "Bố trí dàn sàn công tác & hệ nhiều ống Tremie đổ bê tông chống phân tầng", "purpose": "Trải đều bê tông dưới nước tạo bản bê tông bịt đáy dày ≥ 1,15 m liền khối kín nước", "tasks": ["Dựng giàn sàn công tác tạm bên trên mặt nước, thả lưới các ống Tremie cách nhau ≤ 3,0–3,5 m (bán kính dâng vữa chồng khít)", "Dùng bê tông mác cao (≥ M250–300) có phụ gia chống rửa trôi & thẩm thấu kết tinh, đổ liên tục không rút chân ống khỏi mặt bê tông"], "equipment_used": ["Hệ giàn ống Tremie đồng bộ, xe bơm cần vươn dài, bê tông chống phân tầng"], "qc_checks": ["Độ sụt 18–22 cm", "Giữ đầu ống ngập sâu ≥ 0,5–1,0 m trong bê tông đang dâng", "Đo độ sâu bề mặt bê tông lưới 2×2 m"], "technical_notes": "Kiểm soát tốc độ dâng bê tông đồng bộ giữa các ống tránh tạo khe lạnh cục bộ.", "source_ref": "Mục 5.7.3.2"},
            {"step_index": 4, "title": "Dưỡng hộ dưới nước đạt ≥ 70–100% cường độ rồi Bơm hút cạn hoàn toàn hố móng", "purpose": "Đưa bản bê tông bịt đáy làm việc chịu uốn chống đẩy nổi thay đất yếu, cho phép thi công bệ móng khô ráo", "tasks": ["Khoan kiểm chứng chiều dày & cường độ mẫu lõi bê tông bịt đáy", "Bơm hạ mực nước hố móng từ từ theo cấp đồng thời lắp/kiểm lại thanh chống ngang", "Đục bỏ lớp bùn xi măng mặt trên (laitance) làm sạch mặt thi công đài móng"], "equipment_used": ["Hệ bơm chìm công suất lớn, máy đục tẩy vữa mặt"], "qc_checks": ["Đáy bản khô ráo không có điểm phụt nước cục bộ", "Kiểm soát lực đẩy nổi tổng thể"], "technical_notes": "Chiều dày bản bịt đáy phải kiểm tra cả ổn định trọng lực chống đẩy nổi lẫn ứng suất chịu uốn giữa 2 hàng cừ/cọc.", "source_ref": "Mục 5.7.2.2 & 5.7.4"},
        ],
        "parameters": [
            {"name": "seal_step", "label": "Trạng thái thi công (1: Đào ngập nước, 2: Đổ Tremie, 3: Bơm cạn khô ráo)", "unit": "pha", "min": 1, "max": 3, "default": 3},
            {"name": "plug_thick_m", "label": "Chiều dày bê tông bịt đáy (tối thiểu 1.15m)", "unit": "m", "min": 0.8, "max": 2.5, "default": 1.2},
        ],
    },

    # =========================================================================
    # CHAPTER 6: PHÂN TÍCH GIAI ĐOẠN PLAXIS (6.3)
    # =========================================================================
    {
        "slug": "ch6-plaxis-staged-analysis",
        "title": "Chương 6 (6.3): Phân tích Giai đoạn Thi công & Chuyển vị Nền móng (Minh họa PLAXIS FEM)",
        "chapter_number": 6,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Minh họa 5 Pha tính toán FEM (Chưa phải kết quả giải PLAXIS thực tế)",
        "description": "Minh họa tư duy phân tích bài toán hố móng & nền đất yếu bằng phương pháp phần tử hữu hạn theo trình tự thời gian thực tế trong PLAXIS 2D/3D: Khởi tạo ứng suất bản thân (Initial Phase) → Kích hoạt tường vây & hạ MNN (Phase 1) → Đào đợt 1 & kích thanh chống tầng 1 (Phase 2) → Đào tới đáy & kích chống/neo tầng 2 (Phase 3) → Kiểm tra đường cong chuyển vị bụng tường vây và máng lún công trình kế cận.",
        "simplification_note": "GIỚI HẠN MÔ PHỎNG: Lưới biến dạng và biên độ chuyển vị chỉ mang tính minh họa sư phạm cho quy trình thiết lập Staged Construction Mục 6.3, KHÔNG phải lời giải số FEM từ phần mềm PLAXIS thật.",
        "source_ref": "Chương 6, Mục 6.3 (PDF tr. 279–283)",
        "steps": [
            {"step_index": 1, "title": "Initial Phase: Khai báo địa tầng, MNN & Khởi tạo ứng suất bản thân (K0)", "purpose": "Thiết lập trường ứng suất hữu hiệu tự nhiên và áp lực lỗ rỗng thủy tĩnh ban đầu", "tasks": ["Gán mô hình đất Mohr-Coulomb / Hardening Soil cho 4 lớp địa chất", "Sinh lưới phần tử hữu hạn (mesh) mịn quanh tường vây và đáy hố"], "equipment_used": ["Mô hình lưới phần tử hữu hạn 2D/3D (minh họa khái niệm)"], "qc_checks": ["Chuyển vị ban đầu = 0 sau pha tính K0"], "technical_notes": "Mô hình Hardening Soil phản ánh chính xác hơn độ cứng dỡ tải–nén lại trong hố đào sâu.", "source_ref": "Mục 6.3.1"},
            {"step_index": 2, "title": "Phase 1–2: Kích hoạt tường vây, tải trọng nhà kế cận & đào đợt 1", "purpose": "Tính chuyển vị công trình lân cận ngay từ bước hạ tường chắn và đào phần đầu hố", "tasks": ["Kích hoạt phần tử Plate (tường cừ/barrette) & Interface tiếp xúc đất–tường", "Hủy kích hoạt khối đất đào đợt 1 & giảm MNN bên trong hố đào"], "equipment_used": ["Phân tích thấm–ứng suất ghép cặp (Flow–Deformation)"], "qc_checks": ["Chuyển vị đỉnh tường chưa chống dạng công-xôn"], "technical_notes": "Giữ độ chặt lưới ở mép công trình kế cận để nhận diện sớm vùng tập trung lún lệch.", "source_ref": "Mục 6.3.2–6.3.3"},
            {"step_index": 3, "title": "Phase 3–4: Kích hoạt Strut / Neo & đào phân tầng tới đáy hố", "purpose": "Xác định mômen uốn cực đại thân tường, lực dọc thanh chống và bụng phình tường vây", "tasks": ["Kích hoạt phần tử Node-to-node Anchor / Fixed-end Anchor + lực ứng suất trước", "Hủy khối đất tầng sâu tới đáy bản móng & theo dõi vùng dẻo Mohr-Coulomb"], "equipment_used": ["Phần tử chống ngang / neo dự ứng lực FEM"], "qc_checks": ["Chuyển vị bụng tường max u_x và máng lún bề mặt sau tường δ_v"], "technical_notes": "Đối chiếu số liệu tính với quan trắc Inclinometer tại Chương 6.4 để hiệu chỉnh (back-analysis).", "source_ref": "Mục 6.3.4"},
            {"step_index": 4, "title": "Phase 5: Kiểm tra Hệ số ổn định tổng thể (Phi–c reduction)", "purpose": "Đánh giá biên độ an toàn trượt tổng thể / đẩy trồi đáy hố trước khi phê duyệt biện pháp", "tasks": ["Chạy bước giảm sức kháng cắt (Safety calculation) tìm cung trượt nguy hiểm nhất", "Lập báo cáo xuất hồ sơ tính kiểm định chuyên ngành"], "equipment_used": ["Bộ phân tích ổn định an toàn (Minh họa)"], "qc_checks": ["Hệ số an toàn ΣMsf theo TCVN"], "technical_notes": "Bài toán chuyên sâu thực tế phải sử dụng phần mềm bản quyền PLAXIS/GeoStudio với số liệu thí nghiệm 3 trục đầy đủ.", "source_ref": "Mục 6.3.5–6.3.6"},
        ],
        "parameters": [
            {"name": "fem_phase", "label": "Pha tính toán PLAXIS (1..4)", "unit": "pha", "min": 1, "max": 4, "default": 3},
            {"name": "show_mesh", "label": "Hiển thị lưới biến dạng FEM (0/1)", "unit": "-", "min": 0, "max": 1, "default": 1},
        ],
    },
]
