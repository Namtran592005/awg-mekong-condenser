"""
controller.py - Mô phỏng cơ chế điều khiển bồn nước (phút, 24 giờ).

Cơ chế:
  - Bồn 10 L, công tắc phao hai mức: BẬT máy nén khi mức ≤ 3 L, TẮT khi đầy 10 L.
  - Bảo vệ máy nén: chạy tối thiểu 10 phút, nghỉ tối thiểu 5 phút giữa hai lần chạy.
  - Nhu cầu hộ 3 người: 15 L/ngày theo khung giờ nấu ăn / uống nước.
"""
TANK_L = 10.0
START_LEVEL = 3.0
MIN_ON_MIN = 10
MIN_OFF_MIN = 5

# (giờ bắt đầu, giờ kết thúc, lít/ngày trong khoảng) - tổng 15 L
DEMAND = [
    (6.0, 8.0, 5.0),      # sáng: uống, nấu ăn
    (8.0, 11.0, 0.75),    # rải rác
    (11.0, 13.0, 3.5),    # trưa
    (17.0, 19.5, 5.0),    # tối
    (20.0, 22.0, 0.75),   # rải rác
]
DEMAND_DAY_L = sum(x[2] for x in DEMAND)


def demand_lpm(minute_of_day: int) -> float:
    """Nhu cầu (L/phút) tại phút thứ `minute_of_day`."""
    h = minute_of_day / 60.0
    for h0, h1, liters in DEMAND:
        if h0 <= h < h1:
            return liters / ((h1 - h0) * 60.0)
    return 0.0


def simulate_day(production, tank_start=START_LEVEL, demand_scale=1.0, cap=TANK_L):
    """
    Mô phỏng 1 ngày ở độ phân giải phút.

    production: list 24 phần tử (nước L/h, điện W) của từng giờ.
    Trả về dict tổng hợp + mức bồn cuối ngày.
    """
    level = tank_start
    on = False
    on_min = 0
    off_min = 999
    produced = delivered = unmet = overflow = kwh = 0.0
    run_min = 0
    for minute in range(1440):
        lph, watts = production[minute // 60]

        # --- điều khiển máy nén ---
        if not on and level <= START_LEVEL and off_min >= MIN_OFF_MIN:
            on = True
            on_min = 0
        elif on and level >= cap - 1e-9 and on_min >= MIN_ON_MIN:
            on = False
            off_min = 0

        # --- sản xuất ---
        if on:
            rate = lph / 60.0
            added = min(rate, cap - level)
            level += added
            produced += added
            overflow += rate - added
            kwh += watts / 1000.0 / 60.0
            on_min += 1
            run_min += 1
        else:
            off_min += 1

        # --- nhu cầu ---
        d = demand_lpm(minute) * demand_scale
        take = min(d, level)
        level -= take
        delivered += take
        unmet += d - take

    return {"produced": produced, "delivered": delivered, "unmet": unmet,
            "overflow": overflow, "run_min": run_min, "kwh": kwh, "tank_end": level}


if __name__ == "__main__":
    prod = [(1.0, 250.0)] * 24     # thử: 1 L/h, 250 W cả ngày
    r = simulate_day(prod)
    print(r)
