"""
field_test.py - Kiểm thử khả năng thực tế của thiết kế trong sandbox.

Mỗi kịch bản chạy mô hình hệ thống ghép nối (quạt + dàn 1-D + máy nén) và
so với chỉ tiêu hộ 3 người: 15 L/ngày.
"""
from system import run_point

TARGET_LPD = 15.0  # nhu cầu hộ 3 người (L/ngày)

# (tên, nhiệt độ °C, RH 0..1, trở lực lọc bẩn thêm Pa)
SCENARIOS = [
    ("Điểm thiết kế 30/85", 30.0, 0.85, 0.0),
    ("Mùa khô (T1) 25/79", 25.0, 0.79, 0.0),
    ("Mùa mưa (T9) 27/87", 26.9, 0.87, 0.0),
    ("Đêm mát 22/90", 22.0, 0.90, 0.0),
    ("Trưa nắng gắt 36/60", 36.0, 0.60, 0.0),
    ("Lọc bẩn +25 Pa (30/85)", 30.0, 0.85, 25.0),
    ("Xấu nhất: 34/50 + lọc bẩn", 34.0, 0.50, 25.0),
    ("Cực đoan 60/60", 60.0, 0.60, 0.0),
]


def main():
    print(f"{'Kịch bản':30s} {'L/h':>5s} {'L/ngày':>7s} {'W':>5s} "
          f"{'kWh/L':>6s} {'T_bh':>5s} {'gió L/s':>7s}  Đánh giá")
    rows = []
    for name, t, rh, extra in SCENARIOS:
        r = run_point(t, rh, extra_dp=extra)
        lpd = r["water_lph"] * 24
        if r["water_lph"] <= 0:
            verdict = "DỪNG bảo vệ"
        elif lpd >= TARGET_LPD:
            verdict = "ĐẠT"
        else:
            verdict = f"THIẾU {TARGET_LPD - lpd:.1f} L/ngày"
        print(f"{name:30s} {r['water_lph']:5.2f} {lpd:7.1f} {r['power_w']:5.0f} "
              f"{r['kwh_per_l']:6.3f} {r['t_evap']:5.1f} {r['airflow_ls']:7.1f}  {verdict}")
        rows.append((name, r, lpd, verdict))

    # hiệu ứng lọc bẩn lên lưu lượng và năng suất
    clean = run_point(30.0, 0.85, extra_dp=0.0)
    dirty = run_point(30.0, 0.85, extra_dp=25.0)
    very_dirty = run_point(30.0, 0.85, extra_dp=50.0)
    print("\nẢnh hưởng lọc bẩn tại 30 °C / 85 %:")
    for label, r in (("sạch 0 Pa", clean), ("+25 Pa", dirty), ("+50 Pa", very_dirty)):
        print(f"  {label:10s}: gió {r['airflow_ls']:5.1f} L/s  "
              f"{r['water_lph']:.2f} L/h  {r['kwh_per_l']:.3f} kWh/L")
    drop = 100 * (1 - dirty["water_lph"] / clean["water_lph"])
    print(f"  -> lọc bẩn +25 Pa làm giảm {drop:.0f} % năng suất")
    return rows


if __name__ == "__main__":
    main()
