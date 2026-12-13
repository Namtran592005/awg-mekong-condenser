"""
Bảng tra môi trường: điểm sương, độ ẩm riêng, tốc độ ngưng nước tại dàn lạnh 9 °C
cho các tổ hợp nhiệt độ / độ ẩm tương đối thường gặp ở ĐBSCL.
Xuất results/psychro_table.csv (dùng cho tài liệu thiết kế).
"""
import csv
import os

from energy_model import step
from psychro import dew_point, humidity_ratio

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results")

T_RANGE = [22, 24, 26, 28, 30, 32, 34, 36]
RH_RANGE = [60, 70, 75, 80, 85, 90, 95]


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = []
    for t in T_RANGE:
        for rh in RH_RANGE:
            r = step(t, rh / 100.0)
            rows.append({
                "t_c": t, "rh_pct": rh,
                "dew_point_c": round(dew_point(t, rh / 100.0), 2),
                "w_g_kg": round(humidity_ratio(t, rh / 100.0) * 1000, 2),
                "water_lph": round(r["water_lph"], 3),
                "power_w": round(r["power_w"], 1),
                "kwh_per_l": round((r["power_w"] / 1000) / r["water_lph"], 3)
                if r["water_lph"] > 0.02 else 0.0,
            })
    path = os.path.join(OUT, "psychro_table.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        wr.writeheader()
        wr.writerows(rows)
    print(f"Đã ghi {path} ({len(rows)} dòng)")


if __name__ == "__main__":
    main()
