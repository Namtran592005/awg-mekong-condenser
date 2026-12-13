"""
run_system.py - Chạy sandbox mô phỏng nâng cao:
  1. Điểm thiết kế tại 30 °C / 85 %
  2. Dải môi trường 20-60 °C
  3. Mô phỏng năm ĐBSCL + cơ chế điều khiển bồn nước (hộ 3 người, 15 L/ngày)
Xuất results/system_summary.json và results/system_monthly.csv.
"""
import csv
import json
import math
import os

from climate_year import DIURNAL_AMP, MONTHS
from controller import DEMAND_DAY_L, simulate_day
from psychro import humidity_ratio, rh_from_w
from system import run_point

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results")


def main():
    os.makedirs(OUT, exist_ok=True)

    # ------------------------------------------------------------ 1. điểm thiết kế
    dp = run_point(30.0, 0.85)
    print("=== Điểm thiết kế 30 °C / 85 % RH (sandbox nâng cao) ===")
    print(f"  Nước:        {dp['water_lph']:.3f} L/h  ({dp['water_lph'] * 24:.1f} L/ngày)")
    print(f"  Gió:         {dp['airflow_ls']:.0f} L/s")
    print(f"  T bay hơi:   {dp['t_evap']:.1f} °C   (chế độ {dp['tank_mode']})")
    print(f"  Tải lạnh:    {dp['q_w']:.0f} W")
    print(f"  COP:         {dp['cop']:.2f}")
    print(f"  Điện:        {dp['power_w']:.0f} W")
    print(f"  Hiệu suất:   {dp['kwh_per_l']:.3f} kWh/L")

    # ------------------------------------------------------------ 2. dải môi trường
    print("\n=== Dải môi trường (RH 60 %) ===")
    env = []
    for t in range(20, 61, 5):
        r = run_point(float(t), 0.60)
        env.append({"t": t, **r})
        print(f"  {t:2d} °C: {r['water_lph']:6.2f} L/h  {r['power_w']:5.0f} W  "
              f"{r['kwh_per_l']:.3f} kWh/L  T_evap {r['t_evap']:4.1f}  [{r['status']}]")

    # ------------------------------------------------- 3. mô phỏng năm + điều khiển
    print("\n=== Mô phỏng năm ĐBSCL + cơ chế điều khiển (15 L/ngày, bồn 10 L) ===")
    monthly = []
    tank = 3.0
    tot = {"produced": 0.0, "delivered": 0.0, "unmet": 0.0, "overflow": 0.0,
           "run_min": 0.0, "kwh": 0.0, "days": 0}
    for name, tmean, rhmean, days in MONTHS:
        w_day = humidity_ratio(tmean, rhmean / 100)
        prod = []
        for h in range(24):
            t = tmean + DIURNAL_AMP * math.cos(2 * math.pi * (h - 15) / 24)
            rh = min(1.0, max(0.3, rh_from_w(t, w_day)))
            r = run_point(t, rh)
            prod.append((r["water_lph"], r["power_w"]))
        day = {"produced": 0.0, "delivered": 0.0, "unmet": 0.0, "overflow": 0.0,
               "run_min": 0.0, "kwh": 0.0}
        for _ in range(days):
            r = simulate_day(prod, tank_start=tank)
            tank = r["tank_end"]
            for k in day:
                day[k] += r[k]
            tot["days"] += 1
        for k in day:
            tot[k] += day[k]
        monthly.append({"month": name, **{k: day[k] / days for k in day}})
        print(f"  {name:9s}: cấp {day['delivered'] / days:5.1f} L/ngày  thiếu "
              f"{day['unmet'] / days:4.2f}  chạy {day['run_min'] / days / 60:4.1f} h  "
              f"{day['kwh'] / days:4.2f} kWh")

    summary = {
        "design_point": dp,
        "envelope": env,
        "year": {
            "avg_delivered_lpd": tot["delivered"] / tot["days"],
            "avg_unmet_lpd": tot["unmet"] / tot["days"],
            "avg_produced_lpd": tot["produced"] / tot["days"],
            "kwh_per_day": tot["kwh"] / tot["days"],
            "kwh_per_delivered_l": tot["kwh"] / max(tot["delivered"], 1e-9),
            "run_hours_per_day": tot["run_min"] / tot["days"] / 60,
            "demand_lpd": DEMAND_DAY_L,
        },
    }
    with open(os.path.join(OUT, "system_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    with open(os.path.join(OUT, "system_monthly.csv"), "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=list(monthly[0].keys()))
        wr.writeheader()
        wr.writerows(monthly)

    y = summary["year"]
    print("\n=== Tổng hợp năm ===")
    print(f"  Cấp nước trung bình: {y['avg_delivered_lpd']:.1f} L/ngày (nhu cầu {y['demand_lpd']:.0f})")
    print(f"  Thiếu hụt:          {y['avg_unmet_lpd']:.2f} L/ngày")
    print(f"  Điện:               {y['kwh_per_day']:.2f} kWh/ngày")
    print(f"  Hiệu suất:          {y['kwh_per_delivered_l']:.3f} kWh/L")
    print(f"  Giờ chạy:           {y['run_hours_per_day']:.1f} h/ngày")


if __name__ == "__main__":
    main()
