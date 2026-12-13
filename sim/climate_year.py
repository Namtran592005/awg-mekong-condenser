"""
Mô phỏng khí hậu năm cho Đồng bằng sông Cửu Long (tham chiếu Cần Thơ/An Giang).

Chu trình ngày: nhiệt độ dao động hình sin (biên độ 3.5 K, cực đại 15 giờ),
độ ẩm riêng tuyệt đối giữ theo trung bình tháng (đúng vật lý: w ít đổi trong ngày,
độ ẩm tương đối nghịch biến với nhiệt độ).

Số liệu khí hậu: trung bình tháng đặc trưng ĐBSCL (Tây Nam Bộ, 2000-2020):
  nhiệt độ 26.6-28.3 °C, độ ẩm 74-87 % -> rất thuận lợi cho AWG quanh năm.
"""
import math

from energy_model import step
from psychro import humidity_ratio, rh_from_w

# (tên, T trung bình °C, RH trung bình %, số ngày)
MONTHS = [
    ("Tháng 1",  25.0, 79.0, 31),
    ("Tháng 2",  25.8, 76.0, 28),
    ("Tháng 3",  27.2, 74.0, 31),
    ("Tháng 4",  28.3, 77.0, 30),
    ("Tháng 5",  28.0, 82.0, 31),
    ("Tháng 6",  27.3, 85.0, 30),
    ("Tháng 7",  27.0, 86.0, 31),
    ("Tháng 8",  27.0, 86.0, 31),
    ("Tháng 9",  26.9, 87.0, 30),
    ("Tháng 10", 26.9, 85.0, 31),
    ("Tháng 11", 26.6, 82.0, 30),
    ("Tháng 12", 25.6, 80.0, 31),
]

DIURNAL_AMP = 3.5
SERVICE_TARGET_LPD = 15.0   # nhu cầu nước uống + nấu ăn hộ 3 người (L/ngày)


def run_year(service_target_lpd: float = SERVICE_TARGET_LPD):
    """
    Chạy mô phỏng 8760 giờ.
    Trả về danh sách kết quả tháng và tổng hợp năm.

    Chế độ 1 (tiềm năng tối đa): máy chạy hết công suất khi đủ ẩm.
    Chế độ 2 (phục vụ 15 L/ngày): máy nén chạy chu kỳ (duty cycling) để đúng nhu cầu;
    năng lượng hữu ích = năng lượng phục vụ sản xuất, phần dư bị cắt.
    """
    rows = []
    tot_l = tot_kwh = tot_kwh_svc = 0.0
    max_lpd = 0.0
    min_lpd = 1e9
    days_year = 0
    for name, tmean, rhmean, days in MONTHS:
        w_day = humidity_ratio(tmean, rhmean / 100.0)
        ml = mkwh = mkwh_svc = 0.0
        for _ in range(days):
            dl = dkwh = 0.0
            hours_potential = []
            for h in range(24):
                t = tmean + DIURNAL_AMP * math.cos(2 * math.pi * (h - 15) / 24)
                rh = min(1.0, max(0.3, rh_from_w(t, w_day)))
                r = step(t, rh)
                dl += r["water_lph"]
                dkwh += r["power_w"] / 1000.0
            # chế độ phục vụ: nếu vượt nhu cầu, cắt bớt theo tỉ lệ (chu kỳ chạy)
            if dl > service_target_lpd:
                dkwh_svc = dkwh * service_target_lpd / dl
                dl_svc = service_target_lpd
            else:
                dkwh_svc = dkwh
                dl_svc = dl
            ml += dl
            mkwh += dkwh
            mkwh_svc += dkwh_svc
            max_lpd = max(max_lpd, dl)
            min_lpd = min(min_lpd, dl)
            days_year += 1
        rows.append({
            "month": name, "t": tmean, "rh": rhmean,
            "lpd": ml / days, "kwh_per_l": mkwh / max(ml, 1e-9),
            "kwh_day": mkwh / days, "kwh_day_service": mkwh_svc / days,
        })
        tot_l += ml
        tot_kwh += mkwh
        tot_kwh_svc += mkwh_svc

    summary = {
        "days": days_year,
        "avg_lpd": tot_l / days_year,
        "max_lpd": max_lpd,
        "min_lpd": min_lpd,
        "kwh_per_l_year": tot_kwh / max(tot_l, 1e-9),
        "kwh_day_max_mode": tot_kwh / days_year,
        "kwh_per_l_service": tot_kwh_svc / (service_target_lpd * days_year),
        "kwh_day_service": tot_kwh_svc / days_year,
        "service_target_lpd": service_target_lpd,
    }
    return rows, summary


if __name__ == "__main__":
    rows, s = run_year()
    print(f"{'Tháng':9s} {'T':>5s} {'RH':>5s} {'L/ngày':>8s} {'kWh/L':>7s} {'kWh/ngày':>9s}")
    for r in rows:
        print(f"{r['month']:9s} {r['t']:5.1f} {r['rh']:5.0f} {r['lpd']:8.2f} "
              f"{r['kwh_per_l']:7.3f} {r['kwh_day']:9.2f}")
    print("\nTổng hợp năm:")
    for k, v in s.items():
        print(f"  {k:20s} = {v:.3f}")
