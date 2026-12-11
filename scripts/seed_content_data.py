"""Curated pre-built educational content for Book 1 (Giáo trình Công nghệ xử lý nền móng).

Grounded strictly in the 6 extracted DOCX chapters so the platform operates 100%
offline without any paid AI API key. Every AI-assisted artifact carries pending_review
status and explicit source references.
"""
from __future__ import annotations

GLOSSARY_TERMS = [
    ("Đất yếu", "Soft soil", "Loại đất có chỉ tiêu cơ lý thấp: qu < 100 kN/m², φ < 15°, hệ số rỗng e > 1,0, độ bão hòa Sr gần 100%, hệ số nén lún lớn.", "Đất giàu nước, rỗng, dễ bị lún nhiều và mất ổn định khi đặt tải công trình.", "Mục 1.2.2.1"),
    ("Cấu tạo ba pha của đất", "Three-phase soil system", "Đất gồm pha rắn (hạt khoáng, hữu cơ tạo khung chịu lực), pha lỏng (nước tự do và nước màng mỏng) và pha khí (không khí trong lỗ rỗng).", "Hình dung đất như bộ khung hạt rắn có khe rỗng chứa nước và khí.", "Mục 1.1.2"),
    ("Hệ số đồng đều Cn", "Uniformity coefficient (Cu/Cn)", "Tỷ số D60 / D10 phản ánh mức độ đồng đều cỡ hạt; Cn < 3 biểu thị cỡ hạt đồng đều, Cn > 5 biểu thị cấp phối tốt.", "Đo độ phân tán kích thước hạt để biết đất chặt tự nhiên hay rời rạc.", "Mục 1.1.3.3"),
    ("Nền thấm", "Permeable foundation", "Nền đất đá có dòng thấm qua vượt mức cho phép về mất nước hoặc gây xói ngầm mất ổn định thấm, cần tạo màn chống thấm.", "Nền cho nước chảy qua mạnh dưới công trình thủy lợi hoặc vào hố móng.", "Mục 1.2.2.2"),
    ("Móng nông", "Shallow foundation", "Móng có độ sâu đặt móng nhỏ hơn hoặc xấp xỉ bề rộng móng (thường < 3 m), truyền tải trực tiếp xuống lớp đất bề mặt (móng đơn, băng, bè).", "Đặt trực tiếp lên lớp đất tốt nằm gần mặt đất tự nhiên.", "Mục 1.3.2.1"),
    ("Móng sâu", "Deep foundation", "Móng truyền tải trọng xuống tầng đất tốt nằm sâu dưới mặt đất thông qua cọc đóng, cọc ép hoặc cọc khoan nhồi.", "Dùng cọc xuyên qua đất yếu xuống tầng chịu lực sâu.", "Mục 1.3.2.1"),
    ("Độ chặt đầm nén K", "Degree of compaction K", "Tỷ số giữa dung trọng khô đạt được ngoài hiện trường và dung trọng khô lớn nhất γdmax xác định trong phòng ở độ ẩm tối ưu Wopt.", "Thước đo mức độ nén chặt của lớp đất đắp so với chuẩn thí nghiệm.", "Mục 2.1.1.2"),
    ("Đầm nện sâu", "Dynamic compaction", "Nâng quả tạ thép nặng thả rơi tự do từ độ cao lớn tạo xung lực nén chặt tầng đất rời ở độ sâu 5–15 m (tới 20 m).", "Dùng thế năng tạ rơi phá vỡ kết cấu rời rạc sâu trong đất cát/sỏi.", "Mục 2.1.4.2"),
    ("Đầm chấn động sâu", "Vibroflotation / Vibro-compaction", "Hạ đầu rung kết hợp tia nước/khí áp lực cao làm lỏng tạm thời và sắp xếp lại hạt đất rời tới sâu 10–20 m, lèn bù cát sỏi.", "Rung kết hợp nước giúp hạt cát tự xếp chặt lại ở chiều sâu lớn.", "Mục 2.1.4.3"),
    ("Thế nền (Thay nền)", "Soil replacement / Cushion", "Đào bỏ một phần hoặc toàn bộ tầng đất yếu (thường ≤ 2–5 m) và thay bằng lớp đệm cát, sỏi, đá dăm đầm chặt.", "Thay đất yếu bằng vật liệu hạt tốt, có thể kết hợp vải địa kỹ thuật.", "Mục 2.2"),
    ("Bấc thấm (PVD)", "Prefabricated Vertical Drain", "Dải thoát nước đứng gồm lõi nhựa có rãnh và vỏ vải địa kỹ thuật lọc bọc ngoài, bề rộng 100–200 mm, dày 3–5 mm.", "Tạo đường thoát nước ngắn theo phương đứng để tăng tốc cố kết đất yếu.", "Mục 2.3.1.4"),
    ("Cố kết chân không", "Vacuum consolidation", "Dùng bơm hút chân không duy trì áp lực âm 60–80 kPa dưới màng kín khí và qua bấc thấm để tăng ứng suất hữu hiệu mà không gây trồi trượt ngang.", "Hút nước lỗ rỗng bằng chênh áp âm, giảm tải đắp gia tải.", "Mục 2.3.2.1"),
    ("Cọc cát", "Sand pile / Sand drain", "Trụ cát hạt trung/thô đường kính 0,3–1,0 m được nhồi đầm chặt trong nền đất yếu, vừa tăng độ chặt vừa thoát nước đứng.", "Tạo cột cát vừa gánh bớt tải vừa dẫn nước lỗ rỗng thoát lên trên.", "Mục 2.4"),
    ("Cọc tre / Cọc tràm", "Bamboo / Melaleuca pile", "Cọc tự nhiên dài 2–4 m mật độ 16–40 cọc/m² đóng trong đất sét ngập nước (bắt buộc ngập nước thường xuyên để không bị mục).", "Gia cố nén chặt đất yếu nông dưới móng công trình nhẹ.", "Mục 2.5"),
    ("Cọc xi măng đất (CDM / Soilcrete)", "Deep Soil Mixing / Jet Grouting", "Cọc tạo từ hỗn hợp đất nguyên trạng trộn xi măng/vữa bằng cánh khuấy cơ học (khoan trộn sâu) hoặc tia áp lực siêu cao (Jet Grouting).", "Biến đất yếu tại chỗ thành trụ cứng đồng nhất bằng chất kết dính.", "Mục 2.6"),
    ("Công nghệ S, D, T (Jet Grouting)", "Single, Double, Triple fluid jet grouting", "Đơn pha (S: chỉ tia vữa, Ø 0.5–0.8 m), hai pha (D: vữa + khí nén, Ø 1.2–1.5 m), ba pha (T: nước + khí cắt đất rồi phụt vữa, Ø tới 3 m).", "Phân loại theo số đường tia phun tạo cọc xi măng đất áp lực cao.", "Mục 2.6.3.3"),
    ("Khoan phụt màn chống thấm", "Grout curtain", "Bố trí các hàng lỗ khoan dọc tim công trình (thường hình hoa mai) phụt vữa lấp khe nứt đá hoặc lỗ rỗng cát sỏi để kéo dài đường thấm.", "Tạo bức màn kín nước ngầm giảm lưu lượng thấm và áp lực đẩy ngược.", "Mục 3.2.1"),
    ("Lượng mất nước đơn vị q (Lugeon)", "Unit water absorption / Lugeon", "Lưu lượng nước tiêu hao trong 1 phút trên 1m dài đoạn khoan dưới áp lực 1m cột nước (hoặc 10 bar theo Lu); công thức q = Q/(L·H).", "Chỉ tiêu đo mức độ nứt nẻ thấm nước của nền đá khi ép nước.", "Mục 3.2.6.e"),
    ("Tầng phản áp", "Reaction / Grout cap slab", "Lớp bê tông (thường M20–25, dày ≥ 0,6 m) hoặc tầng đá tự nhiên phía trên khu vực phụt vữa để chống đẩy nổi và trào vữa lên mặt.", "Tấm đè phía trên giúp giữ ổn định nền khi bơm vữa áp lực cao.", "Mục 3.2.6.a"),
    ("Phụt vữa tuần hoàn", "Circulating grouting", "Vữa bơm xuống lỗ khoan đi vào khe nứt, phần vữa dư hồi về thùng trộn qua ống hồi lưu để chống lắng đọng tắc ống.", "Duy trì dòng vữa chuyển động liên tục cho lỗ khoan sâu, khe nứt nhỏ.", "Mục 3.2.3.2"),
    ("Ống măng séc", "Tube-à-manchette (Sleeve pipe)", "Ống thép Ø 60–70 mm chia đoạn 33,3 hoặc 50 cm có lỗ khoan bọc vòng cao su đàn hồi hoạt động như van một chiều chỉ cho vữa đi ra.", "Cho phép phụt vữa lặp lại từng đoạn chọn lọc trong nền cát sỏi.", "Mục 3.3.3"),
    ("Tampon kép", "Double packer", "Đầu phụt có hai nút cao su trên/dưới bịt kín vào thành trong ống măng séc để cô lập đúng một đoạn phụt cần bơm vữa.", "Khóa chặt hai đầu đoạn ống để ép vữa thoát ra đúng cửa măng séc đó.", "Mục 3.3.3"),
    ("Vữa áo (Vữa bồi tường)", "Sleeve / Sheath grout", "Vữa xi măng – sét (R7 ≈ 7,5 kG/cm²) chèn khoảng hở giữa ống măng séc và thành hố khoan để chống vữa phụt trồi dọc theo thành lỗ.", "Lớp áo giòn vừa đủ: chặn trào dọc lỗ nhưng nứt mở dưới áp lực phụt.", "Mục 3.3.6.2"),
    ("Tường hào Bentonite", "Soil-bentonite slurry trench wall", "Đào rãnh liên tục giữ thành bằng dung dịch bentonite (cao hơn mực nước ngầm ≥ 90 cm) rồi lấp bằng hỗn hợp đất-bentonite hoặc xi măng-bentonite.", "Tạo tường ngăn thấm liên tục cho đập, đê hoặc hố móng.", "Mục 3.4"),
    ("Độ chối cọc đóng", "Pile refusal / set", "Độ lún của cọc dưới một nhát búa đóng (đo chính xác tới 1 mm), tính trung bình theo đợt 10 nhát (búa đơn động/Diezen) hoặc 1–2 phút (song động).", "Tiêu chí dừng đóng cọc cùng với chiều sâu mũi cọc thiết kế.", "Mục 4.1.3.6"),
    ("Chối giả tạo", "False refusal", "Hiện tượng độ chối đạt sớm khi chưa tới độ sâu thiết kế do đất quanh mũi bị dồn ép tăng áp lực lỗ rỗng tức thời; xử lý bằng tạm dừng 3–4 ngày.", "Cọc tưởng chừng đã cứng nhưng thực tế đất xung quanh mới bị nén tạm thời.", "Mục 4.1.3.5"),
    ("Cọc khoan nhồi", "Bored cast-in-situ pile", "Cọc bê tông cốt thép đổ tại chỗ trong hố khoan tròn (Ø 0,4–3,0 m, sâu tới 120 m), giữ thành bằng ống vách và/hoặc dung dịch bentonite.", "Thi công không rung chấn, sức chịu tải rất lớn (75–4000 tấn).", "Mục 4.2.1"),
    ("Ống vách (Casing)", "Steel casing", "Ống thép dày 15–20 mm dài 4–6 m đặt tại miệng hố khoan (cao hơn mặt đất ~0,6 m) để định vị, dẫn hướng gầu khoan và chống sập miệng hố.", "Ống bảo vệ và định hướng phần đầu hố khoan cọc nhồi.", "Mục 4.2.6.2"),
    ("Ống Tremie (Ống đổ bê tông)", "Tremie pipe", "Hệ ống thép Ø 25–30 cm kín khít nối từ phễu xuống đáy hố, luôn ngập trong bê tông ≥ 1–3 m để đẩy bê tông từ dưới lên không lẫn bentonite.", "Ngăn bê tông tiếp xúc trực tiếp với dung dịch khoan hoặc nước ngầm.", "Mục 4.2.6.8"),
    ("Thử tải tĩnh Osterberg (O-cell)", "Osterberg bidirectional load test", "Hộp kích thủy lực đặt gần mũi cọc tạo lực đẩy hai chiều đồng thời đo riêng sức chống mũi (xuống dưới) và ma sát thành (lên trên).", "Không cần dàn đối trọng cồng kềnh trên mặt đất, tải thử tới 18.000 tấn.", "Mục 4.2.7.3"),
    ("Thử nghiệm siêu âm / PIT / PDA", "CSL / PIT / PDA pile integrity & load tests", "Siêu âm xuyên cọc (ống D40–60 mm), biến dạng nhỏ PIT (búa gõ âm dội), biến dạng lớn PDA (phân tích sóng ứng suất CAPWAP).", "Nhóm phương pháp kiểm tra khuyết tật thân cọc và sức chịu tải.", "Mục 4.2.7.3"),
    ("Cừ thép (Cừ Larsen)", "Steel sheet pile", "Thanh thép cán nóng tiết diện U, Z, thẳng hoặc cái mũ có khớp nối dọc hai bên liên kết thành tường chắn đất và ngăn thấm.", "Dễ thi công bằng búa rung hoặc ép tĩnh, nhổ tái sử dụng được.", "Mục 5.2.2.1"),
    ("Cừ bê tông dự ứng lực", "Prestressed concrete sheet pile", "Cọc ván bê tông tiết diện sóng W hoặc phẳng dùng cáp dự ứng lực 12,7 mm, thường hạ bằng búa rung kết hợp xói nước áp lực cao.", "Chịu mômen uốn gấp 1,5–3 lần cọc vuông cùng kích thước, bền ăn mòn.", "Mục 5.2.2.1"),
    ("Tường Barrette (Tường trong đất)", "Diaphragm / Barrette wall", "Tường BTCT dày 0,6–1,5 m thi công theo từng tấm panel (2,5–7 m) đào bằng gầu ngoạm dưới dung dịch bentonite, có thanh cừ stop-end.", "Độ cứng và chống thấm rất cao, dùng cho hố đào sâu đô thị và tầng hầm.", "Mục 5.2.2.2 & 5.5"),
    ("Hệ giằng chống trong (Strut)", "Internal bracing / Struts", "Gồm thanh văng biên (dầm I/C) áp sát tường vây và các thanh chống ngang truyền áp lực đất giữa hai vách đối diện.", "Kết cấu quen thuộc, chuẩn hóa nhưng gây vướng mặt bằng đào trong hố.", "Mục 5.2.3.1"),
    ("Neo trong đất", "Ground anchor / Tieback", "Kết cấu chịu kéo gồm đầu neo, chiều dài tự do (bọc ống nhựa) và bầu neo ngàm vữa xi măng vào tầng đất ổn định phía sau tường chắn.", "Giữ tường vây mà không chiếm không gian thi công bên trong hố móng.", "Mục 5.2.3.2 & 5.6"),
    ("Thi công Top-Down", "Top-down basement construction", "Thi công tường vây và cột kingpost trước, đổ sàn tầng trệt làm hệ chống vĩnh cửu rồi đào đất từng tầng hầm từ trên xuống dưới.", "Khống chế chuyển vị tường vây tốt nhất ở đô thị chật hẹp.", "Mục 5.2.3.3"),
    ("Bê tông bịt đáy", "Underwater tremie concrete seal plug", "Lớp bê tông đổ dưới nước (bằng ống tremie hoặc vữa dâng, dày ≥ 1 m) liên kết với cừ/cọc để chống đẩy nổi đáy hố móng trước khi bơm cạn.", "Tạo nút đáy chịu áp lực đẩy bục nước ngầm để thi công khô.", "Mục 5.7.1"),
    ("BIM 4D & Clash Detection", "4D BIM & Clash Detection", "Kết nối mô hình BIM 3D với tiến độ thi công theo thời gian (Navisworks, Synchro) và kiểm tra tự động xung đột cọc với hạ tầng ngầm.", "Phát hiện va chạm ngoài thực địa trước khi khoan/ép cọc.", "Mục 6.2.2 & 6.2.3"),
    ("Phân tích giai đoạn PLAXIS", "PLAXIS staged construction FEM", "Mô phỏng phần tử hữu hạn ứng xử phi tuyến đất-kết cấu theo từng giai đoạn đào đất, hạ cừ, lắp neo, tháo chống và cố kết theo thời gian.", "Dự báo chuyển vị thành hố, lún lệch và nguy cơ mất ổn định.", "Mục 6.3"),
    ("IoT quan trắc & Digital Twin", "IoT Geotechnical Monitoring & Digital Twin", "Cảm biến đo lún, nghiêng, áp lực lỗ rỗng (piezometer), rung động truyền qua LoRaWAN/NB-IoT kết nối BIM-GIS-DMS thành bản sao số công trường.", "Cảnh báo sớm vượt ngưỡng và lưu trữ hồ sơ vòng đời công trình.", "Mục 6.4 – 6.6"),
]


