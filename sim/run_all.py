"""
Chạy toàn bộ mô phỏng và xuất kết quả:
  - results/design_point.json   điểm thiết kế 30 °C / 85 %
  - results/monthly.csv         kết quả theo tháng
  - results/year_summary.json   tổng hợp năm
  - results/air_composition.json thành phần không khí ẩm ĐBSCL
"""
import csv
import json
import os

from climate_year import run_year
from energy_model import design_point
from psychro import air_composition, dew_point, humidity_ratio, molar_mass_mix

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results")


def main():
    os.makedirs(OUT, exist_ok=True)

    # 1. Điểm thiết kế
    dp = design_point(30.0, 0.85)
    with open(os.path.join(OUT, "design_point.json"), "w", encoding="utf-8") as f:
        json.dump(dp, f, indent=2, ensure_ascii=False)
    print("=== Điểm thiết kế 30 °C / 85 % RH ===")
    print(f"  Nước:        {dp['water_lph']:.3f} L/h  ({dp['lpd_24h']:.1f} L/ngày)")
    print(f"  Tải lạnh:    {dp['q_w']:.0f} W")
    print(f"  Điện:        {dp['power_w']:.0f} W")
    print(f"  COP:         {dp['cop']:.2f}")
    print(f"  Hiệu suất:   {dp['kwh_per_l']:.3f} kWh/L")

    # 2. Thành phần không khí
    comp, w = air_composition(30.0, 0.85)
    air = {
        "dieu_kien": "30 °C, 85 % RH (đại diện ĐBSCL mùa mưa)",
        "do_am_rieng_kg_kg": round(w, 5),
        "diem_suong_c": round(dew_point(30.0, 0.85), 2),
        "khoi_luong_mol_g_mol": round(molar_mass_mix(30.0, 0.85), 3),
        "thanh_phan_mol_phan_tram": {k: round(v * 100, 4) for k, v in comp.items()},
    }
    with open(os.path.join(OUT, "air_composition.json"), "w", encoding="utf-8") as f:
        json.dump(air, f, indent=2, ensure_ascii=False)
    print("\n=== Thành phần không khí ẩm (mol %) ===")
    for k, v in comp.items():
        print(f"  {k:4s} {v * 100:8.4f}")

    # 3. Mô phỏng năm
    rows, summary = run_year()
    with open(os.path.join(OUT, "monthly.csv"), "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        wr.writeheader()
        wr.writerows(rows)
    with open(os.path.join(OUT, "year_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    print("\n=== Mô phỏng năm ĐBSCL ===")
    print(f"{'Tháng':9s} {'T':>5s} {'RH':>5s} {'L/ngày':>8s} {'kWh/L':>7s} "
          f"{'kWh/ngày':>9s} {'kWh/ngày(15L)':>13s}")
    for r in rows:
        print(f"{r['month']:9s} {r['t']:5.1f} {r['rh']:5.0f} {r['lpd']:8.2f} "
              f"{r['kwh_per_l']:7.3f} {r['kwh_day']:9.2f} {r['kwh_day_service']:13.2f}")
    print("\nTổng hợp năm:")
    for k, v in summary.items():
        print(f"  {k:22s} = {v:.3f}" if isinstance(v, float) else f"  {k:22s} = {v}")


if __name__ == "__main__":
    main()
