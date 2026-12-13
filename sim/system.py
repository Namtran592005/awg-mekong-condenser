"""
system.py - Mô hình hệ thống ghép nối: quạt + tiền làm lạnh + dàn 1-D + máy nén.

Giải đồng thời:
  1. Quạt: điểm làm việc Q (fan.py) tại trở lực dàn ở nhiệt độ bay hơi làm việc.
  2. Dàn: coil1d.simulate tại T_evap (khí vào là khí đã qua bộ tiền làm lạnh).
  3. Máy nén: công suất khả dụng capacity(T_evap, T_cond), T_cond = T_amb + 12 K.
  4. Điều khiển: thermostat giữ bề mặt dàn 5-9 °C thích nghi. Nếu tải > công suất,
     T_evap dâng lên tới điểm cân bằng tải = công suất (không giữ được setpoint).

Dải môi trường 20-60 °C; trên 60 °C dừng bảo vệ.
"""
from coil1d import CoilGeometry, simulate
from compressor import capacity, cop, power
from fan import fan_power, operating_point, system_pressure
from psychro import dew_point, enthalpy, humidity_ratio, rh_from_w, ws

T_AMB_MAX = 60.0
P_FAN_COND = 4.0    # quạt dàn nóng (W)
P_CTRL = 2.0        # điều khiển, van, bơm nước (W)
PRECOOL_EFF = 0.5
SAT_LEAVING = 0.95


def coil_temp_set(t_amb: float, rh: float) -> float:
    """Nhiệt độ bề mặt dàn đặt bởi điều khiển: điểm sương − 6 K, kẹp 5-9 °C."""
    return min(9.0, max(5.0, dew_point(t_amb, rh) - 6.0))


def _precool_state(t_in: float, w_in: float, t_coil: float):
    """Trạng thái khí sau bộ tiền làm lạnh, giới hạn bởi khả năng hấp thụ của khí thải."""
    t_ideal = max(t_coil, t_in - PRECOOL_EFF * (t_in - t_coil))
    w_ex = SAT_LEAVING * ws(t_coil)
    dh_ex_max = enthalpy(t_in, w_ex) - enthalpy(t_coil, w_ex)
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


def _operating_status(t_amb: float) -> str:
    if t_amb > T_AMB_MAX:
        return "DỪNG BẢO VỆ (quá nhiệt)"
    if t_amb > 55.0:
        return "giới hạn - giám sát quá nhiệt"
    if t_amb > 45.0:
        return "suy giảm - nhiệt độ cao"
    return "bình thường"


def run_point(t_amb: float, rh_amb: float, geo: CoilGeometry = CoilGeometry(),
              extra_dp: float = 0.0) -> dict:
    """Điểm làm việc của hệ thống tại điều kiện môi trường cho trước.

    extra_dp: trở lực thêm của lọc khí bẩn (Pa tại lưu lượng danh định).
    """
    if t_amb > T_AMB_MAX:
        return {"water_lph": 0.0, "power_w": 0.5, "kwh_per_l": 0.0,
                "t_evap": 0.0, "airflow_ls": 0.0, "q_w": 0.0, "cop": 0.0,
                "status": _operating_status(t_amb), "tank_mode": "off"}

    w_in = humidity_ratio(t_amb, rh_amb)
    t_set = coil_temp_set(t_amb, rh_amb)
    t_cond = t_amb + 12.0

    def solve(t_evap):
        q_vol = operating_point(t_amb, rh_amb, t_evap, geo, extra_dp)
        v_spec = 0.287042 * (t_amb + 273.15) * (1 + 1.6078 * w_in) / 101.325
        m_da = q_vol / v_spec
        t_pre, w_pre = _precool_state(t_amb, w_in, t_evap)
        rh_pre = min(1.0, rh_from_w(t_pre, w_pre))
        r = simulate(t_pre, rh_pre, t_evap, m_da, geo)
        # nước ngưng tại bộ tiền làm lạnh + tại dàn
        w_ex = SAT_LEAVING * ws(t_evap)
        water = m_da * ((w_in - w_pre) + (w_pre - max(r["w_out"], w_ex)))
        return q_vol, m_da, r, water

    # Tìm T_evap cân bằng nếu tải vượt công suất, ngược lại chạy setpoint
    q_vol, m_da, r, water = solve(t_set)
    cycling = r["q_w"] <= capacity(t_set, t_cond)
    t_evap = t_set
    if not cycling:
        lo, hi = t_set, t_amb - 2.0
        for _ in range(30):
            mid = 0.5 * (lo + hi)
            _, _, rm, _ = solve(mid)
            if rm["q_w"] > capacity(mid, t_cond):
                lo = mid
            else:
                hi = mid
        t_evap = 0.5 * (lo + hi)
        q_vol, m_da, r, water = solve(t_evap)

    q_load = min(r["q_w"], capacity(t_evap, t_cond))
    p_comp = power(t_evap, t_cond, q_load)
    dp = system_pressure(q_vol, t_amb, rh_amb, t_evap, geo, extra_dp)
    p_fan = fan_power(q_vol, dp)
    p_total = p_comp + p_fan + P_FAN_COND + P_CTRL
    water_lph = water * 3600.0
    return {
        "water_lph": water_lph,
        "power_w": p_total,
        "kwh_per_l": (p_total / 1000.0) / max(water_lph, 1e-9),
        "t_evap": t_evap,
        "airflow_ls": q_vol * 1000.0,
        "q_w": q_load,
        "cop": cop(t_evap, t_cond),
        "status": _operating_status(t_amb),
        "tank_mode": "cycling" if cycling else "full-load",
    }


if __name__ == "__main__":
    for t, rh in [(30, 0.85), (20, 0.6), (36, 0.6), (45, 0.5), (60, 0.6)]:
        r = run_point(t, rh)
        print(f"{t:2d} °C / {rh:.0%}: {r['water_lph']:.2f} L/h, {r['power_w']:.0f} W, "
              f"{r['kwh_per_l']:.3f} kWh/L, T_evap {r['t_evap']:.1f} °C, "
              f"gió {r['airflow_ls']:.0f} L/s [{r['status']}]")