CHAPTER_MIND_MAPS = {
    1: {
        "title": "Sơ đồ tư duy Chương 1: Đất – Nền – Móng",
        "nodes": [
            {"id": "c1_root", "label": "Đất – Nền – Móng", "x": 400, "y": 40, "page": 1, "group": "core"},
            {"id": "c1_soil", "label": "Đất & Cấu tạo 3 pha", "x": 140, "y": 140, "page": 1, "group": "soil"},
            {"id": "c1_3phase", "label": "Rắn (khung) - Lỏng - Khí", "x": 60, "y": 240, "page": 2, "group": "soil"},
            {"id": "c1_special", "label": "Trương nở, co ngót, lún ướt", "x": 230, "y": 240, "page": 5, "group": "soil"},
            {"id": "c1_ground", "label": "Nền công trình", "x": 400, "y": 140, "page": 7, "group": "ground"},
            {"id": "c1_soft", "label": "Nền yếu (qu<100 kN/m², e>1)", "x": 340, "y": 240, "page": 9, "group": "ground"},
            {"id": "c1_perm", "label": "Nền thấm (xói ngầm, mất nước)", "x": 480, "y": 240, "page": 11, "group": "ground"},
            {"id": "c1_found", "label": "Giải pháp Móng", "x": 660, "y": 140, "page": 12, "group": "found"},
            {"id": "c1_shallow", "label": "Móng nông (Đơn, Băng, Bè)", "x": 590, "y": 240, "page": 14, "group": "found"},
            {"id": "c1_deep", "label": "Móng sâu (Cọc TCVN 10304)", "x": 750, "y": 240, "page": 20, "group": "found"},
        ],
        "edges": [
            {"from": "c1_root", "to": "c1_soil", "label": "vật liệu"},
            {"from": "c1_soil", "to": "c1_3phase", "label": "cơ lý"},
            {"from": "c1_soil", "to": "c1_special", "label": "biến đổi ẩm"},
            {"from": "c1_root", "to": "c1_ground", "label": "chịu tải"},
            {"from": "c1_ground", "to": "c1_soft", "label": "cần xử lý lún"},
            {"from": "c1_ground", "to": "c1_perm", "label": "cần chống thấm"},
            {"from": "c1_root", "to": "c1_found", "label": "truyền tải"},
            {"from": "c1_found", "to": "c1_shallow", "label": "nền tốt nông"},
            {"from": "c1_found", "to": "c1_deep", "label": "nền yếu sâu"},
        ],
    },
    2: {
        "title": "Sơ đồ tư duy Chương 2: 3 Nhóm Công nghệ Xử lý Nền yếu",
        "nodes": [
            {"id": "c2_root", "label": "Xử lý nền yếu", "x": 400, "y": 35, "page": 26, "group": "core"},
            {"id": "c2_mech", "label": "Nén chặt & Thay thế", "x": 140, "y": 140, "page": 26, "group": "mech"},
            {"id": "c2_comp", "label": "Đầm mặt / Nện sâu / Chấn động", "x": 70, "y": 245, "page": 30, "group": "mech"},
            {"id": "c2_repl", "label": "Thế nền + Vải địa kỹ thuật", "x": 225, "y": 245, "page": 38, "group": "mech"},
            {"id": "c2_cons", "label": "Thoát nước & Cố kết", "x": 410, "y": 140, "page": 45, "group": "cons"},
            {"id": "c2_pvd", "label": "Bấc thấm + Gia tải trước", "x": 350, "y": 245, "page": 46, "group": "cons"},
            {"id": "c2_vac", "label": "Cố kết hút chân không", "x": 495, "y": 245, "page": 57, "group": "cons"},
            {"id": "c2_pile", "label": "Gia cố bằng Cọc", "x": 670, "y": 140, "page": 68, "group": "pile"},
            {"id": "c2_nat", "label": "Cọc cát / Tre / Gỗ / Tràm", "x": 600, "y": 245, "page": 76, "group": "pile"},
            {"id": "c2_cdm", "label": "Xi măng đất (Trộn sâu & Jet)", "x": 760, "y": 245, "page": 86, "group": "pile"},
        ],
        "edges": [
            {"from": "c2_root", "to": "c2_mech", "label": "đất rời/nông"},
            {"from": "c2_mech", "to": "c2_comp", "label": "giảm e"},
            {"from": "c2_mech", "to": "c2_repl", "label": "đào thay"},
            {"from": "c2_root", "to": "c2_cons", "label": "sét bão hòa dày"},
            {"from": "c2_cons", "to": "c2_pvd", "label": "rút ngắn đường thấm"},
            {"from": "c2_cons", "to": "c2_vac", "label": "áp lực âm 70-80 kPa"},
            {"from": "c2_root", "to": "c2_pile", "label": "tăng cứng"},
            {"from": "c2_pile", "to": "c2_nat", "label": "tải nhẹ/ngập nước"},
            {"from": "c2_pile", "to": "c2_cdm", "label": "soilcrete S/D/T"},
        ],
    },
    3: {
        "title": "Sơ đồ tư duy Chương 3: Công nghệ Xử lý Nền thấm",
        "nodes": [
            {"id": "c3_root", "label": "Xử lý nền thấm", "x": 400, "y": 35, "page": 100, "group": "core"},
            {"id": "c3_rock", "label": "Khoan phụt nền đá nứt nẻ", "x": 160, "y": 145, "page": 101, "group": "rock"},
            {"id": "c3_dir", "label": "1 chiều / Tuần hoàn / Trên-xuống", "x": 110, "y": 250, "page": 108, "group": "rock"},
            {"id": "c3_qc", "label": "Ép nước (Lu) & Màn hoa mai", "x": 270, "y": 250, "page": 115, "group": "rock"},
            {"id": "c3_sand", "label": "Khoan phụt nền cát sỏi", "x": 450, "y": 145, "page": 129, "group": "sand"},
            {"id": "c3_sleeve", "label": "Ống măng séc + Tampon kép + Vữa áo", "x": 445, "y": 250, "page": 133, "group": "sand"},
            {"id": "c3_inc", "label": "Sự cố trào vữa / tắc (Bảng 3.7)", "x": 580, "y": 250, "page": 140, "group": "sand"},
            {"id": "c3_wall", "label": "Tường hào Bentonite", "x": 690, "y": 145, "page": 141, "group": "wall"},
            {"id": "c3_trench", "label": "Đào giữ dung dịch & Đổ lấn/vữa dâng", "x": 700, "y": 250, "page": 143, "group": "wall"},
        ],
        "edges": [
            {"from": "c3_root", "to": "c3_rock", "label": "xi măng áp lực cao"},
            {"from": "c3_rock", "to": "c3_dir", "label": "trình tự"},
            {"from": "c3_rock", "to": "c3_qc", "label": "TCVN 8645"},
            {"from": "c3_root", "to": "c3_sand", "label": "XM-Sét 2-4 atm"},
            {"from": "c3_sand", "to": "c3_sleeve", "label": "cấu tạo van 1 chiều"},
            {"from": "c3_sand", "to": "c3_inc", "label": "kiểm soát"},
            {"from": "c3_root", "to": "c3_wall", "label": "hào liên tục"},
            {"from": "c3_wall", "to": "c3_trench", "label": "TCVN 13692"},
        ],
    },
    4: {
        "title": "Sơ đồ tư duy Chương 4: Công nghệ Thi công Móng cọc",
        "nodes": [
            {"id": "c4_root", "label": "Thi công Móng cọc", "x": 400, "y": 35, "page": 149, "group": "core"},
            {"id": "c4_pre", "label": "Cọc BTCT Đúc sẵn", "x": 150, "y": 145, "page": 149, "group": "pre"},
            {"id": "c4_drive", "label": "Đóng búa (Gersevanov / Chối)", "x": 70, "y": 250, "page": 156, "group": "pre"},
            {"id": "c4_press", "label": "Ép tĩnh & Rung hạ cọc", "x": 230, "y": 250, "page": 173, "group": "pre"},
            {"id": "c4_bored", "label": "Cọc Khoan Nhồi (Trọng điểm)", "x": 450, "y": 145, "page": 188, "group": "bored"},
            {"id": "c4_seq", "label": "Casing -> Khoan -> Bentonite -> Thổi rửa", "x": 370, "y": 250, "page": 195, "group": "bored"},
            {"id": "c4_conc", "label": "Hạ lồng thép -> Tremie -> Kiểm tra", "x": 540, "y": 250, "page": 201, "group": "bored"},
            {"id": "c4_steel", "label": "Cọc Thép (H, I, Ống)", "x": 700, "y": 145, "page": 211, "group": "steel"},
            {"id": "c4_ndt", "label": "Siêu âm / PIT / PDA / Osterberg", "x": 695, "y": 250, "page": 206, "group": "bored"},
        ],
        "edges": [
            {"from": "c4_root", "to": "c4_pre", "label": "chế tạo-cẩu 0.21L"},
            {"from": "c4_pre", "to": "c4_drive", "label": "động năng"},
            {"from": "c4_pre", "to": "c4_press", "label": "đô thị êm"},
            {"from": "c4_root", "to": "c4_bored", "label": "tải lớn 75-4000T"},
            {"from": "c4_bored", "to": "c4_seq", "label": "tạo lỗ"},
            {"from": "c4_bored", "to": "c4_conc", "label": "bê tông ngập ống 1-3m"},
            {"from": "c4_bored", "to": "c4_ndt", "label": "kiểm soát khuyết tật"},
            {"from": "c4_root", "to": "c4_steel", "label": "chống ăn mòn"},
        ],
    },
    5: {
        "title": "Sơ đồ tư duy Chương 5: Giải pháp Bảo vệ Hố móng",
        "nodes": [
            {"id": "c5_root", "label": "Bảo vệ Hố móng", "x": 400, "y": 35, "page": 216, "group": "core"},
            {"id": "c5_slope", "label": "Đào mái dốc & Rào chắn", "x": 115, "y": 145, "page": 216, "group": "slope"},
            {"id": "c5_wall", "label": "Tường vây thẳng đứng", "x": 340, "y": 145, "page": 223, "group": "wall"},
            {"id": "c5_sheet", "label": "Cừ thép Larsen / Cừ BT DƯL", "x": 225, "y": 250, "page": 225, "group": "wall"},
            {"id": "c5_barr", "label": "Cọc giao nhau / Tường Barrette", "x": 385, "y": 250, "page": 231, "group": "wall"},
            {"id": "c5_brace", "label": "Giằng chống & Neo đất", "x": 565, "y": 145, "page": 233, "group": "brace"},
            {"id": "c5_top", "label": "Strut / Neo đất / Top-Down", "x": 555, "y": 250, "page": 236, "group": "brace"},
            {"id": "c5_seal", "label": "Bịt đáy chống đẩy bục (Tremie)", "x": 725, "y": 145, "page": 270, "group": "seal"},
            {"id": "c5_case", "label": "Tình huống hố sâu 5m đô thị", "x": 725, "y": 250, "page": 272, "group": "seal"},
        ],
        "edges": [
            {"from": "c5_root", "to": "c5_slope", "label": "mặt bằng rộng"},
            {"from": "c5_root", "to": "c5_wall", "label": "đô thị hẹp"},
            {"from": "c5_wall", "to": "c5_sheet", "label": "công thức 5.1-5.9"},
            {"from": "c5_wall", "to": "c5_barr", "label": "độ cứng cao"},
            {"from": "c5_root", "to": "c5_brace", "label": "truyền áp lực ngang"},
            {"from": "c5_brace", "to": "c5_top", "label": "hạn chế chuyển vị"},
            {"from": "c5_root", "to": "c5_seal", "label": "mực nước ngầm cao"},
            {"from": "c5_seal", "to": "c5_case", "label": "vận dụng tổng hợp"},
        ],
    },
    6: {
        "title": "Sơ đồ tư duy Chương 6: Công nghệ số & Công trường Thông minh",
        "nodes": [
            {"id": "c6_root", "label": "Công trường Nền móng Số", "x": 400, "y": 35, "page": 274, "group": "core"},
            {"id": "c6_bim", "label": "BIM 3D / 4D / Clash Detection", "x": 150, "y": 145, "page": 278, "group": "bim"},
            {"id": "c6_plaxis", "label": "PLAXIS FEM (Theo giai đoạn)", "x": 385, "y": 145, "page": 282, "group": "fem"},
            {"id": "c6_iot", "label": "IoT Quan trắc & Cảnh báo sớm", "x": 630, "y": 145, "page": 286, "group": "iot"},
            {"id": "c6_dms", "label": "DMS (Primavera / Aconex / GIS)", "x": 265, "y": 250, "page": 288, "group": "dms"},
            {"id": "c6_twin", "label": "Digital Twin (Bản sao số)", "x": 550, "y": 250, "page": 292, "group": "twin"},
        ],
        "edges": [
            {"from": "c6_root", "to": "c6_bim", "label": "Revit / Navisworks"},
            {"from": "c6_root", "to": "c6_plaxis", "label": "ứng suất-biến dạng"},
            {"from": "c6_root", "to": "c6_iot", "label": "lún, nghiêng, áp lực nước"},
            {"from": "c6_bim", "to": "c6_dms", "label": "hồ sơ số hóa"},
            {"from": "c6_iot", "to": "c6_twin", "label": "cập nhật thời gian thực"},
            {"from": "c6_dms", "to": "c6_twin", "label": "toàn vòng đời"},
        ],
    },
}


