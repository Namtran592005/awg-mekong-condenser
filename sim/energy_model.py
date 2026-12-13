"""
Mô hình năng lượng cho bộ hút khí + ngưng tụ nước AWG.

Sơ đồ không khí:
  khí trời -> quạt hút -> lọc -> bộ tiền làm lạnh đối lưu ngược (khí vào / khí thải)
  -> dàn lạnh (ngưng tụ dưới điểm sương) -> bộ tách sương -> khí thải qua bộ tiền làm lạnh -> ra

Dải môi trường thiết kế: 20 - 60 °C, độ ẩm theo thời tiết (trung bình 60 %).

Mô hình:
  - Dàn lạnh thích nghi: giữ bề mặt thấp hơn điểm sương 6 K, trong khoảng 5 - 9 °C.
  - Bộ tiền làm lạnh trao đổi nhiệt giới hạn bởi entanpi khí thải (cân bằng entanpi).
  - Công suất máy nén giảm khi môi trường nóng; COP theo Carnot có hiệu suất thực.
  - Trên 60 °C: máy dừng bảo vệ quá nhiệt.
"""
import math

from psychro import (
    dew_point, enthalpy, humidity_ratio, spec_volume, ws,
)

# ----------------------- Tham số thiết kế (có thể chỉnh) ----------------------
AIRFLOW_LS = 14.0       # lưu lượng thể tích vào dàn lạnh (L/s) ~ 50 m3/h
T_COIL_MIN, T_COIL_MAX = 5.0, 9.0   # dải nhiệt độ bề mặt dàn lạnh
PRECOOL_EFF = 0.50      # hiệu suất nhiệt độ bộ tiền làm lạnh đối lưu ngược
CAP_RATED_W = 800.0     # công suất lạnh danh định máy nén (W) tại <= 35 °C
COP_ETA = 0.38          # hiệu suất máy nén so với chu trình Carnot (thực tế nhỏ)
SAT_LEAVING = 0.95      # độ bão hoà của khí rời dàn
HFG = 2450.0            # ẩn nhiệt ngưng tụ trung bình (kJ/kg)
P_AUX_W = 10.0          # quạt vào + quạt dàn nóng + điều khiển (W)
P_STANDBY_W = 0.5

# Dải môi trường
T_AMB_MIN, T_AMB_MAX = 20.0, 60.0


# -----------------------------------------------------------------------------
def coil_temp(t_amb: float, rh: float) -> float:
    """Nhiệt độ dàn thích nghi: thấp hơn điểm sương 6 K, kẹp trong 5 - 9 °C."""
    return min(T_COIL_MAX, max(T_COIL_MIN, dew_point(t_amb, rh) - 6.0))


def capacity_at(t_amb: float) -> float:
    """Công suất lạnh khả dụng của máy nén kín theo nhiệt độ môi trường (W)."""
    if t_amb <= 35.0:
        return CAP_RATED_W
    return CAP_RATED_W * max(0.55, 1.0 - 0.012 * (t_amb - 35.0))


def operating_status(t_amb: float) -> str:
    """Trạng thái vận hành theo dải nhiệt độ môi trường."""
    if t_amb > T_AMB_MAX:
        return "DỪNG BẢO VỆ (quá nhiệt)"
    if t_amb > 55.0:
        return "giới hạn - giám sát quá nhiệt"
    if t_amb > 45.0:
        return "suy giảm - nhiệt độ cao"
    return "bình thường"


def _precool_state(t_in: float, w_in: float, t_coil: float):
    """Trạng thái khí sau bộ tiền làm lạnh (t, w), tôn trọng cân bằng entanpi."""
    t_ideal = max(t_coil, t_in - PRECOOL_EFF * (t_in - t_coil))
    w_ex = SAT_LEAVING * ws(t_coil)                    # khí thải bão hoà
    dh_ex_max = enthalpy(t_in, w_ex) - enthalpy(t_coil, w_ex)  # khả năng hấp thụ tối đa
    h_ideal = enthalpy(t_ideal, min(w_in, ws(t_ideal)))
    h_target = max(enthalpy(t_in, w_in) - dh_ex_max, h_ideal)

    lo, hi = t_coil, t_in
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if enthalpy(mid, min(w_in, ws(mid))) > h_target:
            hi = mid
        else:
            lo = mid
    t_pre = 0.5 * (lo + hi)
    return t_pre, min(w_in, ws(t_pre))


