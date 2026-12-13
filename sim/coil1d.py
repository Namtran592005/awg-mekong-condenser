"""
coil1d.py - Mô hình dàn lạnh ngưng tụ 1 chiều (theo chiều dòng khí).

Phương pháp:
  - Chia dàn thành các hàng ống dọc chiều khí (mặc định 8 hàng).
  - Mỗi hàng giải bằng ε-NTU cho dàn ƯỚT (đồng thời truyền nhiệt + truyền khối,
    giả thiết Lewis = 1): động lực là entanpi, hằng số mũ là NTU ướt.
  - Hiệu suất cánh theo xấp xỉ Schmidt cho cánh tròn trên ống tròn.
  - Trở lực không khí theo công thức lõi Kays & London (ma sát + gia tốc).
  - Mọi tương quan là ước lượng kỹ thuật có tài liệu hóa (±20-30 %), không phải
    kết quả CFD hay thực nghiệm.

Đơn vị SI: m, kg, s, K, W.
"""
import math
from dataclasses import dataclass

from psychro import cp_moist, enthalpy, humidity_ratio, ws

RHO_AIR = 1.15      # kg/m3 trung bình (không khí ẩm ĐBSCL)
MU_AIR = 1.85e-5    # Pa.s
K_AIR = 0.026      # W/m.K
PR_AIR = 0.71


@dataclass
class CoilGeometry:
    """Hình học dàn lạnh 200 x 150 x 110 mm (theo tài liệu thiết kế)."""
    face_w: float = 0.200      # x - chiều dài ống
    face_h: float = 0.150      # z - chiều cao mặt cắt
    depth: float = 0.110       # y - chiều sâu dòng khí
    rows: int = 8             # số hàng ống theo chiều sâu
    tubes_per_row: int = 6    # số ống mỗi hàng theo chiều cao
    tube_od: float = 0.00952
    row_pitch: float = 0.015   # bước ống theo y
    col_pitch: float = 0.025   # bước ống theo z
    fin_pitch: float = 0.002
    fin_t: float = 0.00012
    k_fin: float = 205.0       # nhôm W/mK

    @property
    def n_fins(self) -> int:
        return int(self.face_w / self.fin_pitch)

    @property
    def n_tubes(self) -> int:
        return self.rows * self.tubes_per_row

    def area_fin(self) -> float:
        """Tổng diện tích cánh hai mặt (m2)."""
        r = self.tube_od / 2
        per_fin = 2 * (self.depth * self.face_h - self.tubes_per_row * math.pi * r * r)
        return self.n_fins * per_fin

    def area_tube(self) -> float:
        """Diện tích ống lộ ra giữa các cánh (m2)."""
        exposed = self.face_w - self.n_fins * self.fin_t
        return self.n_tubes * math.pi * self.tube_od * exposed

    def area_total(self) -> float:
        return self.area_fin() + self.area_tube()

    def area_free(self) -> float:
        """Diện tích thông gió nhỏ nhất (m2): mặt cắt trừ cánh và ống."""
        gap_ratio = 1 - self.fin_t / self.fin_pitch
        return self.face_w * self.face_h * gap_ratio * (
            1 - self.tubes_per_row * self.tube_od / self.face_h)

    def sigma(self) -> float:
        """Tỷ số diện tích thông gió nhỏ nhất / mặt cắt đón gió (x-z)."""
        return self.area_free() / (self.face_w * self.face_h)

    def dh(self) -> float:
        """Đường kính thuỷ lực khe cánh (khe song song b rộng >> h)."""
        return 2 * (self.fin_pitch - self.fin_t)


def h_air(v_face: float) -> float:
    """
    Hệ số truyền nhiệt phía không khí (W/m2K) - ước lượng cho chùm ống so le có cánh.
    Dạng tương quan Hilpert rút gọn: h = 45 * v^0,6  (v là tốc độ mặt cắt, m/s).
    Ở v = 1 m/s -> 45 W/m2K; v = 2 m/s -> 68 W/m2K (đúng bậc dữ liệu dàn lạnh thực).
    """
    return 45.0 * max(v_face, 0.02) ** 0.6