def build_three_level_hints(chapter_num: int, question_text: str, pdf_page: int | None, printed_page: int | None) -> tuple[str, str, str]:
    """Generate strict 3-level Socratic hints without EVER revealing complete answers."""
    q_low = question_text.lower()
    pg_ref = f"trang PDF {pdf_page or '?'} (trang in {printed_page or '?'})"
    if chapter_num == 1:
        sec_hint = "Mục 1.1 (Khái niệm & phân loại đất)" if "đất" in q_low and "nền" not in q_low else (
            "Mục 1.2 (Khái niệm nền, nền yếu, nền thấm)" if "nền" in q_low else "Mục 1.3 (Móng nông, móng sâu & lựa chọn loại móng)"
        )
        l1 = f"Đọc lại Chương 1 – {sec_hint}, đối chiếu gần {pg_ref} và các bảng tổng hợp đầu chương."
        l2 = "Xác định tiêu chí phân biệt cốt lõi (cỡ hạt/chỉ tiêu cơ lý đối với đất; bản chất tải trọng so với sức chịu tải đối với nền; điều kiện địa chất & mực nước ngầm đối với móng)."
        l3 = "Xây dựng câu trả lời theo cấu trúc: (1) Định nghĩa khái quát -> (2) Bảng đối chiếu tiêu chí định lượng/định tính từ giáo trình -> (3) Điều kiện vận dụng thực tế."
    elif chapter_num == 2:
        l1 = f"Xem lại Chương 2 ở tiểu mục tương ứng công nghệ được hỏi (Mục 2.1 Đầm nén, 2.2 Thế nền, 2.3 Bấc thấm, 2.4 Cọc cát, 2.5 Cọc tre/tràm, 2.6 Cọc xi măng đất), gần {pg_ref}."
        l2 = "Tập trung vào 4 khía cạnh kỹ thuật: nguyên lý cải thiện đất yếu, loại đất áp dụng/không áp dụng, trình tự thi công chính và chỉ tiêu kiểm tra chất lượng."
        l3 = "Lập sơ đồ khối trình tự thi công hoặc bảng so sánh 2 cột theo tiêu chí: Cơ chế làm việc – Thiết bị – Chiều sâu hiệu quả – Ưu/nhược điểm – Lưu ý hiện trường."
    elif chapter_num == 3:
        l1 = f"Tra cứu Chương 3 (Mục 3.1–3.3 Khoan phụt nền đá & cát sỏi; Mục 3.4 Tường hào bentonite), trước {pg_ref}."
        l2 = "Phân tích rõ sự khác biệt giữa môi trường khe nứt đá (áp lực cao, không cần giữ thành) và nền cát sỏi (cần ống vách/vữa áo/ống măng séc), cũng như cơ chế kiểm soát chất lượng."
        l3 = "Trình bày theo trình tự: (1) Sơ đồ nguyên lý dòng vữa/bentonite -> (2) Các thông số khống chế chính -> (3) Rủi ro sự cố & cách xử lý nêu trong sách."
    elif chapter_num == 4:
        l1 = f"Đọc lại Chương 4 (Mục 4.1 Cọc BTCT đúc sẵn đóng/ép/rung; Mục 4.2 Cọc khoan nhồi; Mục 4.3 Cọc thép), trước {pg_ref}."
        l2 = "Chú ý đối chiếu tác động lên công trình lân cận (chấn động/tiếng ồn), quy trình giữ thành hố khoan, kiểm soát dung dịch bentonite và các biện pháp thử tải/kiểm tra khuyết tật."
        l3 = "Tổ chức bài làm gồm: (1) Bảng hoặc lưu đồ các giai đoạn thi công -> (2) Chỉ tiêu kiểm soát bắt buộc ở từng khâu -> (3) Tình huống sự cố điển hình và hướng xử lý."
    elif chapter_num == 5:
        l1 = f"Xem lại Chương 5 (Mục 5.1–5.2 Phân loại & chống đỡ hố móng; Mục 5.3–5.4 Hạ cừ thép & BT DƯL; Mục 5.5–5.7 Tường barrette, neo đất, bịt đáy), trước {pg_ref}."
        l2 = "Đánh giá đồng thời chiều sâu hố đào, mực nước ngầm, tính chất đất và sự nhạy cảm của công trình lân cận trong đô thị để cân nhắc giải pháp."
        l3 = "Xây dựng lập luận theo 3 bước: (1) Điều kiện bài toán -> (2) So sánh cơ chế chắn giữ & chống thấm của từng phương án -> (3) Kết luận kèm dữ liệu khảo sát cần kiểm tra thêm."
    else:
        l1 = f"Tham khảo Chương 6 (Mục 6.1–6.2 BIM 3D/4D, 6.3 PLAXIS, 6.4 IoT, 6.5 DMS, 6.6 Digital Twin), trước {pg_ref}."
        l2 = "Liên kết vai trò của từng công cụ số trong chuỗi khảo sát – thiết kế – thi công – quan trắc – lưu trữ hồ sơ thi công nền móng."
        l3 = "Trình bày theo vòng đời dự án: Đầu vào dữ liệu -> Mô hình phân tích/giám sát -> Tích hợp DMS-BIM-IoT-GIS -> Giá trị kiểm soát rủi ro và bảo trì."
    return l1, l2, l3