def cooling_load(t_in: float, rh_in: float):
    """
    Tải lạnh và lượng nước ngưng tại điều kiện khí vào.
    Trả về (Q_lạnh_W, nước_kg/s, w_ra, hệ số tải, t_dàn).
    """
    t_coil = coil_temp(t_in, rh_in)
    w_in = humidity_ratio(t_in, rh_in)
    w_out = SAT_LEAVING * ws(t_coil)
    if w_in <= w_out + 1e-5:
        return 0.0, 0.0, w_out, 0.0, t_coil

    t_pre, w_pre = _precool_state(t_in, w_in, t_coil)
    v = spec_volume(t_pre, w_pre)
    m_da = AIRFLOW_LS / 1000.0 / v                    # kg khô/s

    # m_da[kg/s] * Δh[kJ/kg] = kW -> W
    q = m_da * (enthalpy(t_pre, w_pre) - enthalpy(t_coil, w_out)) * 1000.0
    cap = capacity_at(t_in)
    scale = 1.0
    if q > cap:
        scale = cap / q
        q = cap

    water = m_da * (w_in - w_out) * scale             # kg/s
    return q, water, w_out, scale, t_coil


def cop(t_amb: float, t_coil: float) -> float:
    """COP làm lạnh của máy nén hơi, giới hạn thực tế 1.2 - 4.5."""
    t_evap = t_coil - 3.0 + 273.15
    t_cond = t_amb + 12.0 + 273.15
    carnot = t_evap / (t_cond - t_evap)
    cop_v = COP_ETA * carnot
    if t_amb > 50.0:                                   # tổn thất thêm ở ngưng tụ rất cao
        cop_v *= 0.85
    return min(4.5, max(1.2, cop_v))


def power_w(t_amb: float, q_cool: float, t_coil: float) -> float:
    """Công suất điện tiêu thụ (W) = máy nén + phụ trợ."""
    if q_cool <= 0.0:
        return P_STANDBY_W
    return q_cool / cop(t_amb, t_coil) + P_AUX_W


def step(t_in: float, rh_in: float) -> dict:
    """Một giờ vận hành. Trả về dict kết quả."""
    if t_in > T_AMB_MAX:                               # bảo vệ quá nhiệt
        return {"water_lph": 0.0, "power_w": P_STANDBY_W, "q_w": 0.0,
                "cop": 0.0, "dw": 0.0, "load": 0.0,
                "t_coil": 0.0, "status": operating_status(t_in)}

    q, water, w_out, scale, t_coil = cooling_load(t_in, rh_in)
    water_lph = water * 3600.0
    if water_lph < 0.02:                              # chưa đủ ẩm để ngưng -> chờ
        return {"water_lph": 0.0, "power_w": P_STANDBY_W, "q_w": 0.0,
                "cop": 0.0, "dw": 0.0, "load": scale,
                "t_coil": t_coil, "status": operating_status(t_in)}
    p = power_w(t_in, q, t_coil)
    w_in = humidity_ratio(t_in, rh_in)
    return {"water_lph": water_lph, "power_w": p, "q_w": q,
            "cop": q / max(p - P_AUX_W, 1e-6), "dw": w_in - w_out, "load": scale,
            "t_coil": t_coil, "status": operating_status(t_in)}


def design_point(t: float = 30.0, rh: float = 0.85) -> dict:
    r = step(t, rh)
    r["kwh_per_l"] = (r["power_w"] / 1000.0) / max(r["water_lph"], 1e-9)
    r["lpd_24h"] = r["water_lph"] * 24.0
    return r


if __name__ == "__main__":
    r = design_point()
    print("=== Điểm thiết kế 30 °C / 85 % RH ===")
    for k, v in r.items():
        if isinstance(v, float):
            print(f"  {k:10s} = {v:.4f}")
