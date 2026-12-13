"""
compressor.py - Bản đồ máy nén kín R134a high-temp (lớp tủ lạnh mini).

Mô hình tham số hóa theo độ nhạy điển hình của máy nén kín:
  - công suất lạnh tăng ~3,5 %/K khi nhiệt độ bay hơi tăng
  - công suất lạnh giảm ~1,5 %/K khi nhiệt độ ngưng tụ tăng
  - điện năng: Q/COP với COP = η_Carnot·T_evap/(T_cond − T_evap), η = 0,40

Điểm danh định: 800 W lạnh tại bay hơi 6 °C / ngưng tụ 42 °C (theo BOM).
Đây là mô hình kỹ thuật tham số, không phải bản đồ nhà sản xuất.
"""
Q_RATED = 800.0     # W
T_EVAP_REF = 6.0    # °C
T_COND_REF = 42.0   # °C
COP_ETA = 0.40
K_EVAP = 0.035      # 1/K
K_COND = 0.015      # 1/K


def capacity(t_evap: float, t_cond: float) -> float:
    """Công suất lạnh khả dụng (W)."""
    q = Q_RATED * (1 + K_EVAP * (t_evap - T_EVAP_REF)) * (1 - K_COND * (t_cond - T_COND_REF))
    return max(q, 0.25 * Q_RATED)


def cop(t_evap: float, t_cond: float) -> float:
    """COP làm lạnh (Carnot × hiệu suất thực)."""
    te = t_evap + 273.15
    tc = t_cond + 273.15
    return max(1.0, COP_ETA * te / max(tc - te, 1.0))


def power(t_evap: float, t_cond: float, q_cool: float) -> float:
    """Công suất điện máy nén (W)."""
    return q_cool / cop(t_evap, t_cond)