PRACTICE_QUESTIONS = [
    {"ch": 1, "type": "mcq", "prompt": "Theo Mục 1.1.2, thành phần nào trong cấu tạo ba pha của đất đóng vai trò bộ khung chịu lực chính?", "options": {"choices": ["Pha rắn (hạt đất và hữu cơ)", "Pha lỏng (nước tự do)", "Pha khí (không khí trong lỗ rỗng)", "Nước màng mỏng đàn hồi"]}, "answer": "Pha rắn (hạt đất và hữu cơ)", "exp": "Mục 1.1.1.1 nêu rõ phần rắn đóng vai trò bộ khung chịu lực chính của đất.", "ref": "Chương 1, Mục 1.1.2"},
    {"ch": 1, "type": "mcq", "prompt": "Theo Mục 1.2.1.f, nền thấm mạnh có hệ số thấm K thường ở mức nào?", "options": {"choices": ["K > 10⁻³ cm/s", "10⁻⁵ < K < 10⁻³ cm/s", "K < 10⁻⁵ cm/s", "K = 0"]}, "answer": "K > 10⁻³ cm/s", "exp": "Nền thấm mạnh gồm cát vừa đến thô, sỏi cuội có K > 10⁻³ cm/s.", "ref": "Chương 1, Mục 1.2.1.f"},
    {"ch": 1, "type": "true_false", "prompt": "Đúng hay Sai: Nền không chứa đất yếu nhưng tải trọng công trình vượt quá sức chịu tải của nền vẫn được xếp vào nhóm cần xử lý nền yếu.", "options": {"choices": ["Đúng", "Sai"]}, "answer": "Đúng", "exp": "Mục 1.2.2.1 chia nền yếu thành 2 dạng: nền chứa đất yếu và nền không chứa đất yếu nhưng tải trọng vượt sức chịu tải.", "ref": "Chương 1, Mục 1.2.2.1"},
    {"ch": 1, "type": "mcq", "prompt": "Theo Mục 1.2.2.1, giá trị sức chịu nén đặc trưng qu của đất yếu thường là bao nhiêu?", "options": {"choices": ["qu < 100 kN/m²", "100 – 200 kN/m²", "200 – 350 kN/m²", "> 500 kN/m²"]}, "answer": "qu < 100 kN/m²", "exp": "Đất yếu có qu < 100 kN/m², góc ma sát trong φ < 15°, hệ số rỗng e > 1.0.", "ref": "Chương 1, Mục 1.2.2.1"},
    {"ch": 1, "type": "mcq", "prompt": "Trong thiết kế móng cọc, cọc truyền tải trọng chủ yếu nhờ ma sát giữa thân cọc và đất xung quanh (không cắm tới tầng đá/đất cứng) gọi là gì?", "options": {"choices": ["Cọc treo (cọc ma sát)", "Cọc chống", "Móng bè hộp", "Móng băng hai phương"]}, "answer": "Cọc treo (cọc ma sát)", "exp": "Mục 1.3.3.3 phân biệt cọc ma sát (cọc treo) và cọc chống.", "ref": "Chương 1, Mục 1.3.3.3"},
    {"ch": 2, "type": "mcq", "prompt": "Biện pháp đầm nén bề mặt chủ yếu phát huy hiệu quả trong phạm vi chiều sâu nào?", "options": {"choices": ["0,3 đến 2 m", "5 đến 15 m", "15 đến 30 m", "Trên 35 m"]}, "answer": "0,3 đến 2 m", "exp": "Mục 2.1.4.1 nêu đầm bề mặt hiệu quả từ 0,3 đến 2 m từ mặt đất.", "ref": "Chương 2, Mục 2.1.4.1"},
    {"ch": 2, "type": "true_false", "prompt": "Đúng hay Sai: Đầm nện sâu và đầm chấn động sâu đạt hiệu quả rất cao đối với nền đất bùn sét bão hòa dẻo chảy.", "options": {"choices": ["Đúng", "Sai"]}, "answer": "Sai", "exp": "Mục 2.1.4.2 & 2.1.4.3 nêu rõ đầm nện sâu/chấn động sâu hiệu quả cho đất rời dễ thoát nước, không phù hợp đất sét/bùn dẻo.", "ref": "Chương 2, Mục 2.1.4.2–2.1.4.3"},
    {"ch": 2, "type": "mcq", "prompt": "Theo quy định kiểm tra chất lượng cắm bấc thấm (Mục 2.3.1.6), đầu bấc thấm nhô lên trên mặt đệm cát tối thiểu là bao nhiêu?", "options": {"choices": ["20 cm (tối đa 25 cm)", "5 cm", "50 cm", "100 cm"]}, "answer": "20 cm (tối đa 25 cm)", "exp": "Mục 2.3.1.6.c quy định đầu bấc nhô lên tối thiểu 20 cm, tối đa 25 cm.", "ref": "Chương 2, Mục 2.3.1.6"},
    {"ch": 2, "type": "mcq", "prompt": "Trong công nghệ cố kết hút chân không (Mục 2.3.2), khi nền đất yếu có xen kẹp lớp cát thấm nước mạnh cần xử lý thế nào?", "options": {"choices": ["Thi công tường sét hoặc tường bản thép kín khí bao quanh khu vực xử lý", "Bỏ qua không cần màng kín khí", "Tăng chiều dày lớp đất sét trên đỉnh màng", "Dùng búa rung đóng cừ gỗ"]}, "answer": "Thi công tường sét hoặc tường bản thép kín khí bao quanh khu vực xử lý", "exp": "Mục 2.3.2.3 & 2.3.2.6.d hướng dẫn cô lập lớp thấm bằng tường kín khí (tường sét hoặc bản thép).", "ref": "Chương 2, Mục 2.3.2.3"},
    {"ch": 2, "type": "mcq", "prompt": "Điều kiện bắt buộc để cọc tre, cọc tràm đạt tuổi thọ lâu dài (50–60 năm) không bị mục nát là gì?", "options": {"choices": ["Nằm hoàn toàn trong đất ngập nước / luôn ẩm ướt", "Đóng trong đất cát khô thoát nước nhanh", "Thay đổi mực nước ngầm khô – ướt liên tục", "Chỉ dùng ngoài trời không chôn đất"]}, "answer": "Nằm hoàn toàn trong đất ngập nước / luôn ẩm ướt", "exp": "Mục 2.5.1 nhấn mạnh chỉ đóng cọc tre trong đất sét ngập nước thường xuyên.", "ref": "Chương 2, Mục 2.5.1"},
    {"ch": 2, "type": "matching", "prompt": "Ghép cặp công nghệ Jet Grouting với đặc điểm tương ứng (Mục 2.6.3.3):", "options": {"pairs": [{"left": "Công nghệ đơn pha (S)", "right": "Chỉ phun 1 tia vữa, Ø 0,5–0,8 m"}, {"left": "Công nghệ hai pha (D)", "right": "Vữa + tia khí nén bao quanh, Ø 1,2–1,5 m"}, {"left": "Công nghệ ba pha (T)", "right": "Nước + khí cắt đất trước, vữa riêng, Ø tới 3 m"}]}, "answer": {"Công nghệ đơn pha (S)": "Chỉ phun 1 tia vữa, Ø 0,5–0,8 m", "Công nghệ hai pha (D)": "Vữa + tia khí nén bao quanh, Ø 1,2–1,5 m", "Công nghệ ba pha (T)": "Nước + khí cắt đất trước, vữa riêng, Ø tới 3 m"}, "exp": "Xem Mục 2.6.3.3 phân loại công nghệ S, D và T.", "ref": "Chương 2, Mục 2.6.3.3"},
    {"ch": 3, "type": "mcq", "prompt": "Trong khoan phụt tạo màn chống thấm nhiều hàng (Mục 3.2.7.1), trình tự phụt các hàng đúng nguyên tắc là gì?", "options": {"choices": ["Phụt hàng chặn hạ lưu -> hàng chặn thượng lưu -> hàng trung gian -> hàng tim", "Phụt hàng tim trước -> tỏa ra hai biên", "Phụt ngẫu nhiên theo tiến độ máy", "Chỉ phụt một hàng duy nhất"]}, "answer": "Phụt hàng chặn hạ lưu -> hàng chặn thượng lưu -> hàng trung gian -> hàng tim", "exp": "Phụt các hàng chặn biên trước giúp khép kín phạm vi, tránh thất thoát vữa khi phụt hàng tim.", "ref": "Chương 3, Mục 3.2.7.1"},
    {"ch": 3, "type": "mcq", "prompt": "Trong công nghệ khoan phụt nền cát sỏi, bộ phận nào đóng vai trò như van một chiều cho phép phụt lặp lại từng đoạn chọn lọc?", "options": {"choices": ["Ống măng séc kết hợp tampon kép", "Tầng bê tông phản áp", "Ống dẫn bê tông Tremie", "Thanh cừ stop-end"]}, "answer": "Ống măng séc kết hợp tampon kép", "exp": "Mục 3.3.3 mô tả ống măng séc bọc cao su đục lỗ lệch tâm và tampon kép định vị từng đoạn phụt.", "ref": "Chương 3, Mục 3.3.3"},
    {"ch": 3, "type": "incident", "prompt": "Sự cố (Bảng 3.7): Đang phụt vữa qua ống măng séc thấy vữa trào lên dọc bên ngoài ống măng séc theo vữa chèn. Nguyên nhân và cách xử lý đúng?", "options": {"choices": ["Vữa chèn (vữa áo) chưa đạt cường độ hoặc chất lượng kém; cần chèn lại và chờ 7 ngày rồi phụt tiếp", "Do tampon kép hỏng nên chỉ cần tăng áp lực phụt lên gấp đôi", "Bơm nước sạch rửa hào ngay lập tức", "Rút ống măng séc bỏ hố khoan"]}, "answer": "Vữa chèn (vữa áo) chưa đạt cường độ hoặc chất lượng kém; cần chèn lại và chờ 7 ngày rồi phụt tiếp", "exp": "Bảng 3.7 nêu rõ trào ngoài ống măng séc theo vữa chèn -> chèn lại, chờ 7 ngày sau phụt tiếp.", "ref": "Chương 3, Bảng 3.7"},
    {"ch": 3, "type": "mcq", "prompt": "Khi thi công tường hào bentonite (Mục 3.4.1), cao trình dung dịch bentonite trong hào phải duy trì tối thiểu cao hơn mực nước ngầm bao nhiêu?", "options": {"choices": ["90 cm (và thấp hơn đỉnh vách hào ≤ 60 cm)", "10 cm", "30 cm", "300 cm"]}, "answer": "90 cm (và thấp hơn đỉnh vách hào ≤ 60 cm)", "exp": "Mục 3.4.1 quy định cao hơn mực nước ngầm tối thiểu 90 cm để giữ áp lực thủy tĩnh ổn định vách hào.", "ref": "Chương 3, Mục 3.4.1"},
    {"ch": 4, "type": "mcq", "prompt": "Khi cẩu lắp cọc BTCT dài bằng hai điểm cẩu để mômen uốn nhỏ nhất (Mục 4.1.2.2), vị trí điểm cẩu cách hai đầu cọc bằng bao nhiêu?", "options": {"choices": ["0,21 × L", "0,50 × L", "0,10 × L", "0,35 × L"]}, "answer": "0,21 × L", "exp": "Mục 4.1.2.2 quy định 2 điểm cẩu đặt cách hai đầu 0,21 L (cọc ngắn < 10m 1 điểm cẩu đặt cách đầu 0,3 L).", "ref": "Chương 4, Mục 4.1.2.2"},
    {"ch": 4, "type": "incident", "prompt": "Khi đóng cọc BTCT, cọc chưa đạt chiều sâu thiết kế nhưng đã xuất hiện độ chối thiết kế. Đây có thể là hiện tượng gì và xử lý ra sao?", "options": {"choices": ["Chối giả tạo do đất bị dồn ép tạm thời; tạm dừng 3–4 ngày để đất ổn định rồi đóng tiếp", "Cọc đã chạm đá gốc nên dừng nghiệm thu ngay", "Đầu cọc bị toét, cắt bỏ đầu cọc", "Thay bằng cừ Larsen"]}, "answer": "Chối giả tạo do đất bị dồn ép tạm thời; tạm dừng 3–4 ngày để đất ổn định rồi đóng tiếp", "exp": "Mục 4.1.3.5 mô tả hiện tượng chối giả tạo và cách xử lý tạm nghỉ 3–4 ngày.", "ref": "Chương 4, Mục 4.1.3.5"},
    {"ch": 4, "type": "sequence", "prompt": "Sắp xếp đúng trình tự 6 bước chính thi công cọc khoan nhồi phương pháp ướt (Mục 4.2.6):", "options": {"steps": ["Định vị tâm cọc & hạ ống vách (casing)", "Khoan tạo lỗ kết hợp cấp dung dịch bentonite giữ thành", "Kiểm tra kích thước & làm sạch đáy hố khoan (thổi rửa)", "Hạ lồng cốt thép có con kê và ống siêu âm", "Lắp đặt ống đổ bê tông Tremie (ngậm đáy, nút hãm)", "Đổ bê tông liên tục từ dưới lên & rút ống vách"]}, "answer": ["Định vị tâm cọc & hạ ống vách (casing)", "Khoan tạo lỗ kết hợp cấp dung dịch bentonite giữ thành", "Kiểm tra kích thước & làm sạch đáy hố khoan (thổi rửa)", "Hạ lồng cốt thép có con kê và ống siêu âm", "Lắp đặt ống đổ bê tông Tremie (ngậm đáy, nút hãm)", "Đổ bê tông liên tục từ dưới lên & rút ống vách"], "exp": "Trình tự theo các mục 4.2.6.1 đến 4.2.6.9 của giáo trình.", "ref": "Chương 4, Mục 4.2.6"},
    {"ch": 4, "type": "mcq", "prompt": "Trong quá trình đổ bê tông cọc khoan nhồi (Mục 4.2.6.9), miệng dưới ống đổ Tremie luôn phải ngập trong bê tông ít nhất bao nhiêu?", "options": {"choices": ["1 m (không nên sâu quá 3 m; giữ 2–3 m khi rút ống)", "0,1 m", "5 m", "Chạm sát đáy hố"]}, "answer": "1 m (không nên sâu quá 3 m; giữ 2–3 m khi rút ống)", "exp": "Ngập tối thiểu 1 m (duy trì 2–3 m khi rút từng đoạn) để ngăn bentonite lẫn vào bê tông.", "ref": "Chương 4, Mục 4.2.6.9"},
    {"ch": 4, "type": "mcq", "prompt": "Nếu đang đổ bê tông cọc khoan nhồi mà mực dung dịch bentonite trong hố khoan tụt thấp hơn mực nước ngầm, nguy cơ lớn nhất là gì?", "options": {"choices": ["Sụt lở vách thành hố khoan làm lẫn bùn đất vào thân cọc", "Bê tông đông cứng quá nhanh", "Cọc tự động tăng ma sát thành", "Ống siêu âm bị giãn nở"]}, "answer": "Sụt lở vách thành hố khoan làm lẫn bùn đất vào thân cọc", "exp": "Mục 4.2.6.4 yêu cầu mực bentonite luôn cao hơn mực nước ngầm tối thiểu 1,2–1,5 m.", "ref": "Chương 4, Mục 4.2.6.4"},
    {"ch": 5, "type": "mcq", "prompt": "Phương pháp thi công hố đào sâu nào giữ ổn định tường vây bằng chính các bản sàn tầng hầm và đảo ngược trình tự đào từ trên xuống?", "options": {"choices": ["Phương pháp Top-Down", "Đào mái dốc tự nhiên", "Đào hoàn toàn với văng chống gỗ", "Cừ ngàm conson không chống"]}, "answer": "Phương pháp Top-Down", "exp": "Mục 5.2.3.3 trình bày công nghệ Top-Down với ưu điểm khống chế chuyển vị hiệu quả nhất trong đô thị.", "ref": "Chương 5, Mục 5.2.3.3"},
    {"ch": 5, "type": "mcq", "prompt": "Khi thi công tường barrette (Mục 5.5.2.2), thanh cừ stop-end có tác dụng chính là gì?", "options": {"choices": ["Làm ván khuôn mặt cuối tạo khớp nối giữa các tấm tường và lắp băng cản nước", "Dùng để bơm hút nước ngầm", "Thay thế hoàn toàn lồng cốt thép", "Làm sàn công tác cho cần trục"]}, "answer": "Làm ván khuôn mặt cuối tạo khớp nối giữa các tấm tường và lắp băng cản nước", "exp": "Mục 5.5.2.2.d mô tả chức năng thanh cừ stop-end giữa các panel tường barrette.", "ref": "Chương 5, Mục 5.5.2.2"},
    {"ch": 5, "type": "mcq", "prompt": "Cấu tạo neo trong đất điển hình (Hình 5.9) gồm ba phần chính nào?", "options": {"choices": ["Đầu neo – Thân neo (chiều dài tự do) – Bầu neo (chiều dài ngàm)", "Mũi neo – Cánh khuấy – Phễu đổ", "Ống vách – Tampon kép – Vữa áo", "Thanh văng biên – Thanh chống – Kingpost"]}, "answer": "Đầu neo – Thân neo (chiều dài tự do) – Bầu neo (chiều dài ngàm)", "exp": "Mục 5.2.3.2 & Hình 5.9 trình bày 3 phần đầu neo, thân neo (chiều dài tự do bọc nhựa) và bầu neo.", "ref": "Chương 5, Mục 5.2.3.2"},
    {"ch": 5, "type": "true_false", "prompt": "Đúng hay Sai: Chiều dày lớp bê tông bịt đáy tối thiểu có thể nhỏ hơn 0,5 m nếu kết quả tính đẩy nổi cho phép.", "options": {"choices": ["Đúng", "Sai"]}, "answer": "Sai", "exp": "Mục 5.7.2.1 khẳng định dù tính theo công thức nào, chiều dày tối thiểu lớp bê tông bịt đáy cũng không được nhỏ hơn 1 m để đảm bảo chất lượng đổ dưới nước.", "ref": "Chương 5, Mục 5.7.2.1"},
    {"ch": 6, "type": "mcq", "prompt": "Công cụ Navisworks hoặc Solibri trong quy trình BIM thi công nền móng (Mục 6.2.3) chủ yếu giúp giải quyết vấn đề gì?", "options": {"choices": ["Kiểm tra xung đột (Clash Detection) giữa cọc/tường vây và hạ tầng ngầm trước thi công", "Tính toán lượng mất nước Lugeon", "Thay thế thí nghiệm nén tĩnh hiện trường", "Điều khiển búa đóng cọc tự động"]}, "answer": "Kiểm tra xung đột (Clash Detection) giữa cọc/tường vây và hạ tầng ngầm trước thi công", "exp": "Mục 6.2.3 mô tả Clash Detection phát hiện va chạm cọc với cống, ống nước, tuyến điện ngầm.", "ref": "Chương 6, Mục 6.2.3"},
    {"ch": 6, "type": "mcq", "prompt": "Loại cảm biến nào được dùng để đo áp lực nước lỗ rỗng và dao động mực nước ngầm trong hệ thống quan trắc IoT (Mục 6.4.2)?", "options": {"choices": ["Piezometer điện tử", "Búa gõ PET", "Ống siêu âm D60", "Con kê bê tông"]}, "answer": "Piezometer điện tử", "exp": "Mục 6.4.2 nêu rõ piezometer điện tử đo áp lực nước lỗ rỗng để cảnh báo trồi đáy hoặc chưa cố kết.", "ref": "Chương 6, Mục 6.4.2"},
    {"ch": 6, "type": "mcq", "prompt": "Trong hệ thống tích hợp quản lý thi công nền móng (Bảng 6.1), thành phần nào chịu trách nhiệm định vị các cấu kiện và hồ sơ lên bản đồ số công trường?", "options": {"choices": ["GIS", "Plaxis", "DMS", "ERP"]}, "answer": "GIS", "exp": "Bảng 6.1 phân định: BIM gắn tài liệu vào cấu kiện 3D, IoT nhận dữ liệu đo, GIS định vị lên bản đồ số công trường.", "ref": "Chương 6, Bảng 6.1"},
]


