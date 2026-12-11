"""Calculation Plugin API for TLU SmartBook Studio (Level 2 Verified Calculations).

Zero `eval()` execution. Every calculation module specifies exact textbook citation,
units, valid domain bounds, engineering assumptions, and independent test vectors.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Callable


class CalculationInputError(ValueError):
    """Raised when input parameters violate units, bounds, or physical validity."""


@dataclass
class ParameterSpec:
    name: str
    symbol: str
    label_vi: str
    unit: str
    default: float
    min_val: float
    max_val: float
    description_vi: str


@dataclass
class CalculationModule:
    module_id: str
    chapter_number: int
    equation_ref: str
    title_vi: str
    formula_latex: str
    simulation_level: int
    assumptions_vi: list[str]
    applicability_vi: str
    technical_meaning_vi: str
    parameters: list[ParameterSpec]
    compute_fn: Callable[[dict[str, float]], dict[str, Any]]
    worked_tests: list[dict[str, Any]] = field(default_factory=list)


def _validate_params(specs: list[ParameterSpec], inputs: dict[str, Any]) -> dict[str, float]:
    cleaned: dict[str, float] = {}
    for spec in specs:
        raw = inputs.get(spec.name, spec.default)
        try:
            val = float(raw)
        except (TypeError, ValueError) as exc:
            raise CalculationInputError(f"Tham số '{spec.symbol}' ({spec.label_vi}) phải là giá trị số.") from exc
        if math.isnan(val) or math.isinf(val):
            raise CalculationInputError(f"Tham số '{spec.symbol}' không hợp lệ (NaN/Inf).")
        if val < spec.min_val or val > spec.max_val:
            raise CalculationInputError(
                f"Tham số '{spec.symbol}' = {val} {spec.unit} nằm ngoài miền hợp lệ [{spec.min_val}, {spec.max_val}]."
            )
        cleaned[spec.name] = val
    return cleaned


def _calc_three_phase_soil(p: dict[str, float]) -> dict[str, Any]:
    e = p["void_ratio"]
    w_pct = p["moisture_pct"]
    gs = p["specific_gravity"]
    gamma_w = 9.81
    w = w_pct / 100.0
    n = e / (1.0 + e)
    sr = min(100.0, (w * gs / e) * 100.0) if e > 0 else 0.0
    sr_raw = (w * gs / e) * 100.0 if e > 0 else 0.0
    gamma_d = (gs * gamma_w) / (1.0 + e)
    gamma = gamma_d * (1.0 + w)
    gamma_sat = ((gs + e) * gamma_w) / (1.0 + e)
    warnings = []
    if sr_raw > 100.5:
        warnings.append(
            f"Lưu ý vật lý: Với e={e:.2f}, w={w_pct:.1f}%, Gs={gs:.2f}, giá trị w·Gs/e = {sr_raw:.1f}% > 100% (vượt bão hòa lý thuyết; đất thực tế bão hòa ở Sr = 100%)."
        )
    return {
        "outputs": {
            "porosity_n_pct": {"label": "Độ rỗng n", "value": round(n * 100.0, 2), "unit": "%"},
            "saturation_Sr_pct": {"label": "Độ bão hòa Sr", "value": round(sr, 2), "unit": "%"},
            "dry_unit_weight": {"label": "Dung trọng khô γd", "value": round(gamma_d, 2), "unit": "kN/m³"},
            "moist_unit_weight": {"label": "Dung trọng tự nhiên γ", "value": round(gamma, 2), "unit": "kN/m³"},
            "sat_unit_weight": {"label": "Dung trọng bão hòa γsat", "value": round(gamma_sat, 2), "unit": "kN/m³"},
        },
        "classification": "Đất yếu bão hòa cao (e > 1.0, Sr gần 100%)" if e > 1.0 and sr >= 85 else "Đất trạng thái trung bình/chặt",
        "warnings": warnings,
    }


def _calc_hazen(p: dict[str, float]) -> dict[str, Any]:
    k = p["ck"] * (p["d10"] ** 2)
    return {
        "outputs": {
            "k_m_s": {"label": "Hệ số thấm k (theo Công thức 1.1)", "value": round(k, 6), "unit": "m/s"},
            "k_cm_s": {"label": "Quy đổi k (cm/s)", "value": round(k * 100.0, 4), "unit": "cm/s"},
        },
        "warnings": [
            "Công thức Hazen chỉ áp dụng sơ bộ cho cát đồng đều sạch; giá trị thực tế phải kiểm chứng bằng thí nghiệm thấm."
        ],
    }


def _calc_strip_bearing(p: dict[str, float]) -> dict[str, Any]:
    r = p["q_ult"] / p["fs"]
    req_b = p["load_per_m"] / r if r > 0 else 0.0
    return {
        "outputs": {
            "bearing_R": {"label": "Sức chịu tải tính toán móng băng R", "value": round(r, 2), "unit": "kN/m²"},
            "min_width_B": {"label": "Bề rộng sơ bộ yêu cầu B ≥ P_m / R", "value": round(req_b, 2), "unit": "m"},
        },
        "warnings": [],
    }


def _calc_raft_settlement(p: dict[str, float]) -> dict[str, Any]:
    q = p["total_load_P"] / p["area_A"]
    denom = p["modulus_E"] * (1.0 - p["poisson_nu"] ** 2)
    s = (q * p["area_A"]) / denom
    return {
        "outputs": {
            "pressure_q": {"label": "Áp lực tiếp xúc q = P / A", "value": round(q, 2), "unit": "kN/m²"},
            "settlement_S": {"label": "Độ lún ước tính S (theo Công thức 1.3)", "value": round(s, 4), "unit": "m"},
        },
        "warnings": [
            "Công thức (1.3) giữ nguyên theo Bảng 1.6 giáo trình gốc; tác giả được đề nghị rà soát thứ nguyên q×A trong bản hiệu đính."
        ],
    }


def _calc_pile_tcvn(p: dict[str, float]) -> dict[str, Any]:
    d = p["diameter_m"]
    ap = math.pi * (d ** 2) / 4.0
    perimeter = math.pi * d
    as_area = perimeter * p["length_m"]
    qp_total = p["qp_kpa"] * ap
    qs_total = p["qs_kpa"] * as_area
    qu = qp_total + qs_total
    return {
        "outputs": {
            "tip_area_Ap": {"label": "Diện tích mũi cọc Ap", "value": round(ap, 4), "unit": "m²"},
            "shaft_area_As": {"label": "Diện tích xung quanh thân cọc As", "value": round(as_area, 2), "unit": "m²"},
            "tip_resistance_Qp": {"label": "Sức kháng mũi Qp", "value": round(qp_total, 2), "unit": "kN"},
            "shaft_friction_Qs": {"label": "Ma sát thành bên Qs", "value": round(qs_total, 2), "unit": "kN"},
            "ultimate_capacity_Qu": {"label": "Sức chịu tải cực hạn Qu (Công thức 1.5)", "value": round(qu, 2), "unit": "kN"},
        },
        "warnings": ["Giá trị minh họa theo tầng đất đồng nhất trung bình; thiết kế thực tế chia nhiều lớp đất theo TCVN 10304:2014."],
    }


def _calc_pvd_consolidation(p: dict[str, float]) -> dict[str, Any]:
    # Hansbo radial consolidation approximation (Level 2 educational calculator)
    factor = 1.05 if p["pattern_square"] >= 0.5 else 1.13  # 1.05 triangle vs 1.13 square
    de = factor * p["spacing_m"]
    dw = p["dw_mm"] / 1000.0
    if de <= dw:
        raise CalculationInputError("Khoảng cách bấc thấm phải lớn hơn đường kính tương đương của bấc.")
    n = de / dw
    fn = (n ** 2 / (n ** 2 - 1.0)) * math.log(n) - (3.0 * n ** 2 - 1.0) / (4.0 * n ** 2)
    ch_m2_day = p["ch_m2_year"] / 365.0
    tr = (ch_m2_day * p["days"]) / (de ** 2)
    ur = 1.0 - math.exp((-8.0 * tr) / fn)
    est_settlement = (p["s_final_cm"] * ur)
    return {
        "outputs": {
            "de_m": {"label": "Đường kính vùng ảnh hưởng De", "value": round(de, 3), "unit": "m"},
            "time_factor_Tr": {"label": "Hệ số thời gian hướng kính Tr", "value": round(tr, 4), "unit": "-"},
            "degree_Ur_pct": {"label": "Độ cố kết hướng kính Ur", "value": round(ur * 100.0, 2), "unit": "%"},
            "settlement_at_t_cm": {"label": "Độ lún ước tính tại ngày t", "value": round(est_settlement, 2), "unit": "cm"},
        },
        "warnings": [
            "Mô hình Level 2 theo giả thiết Hansbo lý tưởng (bỏ qua hiệu ứng xáo trộn smear và sức cản giếng). Không thay thế quan trắc lún hiện trường."
        ],
    }


def _calc_grout_curtain_ch3(p: dict[str, float]) -> dict[str, Any]:
    t_curtain = p["H1_m"] / p["J_cp"]
    p_cp = p["P0_mpa"] + p["P_rate_mpa_m"] * p["Z_m"]
    q_lu = p["Q_l_min"] / (p["L_m"] * p["H_test_m"])
    v_zone = math.pi * (p["R_m"] ** 2) * p["L_stage_m"]
    grout_vol = p["fill_A"] * p["porosity_n"] * p["k1"] * p["k2"] * v_zone
    return {
        "outputs": {
            "curtain_thickness_T": {"label": "Chiều dày màn chống thấm T = H1 / Jcp (3.1)", "value": round(t_curtain, 2), "unit": "m"},
            "allowable_pressure_Pcp": {"label": "Áp lực phụt cho phép Pcp (3.3)", "value": round(p_cp, 3), "unit": "MPa"},
            "unit_water_loss_q": {"label": "Lượng mất nước đơn vị q (3.4)", "value": round(q_lu, 4), "unit": "L/phút/m/m"},
            "grout_volume_N": {"label": "Lượng vữa tiêu hao 1 đoạn N (3.6)", "value": round(grout_vol, 3), "unit": "m³"},
        },
        "warnings": ["Các thông số thiết kế ban đầu phải hiệu chỉnh qua khoan phụt thử nghiệm tại hiện trường theo TCVN 8645."],
    }


def _calc_pile_driving_ch4(p: dict[str, float]) -> dict[str, Any]:
    eta_map = {1: 1.0, 2: 0.9, 3: 0.4}
    eta = eta_map.get(int(round(p["hammer_type"])), 0.9)
    energy = eta * p["Q_ram_kg"] * p["h_drop_m"]
    en_min = 0.025 * p["P_capacity_kg"]
    k_suit = (p["Q_total_kg"] + p["q_pile_kg"]) / energy if energy > 0 else 0.0
    rig_h = p["pile_len_m"] + p["hammer_h_m"] + p["lift_d_m"] + p["rig_head_z_m"]
    return {
        "outputs": {
            "hammer_energy_E": {"label": "Năng lượng tính toán 1 nhát búa E", "value": round(energy, 1), "unit": "kgm"},
            "min_required_En": {"label": "Năng lượng tối thiểu En ≥ 0,025P (4.1)", "value": round(en_min, 1), "unit": "kgm"},
            "suitability_K": {"label": "Hệ số thích dụng K = (Q+q)/E (4.2)", "value": round(k_suit, 2), "unit": "-"},
            "min_rig_height_H": {"label": "Chiều cao giá búa tối thiểu H (4.3)", "value": round(rig_h, 2), "unit": "m"},
        },
        "warnings": ["Kiểm tra K nằm trong phạm vi Bảng 4.1 (ví dụ búa diezen ống + cọc BTCT: K ≈ 6; diezen cột: K ≈ 5)."],
    }


def _calc_static_pile_press_ch4(p: dict[str, float]) -> dict[str, Any]:
    p_ep_min = p["K1"] * p["K2"] * p["P_dn_ton"]
    p_vl = p["phi"] * (p["Rb_t_m2"] * p["Fb_m2"] + p["Ra_t_m2"] * p["Fa_m2"])
    q_counterweight_low = 0.65 * p_ep_min
    q_counterweight_high = 0.75 * p_ep_min
    ok = p_ep_min <= p_vl
    return {
        "outputs": {
            "P_ep_min": {"label": "Lực ép thiết kế tối thiểu PepTK (4.11)", "value": round(p_ep_min, 2), "unit": "tấn"},
            "P_vl_max": {"label": "Sức chịu tải vật liệu cọc Pvl (4.13)", "value": round(p_vl, 2), "unit": "tấn"},
            "material_check": {"label": "Kiểm tra điều kiện PepTK ≤ Pvl (4.12)", "value": 1.0 if ok else 0.0, "unit": "Đạt (1) / Không đạt (0)"},
            "counterweight_range": {
                "label": "Đối trọng mỗi bên khuyến nghị (0,65–0,75 Pep)",
                "value": round((q_counterweight_low + q_counterweight_high) / 2.0, 2),
                "unit": f"tấn [{q_counterweight_low:.1f}–{q_counterweight_high:.1f}]",
            },
        },
        "warnings": [] if ok else ["Cảnh báo: PepTK > Pvl, có nguy cơ phá hoại vật liệu cọc khi ép!"],
    }


def _calc_cantilever_sheet_pile_ch5(p: dict[str, float]) -> dict[str, Any]:
    beta_rad = math.radians(p["beta_deg"])
    phi_rad = math.radians(p["phi_deg"])
    cos_b = math.cos(beta_rad)
    cos_p = math.cos(phi_rad)
    if cos_b ** 2 < cos_p ** 2:
        raise CalculationInputError("Góc mái đất β không được lớn hơn góc ma sát trong φ.")
    root_term = math.sqrt(cos_b ** 2 - cos_p ** 2)
    ka = (cos_b - root_term) / (cos_b + root_term)
    kp = math.tan(math.radians(45.0 + p["phi_deg"] / 2.0)) ** 2
    coef_a = 0.5 * p["gamma_t_m3"] * ka * (cos_b ** 2)
    coef_p = 0.5 * p["gamma_t_m3"] * kp
    # Solve (coef_p / coef_a)^(1/3) * d = h + d => d = h / ((coef_p/coef_a)^(1/3) - 1)
    ratio_cbrt = (coef_p / coef_a) ** (1.0 / 3.0)
    if ratio_cbrt <= 1.0:
        raise CalculationInputError("Không đạt cân bằng mômen: áp lực bị động quá nhỏ.")
    d = p["h_m"] / (ratio_cbrt - 1.0)
    ds = 1.2 * d
    h_total = p["h_m"] + ds
    zs = p["h_m"] / (kp - 1.0)
    gamma_kn = p["gamma_t_m3"] * 10.0
    m_max = (1.0 / 6.0) * gamma_kn * (ka * ((p["h_m"] + zs) ** 3) - kp * (zs ** 3))
    w_yc = (m_max * 1e4) / p["R_steel_daN_cm2"]
    return {
        "outputs": {
            "Ka": {"label": "Hệ số áp lực chủ động Ka (5.2)", "value": round(ka, 4), "unit": "-"},
            "Kp": {"label": "Hệ số áp lực bị động Kp (5.5)", "value": round(kp, 4), "unit": "-"},
            "embedment_d": {"label": "Chiều sâu chôn d lý thuyết (5.7)", "value": round(d, 3), "unit": "m"},
            "safe_embedment_ds": {"label": "Chiều sâu chôn an toàn ds = 1,2d", "value": round(ds, 2), "unit": "m"},
            "total_pile_H": {"label": "Chiều dài cừ yêu cầu H = h + ds", "value": round(h_total, 2), "unit": "m"},
            "M_max": {"label": "Mômen uốn lớn nhất Mmax (5.8)", "value": round(m_max, 2), "unit": "kNm"},
            "W_yc": {"label": "Môđun chống uốn yêu cầu Wyc (5.9)", "value": round(w_yc, 1), "unit": "cm³/m"},
        },
        "warnings": [
            "Ghi chú đối chiếu SGK Mục 5.2.5.2: Công thức (5.2) với β=17°, φ=30° cho Ka = 0,4044 (bản in ghi Ka = 0,3736, d = 6,585 m). Đã ghi nhận để tác giả rà soát."
        ],
    }


def _calc_seal_plug_ch5(p: dict[str, float]) -> dict[str, Any]:
    # Eq (5.19) & (5.12)-(5.18) from textbook worked example 5.7.2
    denom_h = p["m_work"] * (
        (p["F_m2"] - p["n_piles"] * p["fc_m2"]) * p["gamma_bt_t_m3"]
        + p["n_piles"] * p["tau_t_m2"] * p["Uc_m"]
    )
    h_req = (p["Hn_m"] * p["F_m2"] * p["gamma_n_t_m3"]) / denom_h
    h_chosen = max(1.0, p["h_chosen_m"])
    q1 = p["gamma_bt_t_m3"] * h_chosen * 1.0
    q2 = p["gamma_n_t_m3"] * p["H_water_top_m"] * 1.0
    q_net = q2 - q1
    m_max = (q_net * (p["span_l_m"] ** 2)) / 12.0
    w_sec = (1.0 * (h_chosen ** 2)) / 6.0
    sigma_k_tm2 = m_max / w_sec
    sigma_k_kgcm2 = sigma_k_tm2 / 10.0
    ok = sigma_k_kgcm2 <= p["R_k_kgcm2"]
    return {
        "outputs": {
            "h_min_uplift": {"label": "Chiều dày tối thiểu chống đẩy nổi h (5.19)", "value": round(h_req, 2), "unit": "m"},
            "q1_self_weight": {"label": "Tải trọng bản thân bê tông q1", "value": round(q1, 3), "unit": "T/m"},
            "q2_uplift": {"label": "Áp lực đẩy nổi nước q2", "value": round(q2, 3), "unit": "T/m"},
            "q_net_uplift": {"label": "Tải trọng đẩy bục ròng q = q2 - q1", "value": round(q_net, 3), "unit": "T/m"},
            "M_max": {"label": "Mômen uốn lớn nhất Mmax (5.16)", "value": round(m_max, 2), "unit": "T.m"},
            "W_section": {"label": "Mômen kháng uốn W (5.18)", "value": round(w_sec, 4), "unit": "m³"},
            "sigma_k": {"label": "Ứng suất kéo phát sinh σk (5.17)", "value": round(sigma_k_kgcm2, 2), "unit": "kG/cm²"},
            "flexure_ok": {"label": "Kiểm tra σk ≤ [σ]bt_k", "value": 1.0 if ok else 0.0, "unit": "Đạt (1) / Không đạt (0)"},
        },
        "warnings": [] if ok else ["Cảnh báo: Ứng suất kéo vượt ngưỡng cho phép của bê tông bịt đáy!"],
    }


CALCULATION_MODULES: dict[str, CalculationModule] = {
    "ch1_soil_three_phase": CalculationModule(
        module_id="ch1_soil_three_phase",
        chapter_number=1,
        equation_ref="Mục 1.1.2 & 1.2.2.1",
        title_vi="Quan hệ cấu tạo ba pha của đất (Rắn - Lỏng - Khí)",
        formula_latex=r"n=\frac{e}{1+e};\quad S_r=\frac{w\cdot G_s}{e};\quad \gamma_d=\frac{G_s\gamma_w}{1+e}",
        simulation_level=2,
        assumptions_vi=["Hạt khoáng rắn và nước lỗ rỗng coi như không nén được.", "Tỷ trọng hạt rắn điển hình Gs = 2.65–2.72."],
        applicability_vi="Phân tích trạng thái độ rỗng, độ ẩm, độ bão hòa và dung trọng của đất nền.",
        technical_meaning_vi="Giúp nhận diện đất yếu (e > 1.0, Sr gần 100%) và giải thích bản chất đầm chặt là đẩy khí giảm rỗng.",
        parameters=[
            ParameterSpec("void_ratio", "e", "Hệ số rỗng", "-", 1.15, 0.2, 3.5, "Tỷ số thể tích lỗ rỗng trên thể tích hạt rắn."),
            ParameterSpec("moisture_pct", "w", "Độ ẩm tự nhiên", "%", 40.0, 0.0, 150.0, "Tỷ lệ khối lượng nước trên khối lượng hạt rắn khô."),
            ParameterSpec("specific_gravity", "Gs", "Tỷ trọng hạt rắn", "-", 2.68, 2.4, 2.9, "Tỷ trọng khoáng vật hạt đất."),
        ],
        compute_fn=_calc_three_phase_soil,
        worked_tests=[{"name": "Soft saturated clay", "inputs": {"void_ratio": 1.15, "moisture_pct": 40.0, "specific_gravity": 2.68}, "expected": {"porosity_n_pct": 53.49, "saturation_Sr_pct": 93.22}}],
    ),
    "ch1_hazen_permeability": CalculationModule(
        module_id="ch1_hazen_permeability",
        chapter_number=1,
        equation_ref="Công thức (1.1)",
        title_vi="Hệ số thấm Hazen theo đường kính hiệu quả D10",
        formula_latex=r"k = C_k (D_{10})^2 \quad (\text{m/s})",
        simulation_level=2,
        assumptions_vi=["Cát hạt đồng đều, sạch; Ck trong khoảng 0.01 ÷ 0.015 theo giáo trình."],
        applicability_vi="Ước tính sơ bộ hệ số thấm lớp đất hạt rời (Chương 1, mục 1.1.3.3).",
        technical_meaning_vi="Đường kính hạt mịn D10 chi phối mạnh khả năng dẫn nước qua lỗ rỗng.",
        parameters=[
            ParameterSpec("ck", "Ck", "Hệ số thực nghiệm Hazen", "-", 0.012, 0.01, 0.015, "Hệ số thay đổi từ 0.01 đến 0.015."),
            ParameterSpec("d10", "D10", "Đường kính hạt hiệu quả", "mm", 0.2, 0.01, 3.0, "Cỡ hạt mà 10% khối lượng mẫu mịn hơn."),
        ],
        compute_fn=_calc_hazen,
        worked_tests=[{"name": "Hazen medium sand", "inputs": {"ck": 0.01, "d10": 0.2}, "expected": {"k_m_s": 0.0004}}],
    ),
    "ch1_strip_bearing": CalculationModule(
        module_id="ch1_strip_bearing",
        chapter_number=1,
        equation_ref="Công thức (1.2) & Bảng 1.5",
        title_vi="Sức chịu tải móng băng",
        formula_latex=r"R = \frac{q_{ult}}{F_s} \quad (\text{kN/m}^2)",
        simulation_level=2,
        assumptions_vi=["Nền đất đồng nhất trong phạm vi vùng nén dưới đáy móng."],
        applicability_vi="Sơ bộ kiểm tra sức chịu tải móng băng nông (Bảng 1.5).",
        technical_meaning_vi="Đảm bảo áp lực tiếp xúc nhỏ hơn sức chịu tải giới hạn chia hệ số an toàn Fs (1.2–2.0).",
        parameters=[
            ParameterSpec("q_ult", "qult", "Sức chịu tải giới hạn đất nền", "kN/m²", 300.0, 20.0, 2000.0, "Từ thí nghiệm hoặc tính toán."),
            ParameterSpec("fs", "Fs", "Hệ số an toàn", "-", 1.5, 1.2, 3.0, "Thường lấy 1.2 đến 2.0."),
            ParameterSpec("load_per_m", "Pm", "Tải trọng trên 1m dài móng", "kN/m", 250.0, 10.0, 5000.0, "Tải trọng truyền xuống móng băng."),
        ],
        compute_fn=_calc_strip_bearing,
        worked_tests=[{"name": "Strip footing basic", "inputs": {"q_ult": 300.0, "fs": 1.5, "load_per_m": 250.0}, "expected": {"bearing_R": 200.0, "min_width_B": 1.25}}],
    ),
    "ch1_raft_settlement": CalculationModule(
        module_id="ch1_raft_settlement",
        chapter_number=1,
        equation_ref="Công thức (1.3) & Bảng 1.6",
        title_vi="Tính mẫu độ lún móng bè (theo Bảng 1.6)",
        formula_latex=r"S = \frac{q \times A}{E \times (1 - \nu^2)} \quad (\text{m})",
        simulation_level=2,
        assumptions_vi=["Nền đất đàn hồi tuyến tính đồng nhất với E, ν không đổi."],
        applicability_vi="Đối chiếu bảng tính mẫu Bảng 1.6 trong Chương 1.",
        technical_meaning_vi="Ước tính độ lún tương đối của móng bè khi thay đổi diện tích và mô đun đàn hồi đất.",
        parameters=[
            ParameterSpec("total_load_P", "P", "Tổng tải trọng công trình", "kN", 5000.0, 100.0, 500000.0, "Theo Bảng 1.6 = 5000 kN."),
            ParameterSpec("area_A", "A", "Diện tích móng bè", "m²", 100.0, 10.0, 10000.0, "Theo Bảng 1.6 = 100 m²."),
            ParameterSpec("modulus_E", "E", "Mô đun đàn hồi đất", "kN/m²", 50000.0, 1000.0, 500000.0, "Theo Bảng 1.6 = 50000 kN/m²."),
            ParameterSpec("poisson_nu", "ν", "Hệ số Poisson", "-", 0.3, 0.1, 0.49, "Theo Bảng 1.6 = 0.3."),
        ],
        compute_fn=_calc_raft_settlement,
        worked_tests=[{"name": "Table 1.6 textbook", "inputs": {"total_load_P": 5000.0, "area_A": 100.0, "modulus_E": 50000.0, "poisson_nu": 0.3}, "expected": {"pressure_q": 50.0, "settlement_S": 0.1099}}],
    ),
    "ch1_pile_tcvn": CalculationModule(
        module_id="ch1_pile_tcvn",
        chapter_number=1,
        equation_ref="Công thức (1.4)–(1.5)",
        title_vi="Sức chịu tải cọc đơn theo đất nền (TCVN 10304:2014)",
        formula_latex=r"Q_u = Q_p + Q_s = q_p A_p + \sum (q_s A_s)",
        simulation_level=2,
        assumptions_vi=["Giá trị qp, qs trung bình trên thân và mũi cọc tròn tiết diện đều."],
        applicability_vi="Sơ bộ phân tách thành phần ma sát bên và sức kháng mũi cọc.",
        technical_meaning_vi="Phân biệt đóng góp của cọc chống (Qp lớn) và cọc ma sát (Qs lớn).",
        parameters=[
            ParameterSpec("diameter_m", "D", "Đường kính cọc", "m", 0.8, 0.2, 3.0, "Đường kính tiết diện cọc."),
            ParameterSpec("length_m", "L", "Chiều dài làm việc cọc", "m", 25.0, 3.0, 120.0, "Chiều dài ngàm trong đất."),
            ParameterSpec("qp_kpa", "qp", "Sức kháng mũi đơn vị", "kN/m²", 1800.0, 50.0, 15000.0, "Cường độ đất tại mũi cọc."),
            ParameterSpec("qs_kpa", "qs", "Ma sát bên trung bình", "kN/m²", 45.0, 5.0, 300.0, "Ma sát thành bên trung bình."),
        ],
        compute_fn=_calc_pile_tcvn,
        worked_tests=[{"name": "Bored pile D0.8 L25", "inputs": {"diameter_m": 0.8, "length_m": 25.0, "qp_kpa": 1800.0, "qs_kpa": 45.0}, "expected": {"ultimate_capacity_Qu": 3732.21}}],
    ),
    "ch2_pvd_consolidation": CalculationModule(
        module_id="ch2_pvd_consolidation",
        chapter_number=2,
        equation_ref="Mục 2.3.1 & Hansbo (Level 2)",
        title_vi="Tốc độ cố kết hướng kính nền đất yếu cắm bấc thấm",
        formula_latex=r"U_r = 1 - \exp\!\left(-\frac{8 T_r}{F(n)}\right), \quad T_r = \frac{c_h t}{D_e^2}",
        simulation_level=2,
        assumptions_vi=["Giả thiết Hansbo đơn giản (bỏ qua smear và well resistance).", "Bố trí lưới tam giác đều De = 1.05·S hoặc ô vuông De = 1.13·S."],
        applicability_vi="Đánh giá ảnh hưởng khoảng cách cắm bấc thấm (0.8–1.5 m) tới thời gian cố kết.",
        technical_meaning_vi="Giảm khoảng cách bấc S làm De² giảm bình phương, tăng tốc thoát nước lỗ rỗng vượt trội.",
        parameters=[
            ParameterSpec("spacing_m", "S", "Khoảng cách bấc thấm", "m", 1.1, 0.7, 2.5, "Theo sách thường từ 0.8 ÷ 1.5 m."),
            ParameterSpec("dw_mm", "dw", "Đường kính tương đương bấc", "mm", 65.0, 50.0, 120.0, "Theo Bảng 2.4 không nhỏ hơn 50 mm."),
            ParameterSpec("ch_m2_year", "ch", "Hệ số cố kết ngang", "m²/năm", 2.5, 0.2, 20.0, "Đặc trưng thoát nước ngang của đất yếu."),
            ParameterSpec("days", "t", "Thời gian gia tải", "ngày", 120.0, 1.0, 1000.0, "Thời gian duy trì gia tải."),
            ParameterSpec("s_final_cm", "S∞", "Độ lún cuối cùng dự kiến", "cm", 120.0, 5.0, 500.0, "Độ lún cố kết tổng cộng."),
            ParameterSpec("pattern_square", "Mạng", "Kiểu mạng (0: Tam giác, 1: Vuông)", "-", 0.0, 0.0, 1.0, "0 = Tam giác đều; 1 = Ô vuông."),
        ],
        compute_fn=_calc_pvd_consolidation,
        worked_tests=[{"name": "PVD 1.1m triangle 120d", "inputs": {"spacing_m": 1.1, "dw_mm": 65.0, "ch_m2_year": 2.5, "days": 120.0, "s_final_cm": 120.0, "pattern_square": 0.0}, "expected": {"degree_Ur_pct": 85.43}}],
    ),
    "ch3_grout_curtain": CalculationModule(
        module_id="ch3_grout_curtain",
        chapter_number=3,
        equation_ref="Công thức (3.1), (3.3), (3.4), (3.6)",
        title_vi="Thiết kế màn chống thấm & khoan phụt nền đá / cát sỏi",
        formula_latex=r"T = \frac{H_1}{J_{cp}};\quad P_{cp} = P_0 + P \cdot Z;\quad q = \frac{Q}{L\cdot H};\quad N = A\cdot n\cdot k_1 k_2 (\pi R^2 L)",
        simulation_level=2,
        assumptions_vi=["Điều kiện địa chất đồng nhất theo đoạn phụt; phải hiệu chỉnh sau khoan phụt thử nghiệm."],
        applicability_vi="Tính sơ bộ chiều dày màn chống thấm, áp lực phụt theo TCVN 8645, lượng mất nước đơn vị Lugeon và định mức vữa.",
        technical_meaning_vi="Kiểm soát áp lực không gây đứt đoạn thủy lực đồng thời đủ lấp khe nứt / lỗ rỗng.",
        parameters=[
            ParameterSpec("H1_m", "H1", "Cột nước tác dụng lớn nhất", "m", 60.0, 2.0, 250.0, "Cột nước công trình."),
            ParameterSpec("J_cp", "Jcp", "Gradient thủy lực cho phép", "-", 20.0, 2.0, 35.0, "Tra Bảng 3.1 (15–30 cho vữa XM; 3–4 XM-sét)."),
            ParameterSpec("P0_mpa", "P0", "Áp lực cho phép đoạn trên cùng", "MPa", 0.3, 0.05, 1.0, "Tra Bảng 3.3."),
            ParameterSpec("P_rate_mpa_m", "P", "Độ tăng áp lực đơn vị", "MPa/m", 0.2, 0.05, 0.6, "Tra Bảng 3.3."),
            ParameterSpec("Z_m", "Z", "Chiều sâu đỉnh đoạn phụt", "m", 10.0, 0.0, 150.0, "Từ đỉnh đoạn phụt tới mặt lộ thiên."),
            ParameterSpec("Q_l_min", "Q", "Lưu lượng nước ép", "L/phút", 12.0, 0.1, 500.0, "Đo trong thí nghiệm ép nước."),
            ParameterSpec("L_m", "L", "Chiều dài đoạn ép nước", "m", 5.0, 0.5, 20.0, "Thường khoảng 5 m."),
            ParameterSpec("H_test_m", "H", "Cột nước ép thí nghiệm", "m", 30.0, 1.0, 150.0, "Cột áp lực nước thí nghiệm."),
            ParameterSpec("fill_A", "A", "Hệ số lấp đầy (0.6–0.7)", "-", 0.65, 0.5, 0.9, "Hệ số lấp đầy lỗ rỗng."),
            ParameterSpec("porosity_n", "n", "Độ rỗng đất cát sỏi", "-", 0.32, 0.1, 0.6, "Tỷ lệ rỗng của đất."),
            ParameterSpec("k1", "k1", "Hệ số phân tán (1.0 hoặc 1.25)", "-", 1.0, 1.0, 1.5, "Hàng biên = 1.25, hàng trong = 1.0."),
            ParameterSpec("k2", "k2", "Hệ số ép nước khối vữa", "-", 1.4, 1.0, 2.0, "Bằng 1.4 với vữa XM-B/N."),
            ParameterSpec("R_m", "R", "Bán kính ảnh hưởng phụt", "m", 1.5, 0.3, 4.0, "Bán kính lan tỏa vữa."),
            ParameterSpec("L_stage_m", "Lm", "Chiều dài đoạn măng séc", "m", 0.5, 0.333, 1.0, "0.333 m hoặc 0.50 m."),
        ],
        compute_fn=_calc_grout_curtain_ch3,
        worked_tests=[{"name": "Standard dam rock curtain", "inputs": {"H1_m": 60.0, "J_cp": 20.0, "P0_mpa": 0.3, "P_rate_mpa_m": 0.2, "Z_m": 10.0, "Q_l_min": 12.0, "L_m": 5.0, "H_test_m": 30.0, "fill_A": 0.65, "porosity_n": 0.32, "k1": 1.0, "k2": 1.4, "R_m": 1.5, "L_stage_m": 0.5}, "expected": {"curtain_thickness_T": 3.0, "allowable_pressure_Pcp": 2.3, "unit_water_loss_q": 0.08}}],
    ),
    "ch4_pile_driving": CalculationModule(
        module_id="ch4_pile_driving",
        chapter_number=4,
        equation_ref="Công thức (4.1)–(4.3) & Bảng 4.1",
        title_vi="Chọn búa đóng cọc & chiều cao giá búa",
        formula_latex=r"E = \eta Q h;\quad E_n \ge 0.025 P;\quad K = \frac{Q_{tổng}+q}{E_n};\quad H = l + h_b + d + z",
        simulation_level=2,
        assumptions_vi=["Loại búa: 1 = Treo/đơn động (η=1.0), 2 = Diezen ống (η=0.9), 3 = Diezen cần (η=0.4)."],
        applicability_vi="Kiểm tra năng lượng búa, hệ số thích dụng K theo Bảng 4.1 và chiều cao giá búa tối thiểu.",
        technical_meaning_vi="Tránh chọn búa quá nhẹ (K nhỏ -> vỡ đầu cọc, không xuống) hoặc quá nặng (K lớn -> lún quá mức).",
        parameters=[
            ParameterSpec("hammer_type", "Loại", "Loại búa (1: Đơn động, 2: Diezen ống, 3: Diezen cần)", "-", 2.0, 1.0, 3.0, "1, 2 hoặc 3."),
            ParameterSpec("Q_ram_kg", "Qchày", "Trọng lượng phần chày búa", "kg", 2500.0, 300.0, 15000.0, "Trọng lượng phần va đập."),
            ParameterSpec("h_drop_m", "h", "Chiều cao rơi thực tế của búa", "m", 2.2, 0.5, 4.5, "Chiều cao nâng chày búa."),
            ParameterSpec("P_capacity_kg", "P", "Khả năng chịu tải thiết kế cọc", "kg", 80000.0, 5000.0, 500000.0, "Tải trọng thiết kế 1 cọc."),
            ParameterSpec("Q_total_kg", "Qtổng", "Tổng trọng lượng búa", "kg", 5200.0, 500.0, 30000.0, "Trọng lượng toàn bộ búa."),
            ParameterSpec("q_pile_kg", "q", "Trọng lượng cọc (cả mũ & đệm)", "kg", 6800.0, 200.0, 40000.0, "Trọng lượng bản thân cọc."),
            ParameterSpec("pile_len_m", "l", "Chiều dài đoạn cọc", "m", 12.0, 2.0, 30.0, "Chiều dài cọc lắp dựng."),
            ParameterSpec("hammer_h_m", "hb", "Chiều cao thân búa", "m", 3.5, 1.0, 8.0, "Kích thước búa."),
            ParameterSpec("lift_d_m", "d", "Chiều cao nâng búa", "m", 2.0, 0.5, 5.0, "Khoảng hở thao tác."),
            ParameterSpec("rig_head_z_m", "z", "Đoạn treo puly/ròng rọc đỉnh giá", "m", 1.5, 0.5, 4.0, "Đoạn đầu giá búa."),
        ],
        compute_fn=_calc_pile_driving_ch4,
        worked_tests=[{"name": "Diesel tube hammer", "inputs": {"hammer_type": 2.0, "Q_ram_kg": 2500.0, "h_drop_m": 2.2, "P_capacity_kg": 80000.0, "Q_total_kg": 5200.0, "q_pile_kg": 6800.0, "pile_len_m": 12.0, "hammer_h_m": 3.5, "lift_d_m": 2.0, "rig_head_z_m": 1.5}, "expected": {"hammer_energy_E": 4950.0, "min_required_En": 2000.0, "suitability_K": 2.42, "min_rig_height_H": 19.0}}],
    ),
    "ch4_static_pile_press": CalculationModule(
        module_id="ch4_static_pile_press",
        chapter_number=4,
        equation_ref="Công thức (4.11)–(4.13) & (4.19)",
        title_vi="Kiểm tra lực ép cọc & sức bền vật liệu cọc BTCT",
        formula_latex=r"P_{épTK}=K_1 K_2 P_{dn} \le P_{vl}=\varphi(R_b F_b + R_a F_a)",
        simulation_level=2,
        assumptions_vi=["Cọc chịu nén đúng tâm khi ép; kiểm tra đối trọng trong giới hạn 0.65–0.75 Pep."],
        applicability_vi="Lựa chọn lực máy ép cọc và kiểm tra khả năng chịu nén vật liệu cọc trước khi ép.",
        technical_meaning_vi="Đảm bảo máy đủ lực ép cọc tới cao độ thiết kế mà không làm nứt vỡ thân cọc.",
        parameters=[
            ParameterSpec("K1", "K1", "Hệ số điều kiện địa chất (1.1–1.2)", "-", 1.1, 1.0, 1.4, "1.1 đồng nhất, 1.2 biến động."),
            ParameterSpec("K2", "K2", "Hệ số an toàn ép (2–3)", "-", 2.0, 1.5, 3.5, "Theo mục 4.1.4.5."),
            ParameterSpec("P_dn_ton", "Pdn", "Sức chịu tải cho phép theo đất nền", "tấn", 45.0, 5.0, 300.0, "Sức chịu tải thiết kế."),
            ParameterSpec("phi", "φ", "Hệ số uốn dọc cọc", "-", 1.0, 0.5, 1.0, "Bằng 1 nếu không qua đất quá yếu."),
            ParameterSpec("Rb_t_m2", "Rb", "Cường độ tính toán bê tông nén", "T/m²", 1100.0, 500.0, 3000.0, "Ví dụ B20 ~ 1150 T/m²."),
            ParameterSpec("Fb_m2", "Fb", "Diện tích tiết diện bê tông", "m²", 0.088, 0.02, 0.5, "Ví dụ cọc 30x30cm = 0.09 m²."),
            ParameterSpec("Ra_t_m2", "Ra", "Cường độ tính toán cốt thép", "T/m²", 28000.0, 15000.0, 45000.0, "Ví dụ CB300-V."),
            ParameterSpec("Fa_m2", "Fa", "Diện tích cốt thép dọc", "m²", 0.0012, 0.0002, 0.02, "Ví dụ 4Ø20 ≈ 0.00126 m²."),
        ],
        compute_fn=_calc_static_pile_press_ch4,
        worked_tests=[{"name": "Pile 30x30 check", "inputs": {"K1": 1.1, "K2": 2.0, "P_dn_ton": 45.0, "phi": 1.0, "Rb_t_m2": 1100.0, "Fb_m2": 0.088, "Ra_t_m2": 28000.0, "Fa_m2": 0.0012}, "expected": {"P_ep_min": 99.0, "P_vl_max": 130.4, "material_check": 1.0}}],
    ),
    "ch5_cantilever_sheet_pile": CalculationModule(
        module_id="ch5_cantilever_sheet_pile",
        chapter_number=5,
        equation_ref="Mục 5.2.5.2 (Công thức 5.1–5.9)",
        title_vi="Tính toán cừ ngàm (Conson) bảo vệ hố móng",
        formula_latex=r"K_a=\frac{\cos\beta-\sqrt{\cos^2\beta-\cos^2\phi}}{\cos\beta+\sqrt{\cos^2\beta-\cos^2\phi}};\quad \sum M_C=0 \Rightarrow d_s=1.2d",
        simulation_level=2,
        assumptions_vi=["Đất rời C = 0, mực nước ngầm hạ dưới đáy hố móng, sơ đồ đơn giản hóa bỏ qua đoạn CD."],
        applicability_vi="Kiểm chứng ví dụ tính toán cừ ngàm trong Chương 5 (trang in 246–247).",
        technical_meaning_vi="Xác định chiều sâu chôn cừ an toàn H và môđun chống uốn Wyc để chọn mã hiệu cừ Larsen.",
        parameters=[
            ParameterSpec("h_m", "h", "Chiều sâu hố móng", "m", 7.0, 1.0, 20.0, "Ví dụ SGK = 7.0 m."),
            ParameterSpec("gamma_t_m3", "γ", "Dung trọng tự nhiên của đất", "T/m³", 1.85, 1.2, 2.3, "Ví dụ SGK = 1.85 T/m³."),
            ParameterSpec("phi_deg", "φ", "Góc ma sát trong của đất", "độ", 30.0, 10.0, 45.0, "Ví dụ SGK = 30°."),
            ParameterSpec("beta_deg", "β", "Góc nghiêng mặt đất sau lưng cừ", "độ", 17.0, 0.0, 35.0, "Ví dụ SGK = 17°."),
            ParameterSpec("R_steel_daN_cm2", "R", "Cường độ chịu uốn cho phép thép cừ", "daN/cm²", 3400.0, 1400.0, 4500.0, "Ví dụ SGK = 3400."),
        ],
        compute_fn=_calc_cantilever_sheet_pile_ch5,
        worked_tests=[{"name": "Textbook Ch5.2.5.2 exact formula", "inputs": {"h_m": 7.0, "gamma_t_m3": 1.85, "phi_deg": 30.0, "beta_deg": 17.0, "R_steel_daN_cm2": 3400.0}, "expected": {"Ka": 0.4044, "Kp": 3.0, "embedment_d": 6.935, "safe_embedment_ds": 8.32, "total_pile_H": 15.32, "M_max": 1046.69, "W_yc": 3078.5}}],
    ),
    "ch5_underwater_seal_plug": CalculationModule(
        module_id="ch5_underwater_seal_plug",
        chapter_number=5,
        equation_ref="Mục 5.7.2 (Công thức 5.10–5.19)",
        title_vi="Kiểm tra bê tông bịt đáy hố móng chống đẩy nổi & chịu uốn",
        formula_latex=r"h=\frac{H_n F \gamma_n}{m[(F-n f_c)\gamma_{bt}+n\tau U_c]};\quad \sigma_k=\frac{q l^2}{12 W}\le [\sigma]_k^{bt}",
        simulation_level=2,
        assumptions_vi=["Dải bản rộng 1m làm việc như dầm hai đầu ngàm tại hai hàng cọc biên."],
        applicability_vi="Kiểm chứng ví dụ thiết kế lớp bê tông bịt đáy khung vây Chương 5 (trang in 277–278).",
        technical_meaning_vi="Đảm bảo đáy hố móng không bị đẩy bục và bản bê tông không nứt vỡ khi bơm cạn hố móng.",
        parameters=[
            ParameterSpec("Hn_m", "Hn", "Cột nước tĩnh dưới đáy lớp bịt đáy", "m", 6.9, 1.0, 30.0, "Ví dụ SGK = 6.9 m."),
            ParameterSpec("H_water_top_m", "H", "Cột nước tính từ mặt trên lớp bịt đáy", "m", 7.4, 0.5, 30.0, "Ví dụ SGK = 7.4 m."),
            ParameterSpec("F_m2", "F", "Diện tích hố móng khung vây", "m²", 110.76, 5.0, 2000.0, "Ví dụ SGK = 14.2×7.8 = 110.76 m²."),
            ParameterSpec("n_piles", "n", "Tổng số cọc trong hố móng", "cọc", 32.0, 0.0, 500.0, "Ví dụ SGK = 8×4 = 32 cọc."),
            ParameterSpec("fc_m2", "fc", "Tiết diện ngang 1 cọc", "m²", 0.16, 0.01, 3.0, "Ví dụ SGK = 0.4×0.4 = 0.16 m²."),
            ParameterSpec("Uc_m", "Uc", "Chu vi tiết diện 1 cọc", "m", 1.6, 0.4, 10.0, "Ví dụ SGK = 4×0.4 = 1.6 m."),
            ParameterSpec("gamma_n_t_m3", "γn", "Trọng lượng riêng của nước", "T/m³", 1.0, 1.0, 1.05, "Lấy 1.0 T/m³."),
            ParameterSpec("gamma_bt_t_m3", "γbt", "Trọng lượng riêng bê tông (theo VD SGK)", "T/m³", 2.3, 1.2, 2.6, "Ví dụ SGK dùng 2.3 T/m³."),
            ParameterSpec("tau_t_m2", "τ", "Lực dính bám cọc – bê tông bịt đáy", "T/m²", 10.0, 0.0, 30.0, "Ví dụ SGK = 10 T/m²."),
            ParameterSpec("m_work", "m", "Hệ số điều kiện làm việc", "-", 0.9, 0.5, 1.0, "Ví dụ SGK = 0.9."),
            ParameterSpec("h_chosen_m", "hchọn", "Chiều dày thiết kế chọn (≥ 1.0 m)", "m", 1.15, 1.0, 5.0, "Ví dụ SGK chọn 1.15 m."),
            ParameterSpec("span_l_m", "l", "Khoảng cách tim hai hàng cọc", "m", 5.0, 1.0, 15.0, "Ví dụ SGK = 5.0 m."),
            ParameterSpec("R_k_kgcm2", "[σ]k", "Ứng suất kéo cho phép bê tông", "kG/cm²", 7.5, 4.0, 20.0, "Bê tông M200 ≈ 7.5 kG/cm²."),
        ],
        compute_fn=_calc_seal_plug_ch5,
        worked_tests=[{"name": "Textbook Ch5.7.2 worked example", "inputs": {"Hn_m": 6.9, "H_water_top_m": 7.4, "F_m2": 110.76, "n_piles": 32.0, "fc_m2": 0.16, "Uc_m": 1.6, "gamma_n_t_m3": 1.0, "gamma_bt_t_m3": 2.3, "tau_t_m2": 10.0, "m_work": 0.9, "h_chosen_m": 1.15, "span_l_m": 5.0, "R_k_kgcm2": 7.5}, "expected": {"h_min_uplift": 1.12, "q1_self_weight": 2.645, "q2_uplift": 7.4, "q_net_uplift": 4.755, "M_max": 9.91, "W_section": 0.2204, "sigma_k": 4.49, "flexure_ok": 1.0}}],
    ),
}


def list_calculation_modules() -> list[dict[str, Any]]:
    result = []
    for mod in CALCULATION_MODULES.values():
        result.append({
            "module_id": mod.module_id,
            "chapter_number": mod.chapter_number,
            "equation_ref": mod.equation_ref,
            "title_vi": mod.title_vi,
            "formula_latex": mod.formula_latex,
            "simulation_level": mod.simulation_level,
            "assumptions_vi": mod.assumptions_vi,
            "applicability_vi": mod.applicability_vi,
            "technical_meaning_vi": mod.technical_meaning_vi,
            "parameters": [p.__dict__ for p in mod.parameters],
            "worked_tests": mod.worked_tests,
        })
    return result


def execute_calculation(module_id: str, raw_inputs: dict[str, Any]) -> dict[str, Any]:
    if module_id not in CALCULATION_MODULES:
        raise CalculationInputError(f"Không tìm thấy bộ công cụ tính toán '{module_id}'.")
    mod = CALCULATION_MODULES[module_id]
    cleaned = _validate_params(mod.parameters, raw_inputs)
    computed = mod.compute_fn(cleaned)
    return {
        "module_id": mod.module_id,
        "title_vi": mod.title_vi,
        "equation_ref": mod.equation_ref,
        "simulation_level": mod.simulation_level,
        "inputs": cleaned,
        **computed,
    }


def verify_all_calculation_tests() -> list[dict[str, Any]]:
    report = []
    for mod_id, mod in CALCULATION_MODULES.items():
        for t in mod.worked_tests:
            out = execute_calculation(mod_id, t["inputs"])
            all_match = True
            diffs = {}
            for k, exp in t["expected"].items():
                actual = out["outputs"][k]["value"]
                tol = max(0.02, abs(exp) * 0.005)
                ok = abs(actual - exp) <= tol
                if not ok:
                    all_match = False
                diffs[k] = {"expected": exp, "actual": actual, "pass": ok}
            report.append({"module_id": mod_id, "test_name": t["name"], "pass": all_match, "details": diffs})
    return report
