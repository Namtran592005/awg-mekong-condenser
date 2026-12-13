"""
fan.py - Quạt hút và điểm làm việc với hệ thống.

Đường cong quạt axial 120 mm (12 V): P(Q) = P_max · (1 − (Q/Q_max)²)
  Q_max = 60 L/s (thoáng), P_max = 90 Pa (chặn kín) - giá trị đặc trưng.

Trở lực hệ thống: lọc G4 + bộ tiền làm lạnh + dàn lạnh (tính từ coil1d) + cút nối.
Điểm làm việc: giao đường cong quạt với đường trở lực (giải bằng chia đôi).
"""
from coil1d import CoilGeometry, simulate

Q_MAX = 0.060   # m3/s
P_MAX = 90.0    # Pa

DP_FILTER_NOM = 25.0   # Pa tại 50 L/s (lọc G4 sạch)
DP_PRECOOL_NOM = 10.0  # Pa tại 50 L/s
DP_DUCT_NOM = 6.0     # Pa tại 50 L/s
Q_NOM = 0.050


def fan_pressure(q_m3s):
    """Áp tĩnh quạt tạo ra (Pa)."""
    x = min(q_m3s / Q_MAX, 1.0)
    return P_MAX * (1 - x * x)


def system_pressure(q_m3s, t_in=30.0, rh_in=0.85, t_evap=9.0,
                    geo: CoilGeometry = CoilGeometry(), extra_dp=0.0):
    """Trở lực hệ thống (Pa) tại lưu lượng q (giả thiết bề mặt dàn đang ướt)."""
    ratio = (q_m3s / Q_NOM) ** 2
    dp = (DP_FILTER_NOM + DP_PRECOOL_NOM + DP_DUCT_NOM + extra_dp) * ratio
    w = 0.0229 if rh_in > 0.5 else 0.01
    m_da = q_m3s * 1.15 / (1 + w)          # xấp xỉ
    r = simulate(t_in, rh_in, t_evap, m_da, geo)
    # trở lực dàn tỷ lệ bậc 2 với lưu lượng (rối trong dải làm việc)
    scale = (q_m3s / 0.014) ** 2
    dp += r["dp_pa"] * scale
    return dp


def operating_point(t_in=30.0, rh_in=0.85, t_evap=9.0, geo: CoilGeometry = CoilGeometry(),
                    extra_dp=0.0):
    """Điểm làm việc (m3/s) của quạt với hệ thống - chia đôi trên [1e-4, Q_MAX]."""
    lo, hi = 1e-4, Q_MAX
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if fan_pressure(mid) > system_pressure(mid, t_in, rh_in, t_evap, geo, extra_dp):
            lo = mid
        else:
            hi = mid
    q = 0.5 * (lo + hi)
    return q


def fan_power(q_m3s, dp_pa, eta=0.28):
    """Công suất điện quạt (W) = Q·Δp/η."""
    return q_m3s * dp_pa / eta


if __name__ == "__main__":
    q = operating_point()
    dp = system_pressure(q)
    print(f"Lưu lượng làm việc: {q*1000:.1f} L/s, Δp hệ thống {dp:.1f} Pa, "
          f"công suất quạt {fan_power(q, dp):.1f} W")