SIMULATIONS_CATALOG = [
    {
        "slug": "ch1-three-phase-soil-foundations",
        "title": "Chương 1: Cấu tạo ba pha của đất & Truyền tải trọng các loại móng",
        "chapter_number": 1,
        "simulation_level": 2,
        "level_badge": "Cấp 2 – Mô hình kết hợp tính toán quan hệ pha",
        "description": "Quan sát cấu trúc hạt đất (pha rắn), nước lỗ rỗng (pha lỏng) và không khí (pha khí) thay đổi theo độ rỗng e và độ ẩm w; so sánh móng đơn, móng băng, móng bè và móng sâu.",
        "simplification_note": "Hình học hạt đất biểu diễn ở quy mô vĩ mô minh họa nguyên lý; tính toán e, n, Sr, γd dùng công thức cơ học đất chuẩn.",
        "source_ref": "Chương 1, Mục 1.1.2 & 1.3 (PDF tr. 2–23)",
        "steps": [
            {"step_index": 1, "title": "Cấu tạo 3 pha của đất tự nhiên", "purpose": "Nhận diện bộ khung hạt rắn, nước và không khí", "tasks": ["Quan sát tỷ lệ thể tích pha rắn, lỏng, khí", "Điều chỉnh độ rỗng e và độ ẩm w"], "equipment_used": ["Mô hình mẫu đất 3 pha"], "qc_checks": ["Độ bão hòa Sr ∈ [0, 100%]"], "technical_notes": "Khi đất bão hòa Sr → 100%, nước lấp đầy khe rỗng.", "source_ref": "Mục 1.1.2"},
            {"step_index": 2, "title": "Phân loại nền yếu & nền thấm", "purpose": "Phân biệt nguy cơ lún cố kết và nguy cơ xói ngầm", "tasks": ["So sánh đất yếu bão hòa (e > 1) và cát sỏi thấm mạnh (K > 10⁻³ cm/s)"], "equipment_used": ["Mặt cắt địa tầng"], "qc_checks": ["qu < 100 kN/m²", "Hệ số thấm K"], "technical_notes": "Hai bài toán xử lý nền khác bản chất nhau.", "source_ref": "Mục 1.2.2"},
            {"step_index": 3, "title": "Truyền tải trọng móng nông vs móng sâu", "purpose": "So sánh vùng ảnh hưởng ứng suất dưới móng đơn, băng, bè và móng cọc", "tasks": ["Bật cắt lớp địa tầng", "So sánh áp lực đáy móng nông và mũi/thân cọc"], "equipment_used": ["Móng đơn/băng/bè/cọc"], "qc_checks": ["Kiểm tra lớp đất chịu lực"], "technical_notes": "Móng sâu truyền tải qua tầng đất yếu xuống tầng cứng.", "source_ref": "Mục 1.3.2–1.3.3"},
        ],
        "parameters": [
            {"name": "void_ratio", "label": "Hệ số rỗng e", "unit": "-", "min": 0.35, "max": 2.0, "default": 1.15},
            {"name": "moisture_pct", "label": "Độ ẩm w", "unit": "%", "min": 5.0, "max": 65.0, "default": 38.0},
            {"name": "foundation_type", "label": "Loại móng (1:Đơn, 2:Băng, 3:Bè, 4:Cọc)", "unit": "-", "min": 1, "max": 4, "default": 4},
        ],
    },
    {
        "slug": "ch2-pvd-preloading-vacuum",
        "title": "Chương 2: Bấc thấm kết hợp gia tải trước & Cố kết chân không",
        "chapter_number": 2,
        "simulation_level": 2,
        "level_badge": "Cấp 2 – Mô phỏng trình tự + Hansbo cố kết",
        "description": "Mô phỏng đầy đủ các giai đoạn: trải vải địa phân cách, đắp đệm cát thoát nước ngang, cắm bấc thấm qua trục tâm, lắp ống lọc ngang, phủ màng kín khí/khối gia tải và quan trắc lún.",
        "simplification_note": "Mũi tên thoát nước minh họa định tính hướng dòng thấm vào bấc; đường cong cố kết dùng mô hình Hansbo đơn giản.",
        "source_ref": "Chương 2, Mục 2.3.1 & 2.3.2 (PDF tr. 45–68)",
        "steps": [
            {"step_index": 1, "title": "Chuẩn bị mặt bằng & trải vải địa kỹ thuật", "purpose": "Tạo lớp phân cách giữa nền đất yếu và tầng đệm cát", "tasks": ["Phát quang, bóc hữu cơ", "Trải và may nối vải địa kỹ thuật"], "equipment_used": ["Máy ủi nhẹ, máy may vải địa"], "qc_checks": ["Thời gian phủ kín vải ≤ 7 ngày", "Lớp đắp đầu tiên ≥ 300 mm"], "technical_notes": "Không cho xe thi công chạy trực tiếp lên vải.", "source_ref": "Mục 2.3.1.5.d"},
            {"step_index": 2, "title": "Đắp tầng đệm cát thoát nước ngang", "purpose": "Tạo mặt bằng làm việc cho máy cắm bấc và dẫn nước thoát ra ngoài", "tasks": ["Đắp cát trung/thô dày 0,5–0,6 m theo lớp 25–30 cm"], "equipment_used": ["Máy ủi, lu rung"], "qc_checks": ["Độ chặt K đệm cát", "Kiểm tra hạt cát mỗi 500 m³"], "technical_notes": "Chiều dày đệm cát không nhỏ hơn thiết kế.", "source_ref": "Mục 2.3.1.5.e"},
            {"step_index": 3, "title": "Định vị lưới & cắm bấc thấm đứng", "purpose": "Tạo đường thoát nước đứng rút ngắn đường thấm trong tầng đất yếu", "tasks": ["Định vị lưới tam giác/vuông (0,8–1,5 m)", "Gắn đầu neo thép gấp 30 cm", "Cắm trục tâm tốc độ 0,15–0,6 m/s"], "equipment_used": ["Máy cắm bấc thấm gắn trên cần cẩu/máy đào"], "qc_checks": ["Sai lệch vị trí ≤ 15 cm", "Độ lệch thẳng đứng ≤ 5 cm", "Đầu bấc nhô 20–25 cm"], "technical_notes": "Không cắm xuyên vào tầng cát chứa nước có áp bên dưới.", "source_ref": "Mục 2.3.1.5.f & 2.3.1.6.c"},
            {"step_index": 4, "title": "Lắp ống lọc ngang, màng kín khí & gia tải / hút chân không", "purpose": "Tăng ứng suất hữu hiệu ép nước lỗ rỗng thoát ra ngoài", "tasks": ["Lắp ống thu nước & đồng hồ đo áp", "Hàn kép màng kín khí / Đắp gia tải từng lớp", "Quan trắc lún & chuyển vị ngang"], "equipment_used": ["Bơm chân không ≥ 85 kPa, máy hàn màng, mốc quan trắc"], "qc_checks": ["Áp lực chân không 70–80 kPa", "Lún ≤ 10 mm/ngày đêm", "Chuyển vị ngang ≤ 5 mm/ngày đêm"], "technical_notes": "Kiểm tra rò rỉ màng ngay nếu đồng hồ tụt áp.", "source_ref": "Mục 2.3.2.6"},
            {"step_index": 5, "title": "Đạt độ cố kết & dỡ tải", "purpose": "Bàn giao nền ổn định cho thi công móng công trình", "tasks": ["Kiểm tra độ cố kết đạt yêu cầu", "Tháo bơm/dỡ tải từng lớp"], "equipment_used": ["Thiết bị quan trắc lún, thí nghiệm xuyên/cắt cánh kiểm tra"], "qc_checks": ["Độ cố kết thực tế đạt thiết kế"], "technical_notes": "Không dỡ tải đột ngột cục bộ.", "source_ref": "Mục 2.3.1.5.j"},
        ],
        "parameters": [
            {"name": "spacing_m", "label": "Khoảng cách bấc thấm S", "unit": "m", "min": 0.8, "max": 1.6, "default": 1.1},
            {"name": "vacuum_kpa", "label": "Áp suất chân không", "unit": "kPa", "min": 0.0, "max": 85.0, "default": 75.0},
            {"name": "surcharge_m", "label": "Chiều cao đất đắp gia tải", "unit": "m", "min": 0.0, "max": 6.0, "default": 2.5},
        ],
    },
    {
        "slug": "ch2-soil-cement-dsm-vs-jet",
        "title": "Chương 2: Cọc xi măng đất (Khoan trộn sâu CDM vs Phụt vữa áp lực cao Jet Grouting)",
        "chapter_number": 2,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Minh họa nguyên lý & So sánh công nghệ",
        "description": "Trực quan hóa cấu tạo cần khoan/cánh trộn (CDM) so với đầu phun áp lực cao 200–400 atm (Jet Grouting S/D/T) qua 4 giai đoạn: định vị -> khoan xuống -> phun trộn -> hình thành cọc.",
        "simplification_note": "Đường kính vùng trộn minh họa tỷ lệ tương đối giữa khoan trộn cơ học (0,6–1,0 m) và Jet Grouting S/D/T (0,5–3,0 m).",
        "source_ref": "Chương 2, Mục 2.6 (PDF tr. 86–98)",
        "steps": [
            {"step_index": 1, "title": "Định vị tim cọc & lắp trạm vữa", "purpose": "Chuẩn bị mặt bằng và định lượng chất kết dính", "tasks": ["Định vị lưới cọc", "Trộn vữa xi măng (250–350 kg/m³, N/X 60–120%)"], "equipment_used": ["Silo xi măng, trạm bơm, máy khoan trộn / máy Jet Grouting"], "qc_checks": ["Độ thẳng đứng cần khoan"], "technical_notes": "Ghi chép nhật ký khoan trộn chi tiết.", "source_ref": "Mục 2.6.1"},
            {"step_index": 2, "title": "Khoan xuống cắt tơi đất tại chỗ", "purpose": "Phá vỡ kết cấu đất nguyên trạng đến cao trình đáy cọc", "tasks": ["Xoay ấn cần khoan tới đáy thiết kế (tối đa 20–35 m)"], "equipment_used": ["Cần khoan, cánh khuấy / mũi khoan xói"], "qc_checks": ["Chiều sâu đáy cọc", "Tốc độ hạ cần"], "technical_notes": "Đất không bị lấy lên khỏi hố khoan trong CDM.", "source_ref": "Mục 2.6.2"},
            {"step_index": 3, "title": "Phụt vữa & rút cần tạo thân cọc", "purpose": "Hòa trộn đồng đều chất kết dính với đất", "tasks": ["Bơm vữa qua lòng cần (CDM) hoặc tia siêu cao áp ≥ 100 m/s (Jet)", "Vừa xoay vừa nâng cần đều", "Dừng phun cách mặt đất 0,5–1,5 m (CDM)"], "equipment_used": ["Bơm vữa áp lực cao, máy nén khí (D/T)"], "qc_checks": ["Áp lực, lưu lượng, tốc độ rút cần", "Mẫu bùn trào ngược (Jet)"], "technical_notes": "Jet Grouting theo nguyên lý từ dưới lên; kiểm soát trào ngược bảo vệ công trình ngầm lân cận.", "source_ref": "Mục 2.6.2 & 2.6.3.6"},
            {"step_index": 4, "title": "Hình thành cọc & kiểm tra cường độ", "purpose": "Xác nhận độ đồng nhất và sức chịu tải soilcrete", "tasks": ["Dưỡng hộ 28 ngày", "Khoan lấy lõi / xuyên cắt thuận-nghịch"], "equipment_used": ["Thiết bị khoan lõi, đầu dò xuyên cắt"], "qc_checks": ["Cường độ nén sau 28 ngày", "Độ chồng tiếp tường cọc"], "technical_notes": "Lưu ý đất nhiều axit humic làm chậm ninh kết.", "source_ref": "Mục 2.6.4"},
        ],
        "parameters": [
            {"name": "method_mode", "label": "Công nghệ (1:CDM, 2:Jet-S, 3:Jet-D, 4:Jet-T)", "unit": "-", "min": 1, "max": 4, "default": 1},
            {"name": "diameter_m", "label": "Đường kính cọc", "unit": "m", "min": 0.5, "max": 2.5, "default": 0.8},
        ],
    },
    {
        "slug": "ch2-other-soft-ground-methods",
        "title": "Chương 2: Tổng hợp Đầm nén (Mặt/Nện/Chấn động), Thế nền & Cọc Cát/Tre/Tràm",
        "chapter_number": 2,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – So sánh đa phương pháp xử lý nền yếu",
        "description": "Chuyển đổi trực quan giữa 7 phương pháp nền yếu còn lại trong Chương 2: Đầm nén bề mặt, Đầm nện sâu (thả tạ 5–20m), Đầm chấn động sâu, Thế nền đệm cát/vải địa, Cọc cát, Cọc tre và Cọc tràm.",
        "simplification_note": "Minh họa mặt cắt địa chất trước và sau xử lý kèm vùng ảnh hưởng và điều kiện mực nước ngầm cho cọc tre/tràm.",
        "source_ref": "Chương 2, Mục 2.1, 2.2, 2.4, 2.5 (PDF tr. 26–85)",
        "steps": [
            {"step_index": 1, "title": "Chọn công nghệ theo loại đất & chiều dày yếu", "purpose": "Hiểu lý do chọn đúng phương pháp", "tasks": ["Đất rời dùng đầm rung/nện sâu; đất yếu nông ≤ 2–5m dùng thế nền/cọc tre-tràm; sét bão hòa dày dùng cọc cát"], "equipment_used": ["Lu rung, tạ nện sâu, đầu rung sâu, máy đào, ống vách cọc cát"], "qc_checks": ["Thí nghiệm SPT, tỷ trọng, xuyên tĩnh"], "technical_notes": "Cọc tre/tràm bắt buộc nằm trong đất ngập nước.", "source_ref": "Mục 2.1–2.5"},
        ],
        "parameters": [
            {"name": "tech_index", "label": "Phương pháp (1:Mặt, 2:Nện, 3:Rung, 4:Thế nền, 5:Cọc cát, 6:Cọc tre/tràm)", "unit": "-", "min": 1, "max": 6, "default": 2},
        ],
    },
    {
        "slug": "ch3-grout-curtain-sleeve-pipe",
        "title": "Chương 3: Màn chống thấm đập thủy lợi, Ống măng séc & Tường hào Bentonite",
        "chapter_number": 3,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Nguyên lý dòng thấm & cấu tạo thiết bị",
        "description": "Mô hình mặt cắt đập thủy lợi trên nền đá nứt nẻ / cát sỏi, lắp ráp tách lớp ống măng séc & tampon kép, đường đi của vữa, tường hào bentonite và so sánh đường thấm trước/sau xử lý.",
        "simplification_note": "Đường dòng thấm hiển thị định tính sự kéo dài đường thấm và giảm gradient thủy lực sau màn chống thấm (không phải lời giải FEM).",
        "source_ref": "Chương 3, Mục 3.2 – 3.4 (PDF tr. 100–148)",
        "steps": [
            {"step_index": 1, "title": "Hiện trạng thấm trước xử lý", "purpose": "Nhận diện nguy cơ mất nước, áp lực đẩy ngược và xói ngầm", "tasks": ["Quan sát dòng thấm ngắn đi thẳng qua khe nứt/cát sỏi dưới đáy đập"], "equipment_used": ["Đập & nền đá nứt nẻ / cát sỏi"], "qc_checks": ["Đánh giá lượng mất nước đơn vị q (Lugeon)"], "technical_notes": "Gradient ra lớn gây xói ngầm chân đập.", "source_ref": "Mục 3.1"},
            {"step_index": 2, "title": "Khoan tạo lỗ & tạo tầng phản áp / vữa áo", "purpose": "Chuẩn bị lỗ khoan ổn định chịu áp lực phụt", "tasks": ["Đổ bê tông phản áp ≥ 0,6 m (nền đá) hoặc hạ ống vách + ống măng séc + bơm vữa áo (nền cát sỏi)"], "equipment_used": ["Máy khoan KC50/xoay, ống chèn, ống măng séc Ø60-70mm"], "qc_checks": ["Sai lệch hố khoan ≤ 0,1 m", "Cường độ vữa áo ~ 7,5 kG/cm²"], "technical_notes": "Bố trí các hàng khoan so le hình hoa mai.", "source_ref": "Mục 3.2.6 & 3.3.4"},
            {"step_index": 3, "title": "Phụt vữa từng đợt (Phụt 1 chiều / Tuần hoàn / Tampon kép)", "purpose": "Khép kín dần màn chống thấm từ biên vào tim", "tasks": ["Phụt hàng biên trước -> hàng tim sau", "Dùng tampon kép phá vỡ vữa áo phụt từ dưới lên trong cát sỏi"], "equipment_used": ["Máy trộn, máy bơm áp lực ≥ 1,5–2× Ptk, tampon kép"], "qc_checks": ["Áp lực Pcp = P0 + P·Z", "Điều kiện dừng phụt (độ chối 30 phút)"], "technical_notes": "Theo dõi trào vữa để xử lý kịp thời theo Bảng 3.7.", "source_ref": "Mục 3.2.7 & 3.3.7"},
            {"step_index": 4, "title": "Hình thành màn chống thấm & kiểm tra sau 28 ngày", "purpose": "Kéo dài đường thấm, giảm áp lực đẩy ngược", "tasks": ["So sánh đường thấm trước/sau", "Khoan ép nước (nền đá) hoặc đổ/múc nước (nền cát sỏi)"], "equipment_used": ["Hố khoan kiểm tra 5–10% tổng chiều dài"], "qc_checks": ["Lượng mất nước đơn vị sau phụt đạt chuẩn thiết kế"], "technical_notes": "Tuyệt đối không ép nước áp lực cao trong nền cát sỏi đã phụt.", "source_ref": "Mục 3.2.10 & 3.3.10"},
        ],
        "parameters": [
            {"name": "curtain_mode", "label": "Chế độ (1:Nền đá nứt nẻ, 2:Ống măng séc cát sỏi, 3:Tường hào Bentonite)", "unit": "-", "min": 1, "max": 3, "default": 1},
            {"name": "grout_progress", "label": "Mức độ khép kín màn (%)", "unit": "%", "min": 0, "max": 100, "default": 100},
        ],
    },
    {
        "slug": "ch4-bored-pile-construction",
        "title": "Chương 4 (Trọng điểm): Thi công Cọc khoan nhồi & Kiểm tra chất lượng",
        "chapter_number": 4,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Mô hình công trường 3D chuẩn & Blender Pipeline",
        "description": "Dự án 3D trọng điểm mô phỏng trọn vẹn dây chuyền cọc khoan nhồi phương pháp ướt: máy khoan gầu xoay, ống vách/ống bao, dung dịch bentonite giữ thành, thổi rửa đáy, hạ lồng thép + ống siêu âm, tổ hợp ống Tremie & đổ bê tông dâng.",
        "simplification_note": "Kích thước thiết bị và trình tự 9 giai đoạn tuân thủ Mục 4.2.6 giáo trình; mặt cắt dọc cho phép quan sát trực tiếp đáy hố khoan, lồng thép và ống tremie.",
        "source_ref": "Chương 4, Mục 4.2.6 – 4.2.8 (PDF tr. 188–211)",
        "steps": [
            {"step_index": 1, "title": "Chuẩn bị mặt bằng & định vị tim cọc", "purpose": "Chuyển tọa độ thiết kế ra thực địa an toàn", "tasks": ["Kiểm tra hạ tầng ngầm", "Lập lưới mốc định vị cố định có rào chắn"], "equipment_used": ["Máy toàn đạc, mốc bê tông"], "qc_checks": ["Vị trí tâm cọc đúng tọa độ"], "technical_notes": "Chú ý khoảng cách thi công cọc liền kề ≥ 5D trong ngày hoặc ≥ 3D sau 24h.", "source_ref": "Mục 4.2.6.1"},
            {"step_index": 2, "title": "Khoan mồi & hạ ống vách (Casing) + ống bao", "purpose": "Định vị dẫn hướng và giữ ổn định miệng hố khoan", "tasks": ["Hạ ống thép dày 15–20 mm dài 4–6 m nhô cao ~0,6 m", "Lắp ống bao cao hơn 10–15 cm lắp ống thu hồi bentonite"], "equipment_used": ["Máy khoan xoay, búa rung/kích ép, ống vách"], "qc_checks": ["Độ thẳng đứng ống vách ≤ 1%", "Sai số vị trí"], "technical_notes": "Chèn chặt đất sét quanh ống vách chống mất dung dịch.", "source_ref": "Mục 4.2.6.2"},
            {"step_index": 3, "title": "Khoan tạo lỗ & cấp dung dịch giữ thành Bentonite", "purpose": "Tạo hố khoan tới độ sâu thiết kế không sập vách", "tasks": ["Khoan xoay tốc độ 20–30 vòng/phút", "Kéo gầu từ từ 0,3–0,5 m/s tránh hiệu ứng piston", "Bơm bentonite giữ mực cao hơn MNN ≥ 1,2–1,5 m"], "equipment_used": ["Máy khoan gầu/guồng xoắn, trạm trộn & lắng lọc bentonite"], "qc_checks": ["γ = 1,05–1,2", "Hàm lượng cát < 6%", "Độ nhớt 18–45s", "pH 7–9"], "technical_notes": "Kiểm tra địa tầng thực tế mỗi 2m khoan.", "source_ref": "Mục 4.2.6.3–4.2.6.4"},
            {"step_index": 4, "title": "Kiểm tra kích thước & thổi rửa làm sạch hố khoan", "purpose": "Loại bỏ cặn lắng thô/mịn trước khi hạ thép", "tasks": ["Đo chiều sâu bằng quả dọi", "Thổi rửa khí nén 4–8 at trong 20–30 phút"], "equipment_used": ["Quả dọi, đầu đo đường kính giếng, máy nén khí"], "qc_checks": ["Sai số độ sâu ± 10 cm", "Cặn lắng đáy ≤ 10 cm", "pH đáy 9–12"], "technical_notes": "Cặn đáy dày sẽ gây lún dư và giảm sức chống mũi cọc.", "source_ref": "Mục 4.2.6.5–4.2.6.6"},
            {"step_index": 5, "title": "Hạ lồng cốt thép & ống kiểm tra siêu âm", "purpose": "Bố trí cốt thép chịu lực và kênh đo siêu âm thân cọc", "tasks": ["Hạ từng đoạn lồng thép có con kê Ø15 cm (lớp bảo vệ 5–7 cm)", "Buộc ống siêu âm Ø40–60 mm chạm đáy lồng, nhô đầu cọc ≥ 20 cm"], "equipment_used": ["Cần trục bánh xích, đòn cẩu, giá đỡ miệng ống vách"], "qc_checks": ["Vòng đai gia cường 1,5–2m", "Không va chạm vách hố"], "technical_notes": "Neo giữ 6–8 thanh chủ chống đẩy nổi lồng thép khi đổ bê tông.", "source_ref": "Mục 4.2.6.7"},
            {"step_index": 6, "title": "Tổ hợp ống đổ bê tông (Tremie)", "purpose": "Dẫn bê tông xuống đáy hố kín khít không lẫn bentonite", "tasks": ["Lắp các đoạn ống Ø25–30 cm nối kín", "Đặt đáy ống cách đáy hố ≥ 60 cm", "Đặt nút hãm xốp/cao su dưới phễu"], "equipment_used": ["Ống tremie, giá đỡ bản lề, phễu đổ"], "qc_checks": ["Độ kín mối nối", "Kiểm tra lại cặn lắng"], "technical_notes": "Nút hãm ngăn bê tông mẻ đầu tiếp xúc bentonite.", "source_ref": "Mục 4.2.6.8"},
            {"step_index": 7, "title": "Đổ bê tông liên tục & rút ống vách", "purpose": "Đẩy bê tông từ dưới lên hoàn thiện thân cọc liền khối", "tasks": ["Đổ bê tông độ sụt 18 ± 1 cm, tốc độ ~0,6 m³/phút", "Giữ miệng ống luôn ngập 1–3 m trong bê tông", "Đổ vượt cao độ thiết kế 1–1,5 m rồi rút ống vách"], "equipment_used": ["Xe trộn bê tông, cần trục rút ống"], "qc_checks": ["Độ sụt từng xe", "Đúc 3–6 mẫu thử nén", "Thời gian đổ ≤ 4–5 giờ"], "technical_notes": "T0 ninh kết phải dài hơn thời gian rút ống.", "source_ref": "Mục 4.2.6.9"},
            {"step_index": 8, "title": "Kiểm tra chất lượng sau thi công (Siêu âm / PIT / PDA / Osterberg)", "purpose": "Đánh giá tính toàn vẹn thân cọc và sức chịu tải", "tasks": ["Quét siêu âm qua ống thăm dò", "Thử biến dạng nhỏ PIT/PET, biến dạng lớn PDA hoặc nén tĩnh"], "equipment_used": ["Đầu dò siêu âm, máy PIT, PDA, hộp kích Osterberg"], "qc_checks": ["Phát hiện rỗ, thắt eo, đứt đoạn", "Sức chịu tải đạt ≥ 2× Ptk khi thử tĩnh"], "technical_notes": "Nếu tắc ống tremie trong khi đổ phải xử lý ngay và kiểm tra siêu âm/PIT 100%.", "source_ref": "Mục 4.2.7.3 & 4.2.8"},
        ],
        "parameters": [
            {"name": "pile_diameter_m", "label": "Đường kính cọc D", "unit": "m", "min": 0.6, "max": 2.0, "default": 1.0},
            {"name": "pile_length_m", "label": "Chiều dài cọc L", "unit": "m", "min": 15.0, "max": 60.0, "default": 32.0},
            {"name": "casing_length_m", "label": "Chiều dài ống vách", "unit": "m", "min": 4.0, "max": 10.0, "default": 6.0},
        ],
    },
    {
        "slug": "ch4-precast-driven-press-steel",
        "title": "Chương 4: Cọc BTCT đúc sẵn (Đóng / Ép tĩnh / Rung) & Cọc Thép",
        "chapter_number": 4,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – So sánh đóng, ép tĩnh, rung & nối cọc",
        "description": "Minh họa máy đóng cọc búa Diezen/Thủy lực, máy ép cọc đối trọng kích kép, búa rung hạ cọc, sơ đồ cẩu 2 điểm 0.21L, mối nối hàn bản mã và cọc ống thép.",
        "simplification_note": "So sánh định tính độ rung động, phạm vi áp dụng đô thị và cơ chế truyền lực của búa đóng so với kích ép tĩnh.",
        "source_ref": "Chương 4, Mục 4.1 & 4.3 (PDF tr. 149–187 & 211–215)",
        "steps": [
            {"step_index": 1, "title": "Chế tạo, vận chuyển & cẩu lắp (0,21L)", "purpose": "Tránh nứt gãy cọc trước khi hạ", "tasks": ["Cẩu tại 2 điểm 0,21L (cọc dài) hoặc 0,3L (cọc ngắn < 10m)"], "equipment_used": ["Cần trục, xe rơ-moóc có 2 con kê"], "qc_checks": ["Lớp bảo vệ ≥ 3 cm", "Không nứt vỡ"], "technical_notes": "Tháo cốp pha khi bê tông đạt ≥ 25% cường độ.", "source_ref": "Mục 4.1.2"},
            {"step_index": 2, "title": "Hạ cọc (Đóng búa / Ép thủy lực / Búa rung) & Nối hàn", "purpose": "Đưa cọc tới độ sâu và độ chối / lực ép thiết kế", "tasks": ["Theo dõi bằng 2 máy kinh vĩ vuông góc", "Hàn nối bản mã cách mặt đất ~50 cm"], "equipment_used": ["Giá búa, búa Diezen/Thủy lực, dàn ép đối trọng, búa rung"], "qc_checks": ["Độ nghiêng ≤ 1/75–1/100 (đóng) hoặc bệ ép ≤ 0,5%", "Độ chối / Pep cuối"], "technical_notes": "Ép tĩnh phù hợp đô thị xây chen chống rung.", "source_ref": "Mục 4.1.3–4.1.5"},
        ],
        "parameters": [
            {"name": "install_mode", "label": "Phương pháp (1:Đóng búa, 2:Ép tĩnh đối trọng, 3:Búa rung, 4:Cọc thép)", "unit": "-", "min": 1, "max": 4, "default": 2},
        ],
    },
    {
        "slug": "ch5-deep-excavation-urban",
        "title": "Chương 5: Công trường Hố móng Đô thị & Bảo vệ Công trình lân cận",
        "chapter_number": 5,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Mô hình tương tác công trường đô thị",
        "description": "Mô hình 3D khu đô thị gồm lớp đất, mực nước ngầm, công trình nhà dân 12 tầng / nhà liền kề, đường giao thông, hố đào theo giai đoạn và các hệ chống đỡ: Mái dốc, Cừ Larsen + Hệ giằng chống (Strut), Tường Barrette, Neo đất và Bê tông bịt đáy.",
        "simplification_note": "Minh họa hình học, trình tự thi công và nguy cơ chuyển vị/thấm; không thay thế tính toán ổn định địa kỹ thuật chuyên sâu.",
        "source_ref": "Chương 5, Mục 5.1 – 5.7 (PDF tr. 216–273)",
        "steps": [
            {"step_index": 1, "title": "Hiện trạng công trường đô thị & điều kiện địa chất", "purpose": "Nhận diện đất yếu, mực nước ngầm (2,5 m) và công trình lân cận", "tasks": ["Đánh dấu tim hố móng 10 m, sâu 5 m", "Lắp mốc quan trắc lún/nghiêng nhà dân"], "equipment_used": ["Máy toàn đạc, mốc quan trắc"], "qc_checks": ["Hồ sơ hiện trạng nứt/nghiêng nhà lân cận"], "technical_notes": "Cần khảo sát đầy đủ trước khi chọn giải pháp an toàn.", "source_ref": "Mục 5.2.4 & 5.5.2.1"},
            {"step_index": 2, "title": "Thi công kết cấu chắn giữ thẳng đứng", "purpose": "Ngăn sạt thành đất và chặn dòng thấm ngầm vào hố", "tasks": ["Hạ cừ Larsen / Cừ BT DƯL hoặc đào tường Barrette (dưới bentonite)"], "equipment_used": ["Robot ép cừ / Búa rung / Gầu ngoạm tường barrette"], "qc_checks": ["Độ thẳng đứng ≤ 1%", "Độ kín khít khớp nối"], "technical_notes": "Tường barrette không gây rung chấn nhà dân lân cận.", "source_ref": "Mục 5.3 – 5.5"},
            {"step_index": 3, "title": "Đào từng đợt & lắp hệ giằng chống / neo đất / bịt đáy", "purpose": "Khống chế chuyển vị thành hố và chống đẩy bục đáy", "tasks": ["Đào đợt 1 -> lắp thanh văng biên & chống ngang (hoặc khoan neo đất)", "Đổ bê tông bịt đáy bằng tremie nếu áp lực nước đáy lớn"], "equipment_used": ["Máy đào, thanh chống thép H/ống, máy khoan neo, ống tremie"], "qc_checks": ["Lực căng neo thử 125%", "Chiều dày bịt đáy ≥ 1 m"], "technical_notes": "Đánh giá nguy cơ rò khớp cừ, trồi đáy hoặc chuyển vị nhà lân cận.", "source_ref": "Mục 5.2.3, 5.6, 5.7"},
        ],
        "parameters": [
            {"name": "retaining_system", "label": "Hệ chống đỡ (1:Cừ Larsen+Strut, 2:Barrette+TopDown, 3:Cọc nhồi+Neo đất, 4:Bịt đáy)", "unit": "-", "min": 1, "max": 4, "default": 1},
            {"name": "excavation_stage", "label": "Giai đoạn đào (1..4)", "unit": "bước", "min": 1, "max": 4, "default": 3},
        ],
    },
    {
        "slug": "ch6-bim4d-iot-digital-twin",
        "title": "Chương 6: Mô hình BIM 4D, Clash Detection, PLAXIS & Digital Twin Quan trắc IoT",
        "chapter_number": 6,
        "simulation_level": 1,
        "level_badge": "Cấp 1 – Minh họa BIM 4D & Telemetry giả lập có nhãn",
        "description": "Điều khiển tiến độ thi công BIM 4D (tuần 1 → tuần 16), phát hiện xung đột cọc với ống kỹ thuật ngầm, minh họa phân tích 5 giai đoạn PLAXIS, quản lý hồ sơ DMS và biểu đồ cảm biến IoT (lún, nghiêng, áp lực nước lỗ rỗng, rung động).",
        "simplification_note": "CHÚ Ý: Toàn bộ số liệu cảm biến IoT và phân bố chuyển vị minh họa là DỮ LIỆU GIẢ LẬP GIÁO DỤC, không phải kết quả đo thực tế hay kết quả giải FEM từ phần mềm PLAXIS.",
        "source_ref": "Chương 6, Mục 6.2 – 6.6 (PDF tr. 274–294)",
        "steps": [
            {"step_index": 1, "title": "Tuần 1–2: Khảo sát số GIS/Drone & kiểm tra xung đột BIM", "purpose": "Phát hiện sớm va chạm cọc với hạ tầng ngầm", "tasks": ["Chạy Clash Detection phát hiện 2 điểm giao cắt ống cấp nước/cáp ngầm", "Hồ sơ phê duyệt trên DMS"], "equipment_used": ["Drone 3D, BIM Navisworks, DMS"], "qc_checks": ["0 xung đột chưa xử lý trước khi khoan"], "technical_notes": "Tất cả thông số minh họa là dữ liệu mô phỏng học tập.", "source_ref": "Mục 6.2.1–6.2.3"},
            {"step_index": 2, "title": "Tuần 3–8: Thi công tường vây & cọc khoan nhồi (BIM 4D)", "purpose": "Đồng bộ tiến độ thi công và gắn hồ sơ từng cọc", "tasks": ["Theo dõi tiến độ thi công tường vây & cọc", "Kích hoạt cảm biến đo rung (< 5 mm/s) và lún đầu cọc (< 15 mm)"], "equipment_used": ["Cảm biến rung, cảm biến lún, LoRaWAN Gateway"], "qc_checks": ["Ngưỡng rung động < 5 mm/s", "Độ lún < 15 mm"], "technical_notes": "Ví dụ ngưỡng tham chiếu theo Mục 6.4.2.", "source_ref": "Mục 6.2.2 & 6.4.2"},
            {"step_index": 3, "title": "Tuần 9–14: Đào đất phân tầng & theo dõi chuyển vị ngang/piezometer", "purpose": "Đối chiếu chuỗi giai đoạn mô phỏng (PLAXIS concept) với quan trắc thực tế", "tasks": ["Quan sát xu hướng chuyển vị ngang thành hố qua 5 giai đoạn", "Theo dõi piezometer đáy hố"], "equipment_used": ["Inclinometer, Piezometer điện tử"], "qc_checks": ["Chuyển vị và áp lực nước trong giới hạn thiết kế"], "technical_notes": "Cảnh báo màu sắc trên Digital Twin khi vượt ngưỡng.", "source_ref": "Mục 6.3.2 & 6.4.3"},
            {"step_index": 4, "title": "Tuần 15–16: Hoàn thiện bản sao số Digital Twin & bàn giao DMS", "purpose": "Lưu trữ toàn bộ dữ liệu thi công phục vụ bảo trì dài hạn", "tasks": ["Truy xuất nhật ký, chứng chỉ vật liệu, kết quả siêu âm gắn trên từng cấu kiện 3D"], "equipment_used": ["Nền tảng Digital Twin BIM-GIS-IoT-DMS"], "qc_checks": ["Đủ 100% biên bản nghiệm thu số"], "technical_notes": "Hỗ trợ theo dõi lún dài hạn trong vận hành.", "source_ref": "Mục 6.5–6.6"},
        ],
        "parameters": [
            {"name": "timeline_week", "label": "Tiến độ thi công (Tuần 1–16)", "unit": "tuần", "min": 1, "max": 16, "default": 8},
            {"name": "show_clash", "label": "Hiển thị kiểm tra xung đột (0/1)", "unit": "-", "min": 0, "max": 1, "default": 1},
        ],
    },
]