def fin_efficiency(h: float, geo: CoilGeometry) -> float:
    """Hiệu suất cánh tròn - xấp xỉ Schmidt."""
    r = geo.tube_od / 2
    # bán kính tương đương: cùng diện tích với ô mạng của 1 ống (chia đều mọi ống)
    cell = (geo.depth * geo.face_h) / geo.n_tubes
    R = math.sqrt(r * r + cell / math.pi)
    m = math.sqrt(2 * h / (geo.k_fin * geo.fin_t))
    phi = (R / r - 1) * (1 + 0.35 * math.log(R / r))
    X = m * (R - r) * phi
    if X < 1e-6:
        return 1.0
    return math.tanh(X) / X


def surface_efficiency(h: float, geo: CoilGeometry) -> float:
    """Hiệu suất bề mặt tổng η_o = (A_ống + η_cánh·A_cánh)/A_tổng."""
    eta = fin_efficiency(h, geo)
    return (geo.area_tube() + eta * geo.area_fin()) / geo.area_total()


def _t_from_h_w(h, w):
    """Đảo entanpi: t = (h - 2501 w) / (1.006 + 1.86 w)."""
    return (h - 2501.0 * w) / (1.006 + 1.86 * w)


def simulate(t_in, rh_in, t_evap, m_da, geo: CoilGeometry = CoilGeometry()):
    """
    Mô phỏng dàn 1 chiều.

    Tham số: t_in (°C), rh_in (0..1), t_evap (°C), m_da (kg/s không khí khô).
    Trả về dict: q_w (W), water_kg_s, t_out, w_out, dp_pa, row_states (list).
    """
    w_in = humidity_ratio(t_in, rh_in)
    h_in = enthalpy(t_in, w_in)

    v_face = m_da * 0.89 / (geo.face_w * geo.face_h)   # tốc độ mặt cắt (m/s)
    h = h_air(v_face)
    eta_o = surface_efficiency(h, geo)
    a_row = geo.area_total() / geo.rows

    t, w = t_in, w_in
    water = 0.0
    q_total = 0.0
    rows = []
    for _ in range(geo.rows):
        if t_evap >= t - 1e-3:         # dàn không lạnh hơn khí: không trao đổi
            break
        h_a = enthalpy(t, w)
        w_s = ws(t_evap)
        h_s = enthalpy(t_evap, w_s)
        cpm = cp_moist(w)             # kJ/kgK
        ntu = eta_o * h * a_row / (m_da * cpm * 1000.0)
        if w <= w_s:                  # hàng KHÔ: chỉ trao đổi nhiệt hiện
            t_out = t_evap + (t - t_evap) * math.exp(-ntu)
            w_out = w
        else:                         # hàng ƯỚT: ε-NTU theo entanpi, Lewis = 1
            h_out = h_s + (h_a - h_s) * math.exp(-ntu)
            w_out = w_s + (w - w_s) * math.exp(-ntu)
            t_out = _t_from_h_w(h_out, w_out)

        q_row = m_da * (h_a - enthalpy(t_out, w_out)) * 1000.0   # W
        water += m_da * (w - w_out)
        q_total += q_row
        rows.append({"q_w": q_row, "t_out": t_out, "w_out": w_out, "ntu": ntu})
        t, w = t_out, w_out

    # Trở lực lõi Kays & London: ma sát + gia tốc
    a_min = geo.area_free()
    G = m_da / a_min                                 # kg/m2s (khô; bỏ qua hơi nước)
    rho_in = 1.0 / (0.287 * (t_in + 273.15) * (1 + 1.6078 * w_in) / 101.325)
    rho_out = 1.0 / (0.287 * (t + 273.15) * (1 + 1.6078 * w) / 101.325)
    re = G * geo.dh() / MU_AIR
    f = max(24.0 / max(re, 1.0), 0.02) * 2.0          # Darcy, kể hệ số cánh thực
    dp = G * G / (2 * rho_in) * (
        (1 + geo.sigma() ** 2) * (rho_in / rho_out - 1)
        + f * (geo.area_total() / a_min) * (rho_in / ((rho_in + rho_out) / 2))
    )
    dp *= 1.3                                        # bề mặt ướt, nước bám cánh
    return {"q_w": q_total, "water_kg_s": water, "t_out": t, "w_out": w,
            "dp_pa": dp, "row_states": rows, "h_air": h, "eta_o": eta_o}
