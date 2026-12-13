"""
Mô hình tâm lý học khí ẩm (psychrometrics) cho dự án AWG - ĐBSCL.
Chỉ dùng thư viện chuẩn Python (math).

Công thức:
  - Áp suất hơi bão hoà: Magnus (WMO), es = 0.6112 kPa * exp(17.62 t / (243.12 + t))
  - Tính theo đơn vị SI cơ bản: t (°C), p (kPa), w (kg nước / kg không khí khô)
"""
import math

P_ATM = 101.325  # kPa


# -----------------------------------------------------------------------------
# Ẩm độ
# -----------------------------------------------------------------------------
def es_kpa(t_c: float) -> float:
    """Áp suất hơi bão hoà trên mặt nước (kPa) theo Magnus/WMO."""
    return 0.6112 * math.exp(17.62 * t_c / (243.12 + t_c))


def dew_point(t_c: float, rh: float) -> float:
    """Điểm sương (°C) từ nhiệt độ và độ ẩm tương đối (0..1)."""
    e = max(rh, 1e-6) * es_kpa(t_c)
    ln = math.log(e / 0.6112)
    return 243.12 * ln / (17.62 - ln)


def humidity_ratio(t_c: float, rh: float, p: float = P_ATM) -> float:
    """Độ ẩm riêng w (kg/kg không khí khô)."""
    e = min(rh * es_kpa(t_c), 0.99 * p)
    return 0.622 * e / (p - e)


def ws(t_c: float, p: float = P_ATM) -> float:
    """Độ ẩm riêng tại bão hoà w_s (kg/kg) ở nhiệt độ t."""
    e = es_kpa(t_c)
    return 0.622 * e / (p - e)


def rh_from_w(t_c: float, w: float, p: float = P_ATM) -> float:
    """Độ ẩm tương đối (0..1) từ nhiệt độ và độ ẩm riêng."""
    e = p * w / (0.622 + w)
    return e / es_kpa(t_c)


# -----------------------------------------------------------------------------
# Tính chất hỗn hợp không khí ẩm
# -----------------------------------------------------------------------------
def spec_volume(t_c: float, w: float, p: float = P_ATM) -> float:
    """Thể tích riêng (m3 / kg không khí khô)."""
    return 0.287042 * (t_c + 273.15) * (1.0 + 1.6078 * w) / p


def density(t_c: float, w: float, p: float = P_ATM) -> float:
    """Khối lượng riêng không khí ẩm (kg hỗn hợp / m3)."""
    return (1.0 + w) / spec_volume(t_c, w, p)


def cp_moist(w: float) -> float:
    """Nhiệt dung riêng đẳng áp không khí ẩm (kJ/kg dry-air K)."""
    return 1.006 + 1.86 * w


def enthalpy(t_c: float, w: float) -> float:
    """Entanpi không khí ẩm (kJ/kg không khí khô)."""
    return 1.006 * t_c + w * (2501.0 + 1.86 * t_c)


# -----------------------------------------------------------------------------
# Thành phần không khí (mô phỏng môi trường)
# -----------------------------------------------------------------------------
# Thành phần mol không khí khô - US Standard Atmosphere 1976
DRY_AIR_MOLE = {
    "N2": 0.78084,
    "O2": 0.20946,
    "Ar": 0.00934,
    "CO2": 0.00042,  # ~420 ppm, ĐBSCL có thể 430-450 ppm
    "Ne": 0.000018,
    "He": 0.00000524,
    "CH4": 0.0000017,
}


def air_composition(t_c: float, rh: float):
    """
    Thành phần mol của không khí ẩm (phần mol, tổng = 1) và độ ẩm riêng w.
    Trả về (dict thành phần, w).
    """
    w = humidity_ratio(t_c, rh)
    n_w = w / 0.622  # mol nước trên 1 mol không khí khô
    total = 1.0 + n_w
    dry_sum = sum(DRY_AIR_MOLE.values())
    comp = {k: (v / dry_sum) / total for k, v in DRY_AIR_MOLE.items()}
    comp["H2O"] = n_w / total
    return comp, w


def molar_mass_mix(t_c: float, rh: float) -> float:
    """Khối lượng mol trung bình của hỗn hợp (g/mol)."""
    comp, _ = air_composition(t_c, rh)
    ms = {"N2": 28.0134, "O2": 31.9988, "Ar": 39.948, "CO2": 44.0095,
          "Ne": 20.1797, "He": 4.0026, "CH4": 16.04, "H2O": 18.0153}
    return sum(comp[k] * ms[k] for k in comp)


if __name__ == "__main__":
    # Kiểm tra nhanh điểm thiết kế 30 °C / 85 %
    t, rh = 30.0, 0.85
    print(f"es({t})        = {es_kpa(t):.3f} kPa")
    print(f"dew point     = {dew_point(t, rh):.2f} C")
    print(f"w             = {humidity_ratio(t, rh):.5f} kg/kg")
    print(f"rh từ w       = {rh_from_w(t, humidity_ratio(t, rh)):.3f}")
    print(f"density       = {density(t, humidity_ratio(t, rh)):.4f} kg/m3")
    comp, w = air_composition(t, rh)
    print("thành phần mol (%):")
    for k, v in comp.items():
        print(f"  {k:4s} {v * 100:8.4f}")
    print(f"M_mix         = {molar_mass_mix(t, rh):.3f} g/mol")