from scripts.seed_simulations_extended import EXTENDED_SIMULATIONS_CATALOG  # noqa: E402
from scripts.seed_simulations_part2 import (  # noqa: E402
    ASSET_METADATA_BY_CODE,
    PART2_ASSET_ITEMS,
    PART2_SIMULATIONS_CATALOG,
)

SIMULATIONS_CATALOG.extend(EXTENDED_SIMULATIONS_CATALOG)
SIMULATIONS_CATALOG.extend(PART2_SIMULATIONS_CATALOG)


ASSET_LIBRARY_CATALOG = [
    ("eq_bored_pile_rig", "Máy khoan cọc nhồi xoay (Rotary Drilling Rig)", "equipment", "Máy khoan cần Kelly ống lồng và gầu khoan tạo lỗ cọc nhồi.", {"height_m": 16.5, "base_m": [3.6, 5.2]}),
    ("eq_crawler_crane", "Cần trục bánh xích phục vụ (Crawler Crane)", "equipment", "Cần trục cẩu lắp lồng cốt thép, ống vách, ống tremie và búa.", {"boom_m": 22.0, "base_m": [3.8, 5.0]}),
    ("eq_pile_driver_rig", "Giá búa đóng cọc & búa Diezen/Thủy lực", "equipment", "Hệ khung dẫn hướng đứng có puly treo búa và cọc đóng.", {"height_m": 18.0, "ram_ton": 3.5}),
    ("eq_static_pile_press", "Máy ép cọc thủy lực đối trọng kép", "equipment", "Dàn dầm chính, dầm phụ, 2 kích thủy lực và khối đối trọng bê tông/gang.", {"capacity_ton": 180}),
    ("eq_pvd_mandrel_rig", "Thiết bị cắm bấc thấm trục tâm", "equipment", "Trục tâm chữ nhật 60×120 mm gắn trên cần cẩu/máy đào có vạch chia cm.", {"depth_m": 18.0}),
    ("eq_dsm_mixer_rig", "Máy khoan trộn sâu cọc xi măng đất (CDM)", "equipment", "Cần khoan gắn cánh khuấy xới đất tại chỗ không lấy đất lên.", {"diameter_m": 0.8}),
    ("eq_jet_grout_rig", "Thiết bị phụt vữa áp lực cao (Jet Grouting S/D/T)", "equipment", "Đầu phun vữa/khí/nước áp lực 200–400 atm kèm trạm trộn bơm.", {"pressure_atm": 300}),
    ("eq_grout_pump_mixer", "Trạm trộn & máy bơm vữa khoan phụt", "equipment", "Thùng trộn có thước dung tích và bơm vữa áp lực ≥ 1,5–2× Ptk.", {"capacity_l_min": 100}),
    ("eq_trench_grab", "Gầu ngoạm đào tường Barrette / hào Bentonite", "equipment", "Gầu ngoạm thủy lực dẫn hướng bởi tường dẫn hướng miệng hào.", {"width_m": 0.8, "panel_m": 2.8}),
    ("eq_iot_sensors", "Cụm cảm biến quan trắc IoT (Lún, Inclinometer, Piezometer)", "equipment", "Thiết bị đo lún, chuyển vị ngang, áp lực lỗ rỗng truyền LoRaWAN.", {"nodes": 6}),
    ("st_bored_pile", "Cọc khoan nhồi BTCT toàn khối", "structure", "Thân cọc tròn bê tông đổ tại chỗ qua ống tremie.", {"diameter_m": 1.0, "length_m": 30.0}),
    ("st_rebar_cage", "Lồng cốt thép cọc & ống siêu âm", "structure", "Thép chủ, đai xoắn, đai gia cường, con kê và ống D60 kiểm tra siêu âm.", {"diameter_m": 0.86, "length_m": 28.0}),
    ("st_steel_casing", "Ống vách thép & ống bao (Casing)", "structure", "Ống thép dày 15–20 mm bảo vệ miệng hố khoan và thu hồi bentonite.", {"diameter_m": 1.1, "length_m": 6.0}),
    ("st_tremie_pipe", "Hệ ống đổ bê tông Tremie & phễu", "structure", "Ống thép Ø25–30 cm nối kín từng đoạn kèm phễu cấp bê tông.", {"diameter_m": 0.28}),
    ("st_pvd_drain", "Bấc thấm PVD & lớp đệm cát thoát nước", "structure", "Dải thoát nước đứng rộng 100–200 mm bọc vải địa kỹ thuật.", {"width_mm": 100, "thickness_mm": 4}),
    ("st_sleeve_pipe", "Ống măng séc & Tampon kép (Tube-à-manchette)", "structure", "Ống thép Ø60–70 mm có vòng cao su van 1 chiều và bộ nút bịt kép.", {"diameter_mm": 65, "stage_cm": 50}),
    ("st_larsen_sheet_pile", "Tường cừ thép Larsen (Chữ U / Z)", "structure", "Cọc ván thép có khớp nối khóa kín tạo tường chắn hố móng.", {"profile": "SP-IV", "length_m": 15.0}),
    ("st_barrette_panel", "Tấm tường Barrette & thanh cừ Stop-end", "structure", "Tường trong đất dày 0,8 m nối với nhau qua khớp stop-end chống thấm.", {"thickness_m": 0.8, "length_m": 22.0}),
    ("st_ground_anchor", "Neo đất ứng suất trước (Đầu, Thân tự do, Bầu neo)", "structure", "Cáp thép cường độ cao ngàm vữa xi măng vào tầng đất ổn định.", {"length_m": 16.0, "angle_deg": 20}),
    ("st_strut_bracing", "Hệ văng biên & thanh chống ngang (Strut)", "structure", "Dầm thép hình chữ I/H chống đỡ giữa hai thành tường vây đối diện.", {"section": "H350"}),
    ("st_seal_plug", "Bản bê tông bịt đáy khung vây", "structure", "Lớp bê tông đổ dưới nước dày ≥ 1,15 m chống đẩy nổi.", {"thickness_m": 1.15}),
    ("st_foundations", "Móng đơn, Móng băng, Móng bè & Đài cọc", "structure", "Bộ 4 loại móng cơ bản trong Chương 1.", {"types": 4}),
    ("geo_stratified_soil", "Khối địa tầng phân lớp (Bùn, Sét mềm, Cát, Đá gốc) & MNN", "geology", "Mặt cắt địa tầng cắt lớp theo phương X/Y/Z quan sát cấu kiện ngầm.", {"layers": 4}),
    ("geo_urban_site", "Mặt bằng công trường đô thị & Nhà lân cận", "geology", "Công trường hẹp có đường giao thông và công trình liền kề nhạy cảm.", {"buildings": 2}),
    ("gr_flow_load_arrows", "Đồ họa kỹ thuật (Mũi tên dòng thấm, Tải trọng, Mặt phẳng cắt)", "graphic", "Hệ mũi tên biểu diễn dòng thấm, tải trọng nén và chuyển vị.", {"variants": 5}),
    ("eq_vibroflot_probe", "Đầu đầm chấn động sâu Vibroflot & tia nước xói", "equipment", "Đầu rung thủy lực hạ sâu vào tầng cát bão hòa kèm cấp bù cát sỏi.", {"depth_m": 18.0}),
    ("eq_vacuum_pump_membrane", "Trạm bơm chân không & Màng kín khí HDPE/PVC", "equipment", "Hệ bơm vòng nước áp lực âm 70–85 kPa, rãnh bùn bịt biên và ống lọc ngang.", {"vacuum_kpa": 80}),
    ("eq_anchor_drill_jack", "Máy khoan neo xiên 20° & Kích rỗng tâm 125%", "equipment", "Khoan lỗ neo trong đất có ống chống tạm và kích thủy lực căng thử.", {"angle_deg": 22}),
    ("st_pc_sheet_pile_jet", "Cừ ván BTCT Dự ứng lực (SW/SP) kèm ống xói mũi", "structure", "Cừ DƯL rãnh khóa âm dương tích hợp hai tuyến ống xói áp lực cao.", {"profile": "SW500"}),
    *PART2_ASSET_ITEMS,
]
