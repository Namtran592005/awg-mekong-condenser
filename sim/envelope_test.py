"""
Kiểm tra dải môi trường làm việc 20 - 60 °C, độ ẩm trung bình 60 % (theo dự báo thời tiết).
Xuất results/envelope.csv và in bảng tóm tắt.
"""
import csv
import os

from energy_model import step

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results")

T_RANGE = list(range(20, 61, 2))          # 20, 22, ... 60 °C
RH_RANGE = [40, 50, 60, 70, 80]


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = []
    for t in T_RANGE:
        for rh in RH_RANGE:
            r = step(t, rh / 100.0)
            rows.append({
                "t_c": t, "rh_pct": rh,
                "t_coil_c": round(r["t_coil"], 1),
                "water_lph": round(r["water_lph"], 3),
                "power_w": round(r["power_w"], 1),
                "kwh_per_l": round((r["power_w"] / 1000) / r["water_lph"], 3)
                if r["water_lph"] > 0.02 else 0.0,
                "status": r["status"],
            })
    path = os.path.join(OUT, "envelope.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        wr.writeheader()
        wr.writerows(rows)
    print(f"Đã ghi {path}\n")

    print("Dải 20-60 °C tại RH = 60 % (trung bình thời tiết):")
    print(f"{'T (°C)':>7s} {'dàn °C':>7s} {'nước L/h':>9s} {'điện W':>7s} "
          f"{'kWh/L':>6s}  trạng thái")
    for r in rows:
        if r["rh_pct"] == 60:
            print(f"{r['t_c']:7d} {r['t_coil_c']:7.1f} {r['water_lph']:9.3f} "
                  f"{r['power_w']:7.1f} {r['kwh_per_l']:6.3f}  {r['status']}")


if __name__ == "__main__":
    main()
