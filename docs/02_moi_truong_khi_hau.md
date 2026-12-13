# 02 - Môi trường khí hậu và không khí ĐBSCL

Đây là mô hình môi trường dùng cho bài toán: **độ ẩm, nhiệt độ, thành phần không khí**.

## 1. Khí hậu năm (đại diện Cần Thơ / Tây Nam Bộ)

Nguồn: trung bình tháng đặc trưng 2000-2020 (nhiệt độ 26,6 - 28,3 °C; RH 74 - 87 %).
Mô phỏng chi tiết: `sim/climate_year.py`.

| Tháng | T (°C) | RH (%) | Điểm sương (°C)* | w (g/kg)* | Nước (L/ngày)** |
|-------|--------|--------|------------------|----------|-----------------|
| 1  | 25,0 | 79 | 21,1 | 15,7 | 12,9 |
| 2  | 25,8 | 76 | 21,2 | 15,9 | 13,1 |
| 3  | 27,2 | 74 | 22,2 | 16,8 | 14,4 |
| 4  | 28,3 | 77 | 23,9 | 18,7 | 17,0 |
| 5  | 28,0 | 82 | 24,6 | 19,6 | 18,2 |
| 6  | 27,3 | 85 | 24,6 | 19,5 | 17,9 |
| 7  | 27,0 | 86 | 24,5 | 19,4 | 17,7 |
| 8  | 27,0 | 86 | 24,5 | 19,4 | 17,7 |
| 9  | 26,9 | 87 | 24,6 | 19,5 | 17,7 |
| 10 | 26,9 | 85 | 24,2 | 19,0 | 17,3 |
| 11 | 26,6 | 82 | 23,3 | 18,0 | 16,0 |
| 12 | 25,6 | 80 | 21,9 | 16,5 | 14,0 |

\* tại T, RH trung bình tháng. \** kết quả mô hình (dàn 9 °C, 14 L/s, xem tài liệu 03).

**Kết luận khí hậu:** ĐBSCL là vùng "lý tưởng" cho AWG - độ ẩm riêng luôn ≥ 15 g/kg
(quanh năm thuộc mùa "ẩm" của giản đồ tâm lý), điểm sương 21 - 25 °C, không có mùa khô
kiệt ẩm như miền Trung. Không cần chu trình hút ẩm bằng hấp phụ (desiccant).

## 2. Thành phần không khí ẩm (mô phỏng tại 30 °C / 85 % RH)

`sim/psychro.py` - thành phần mol không khí khô theo US Standard Atmosphere 1976,
cộng hơi nước theo độ ẩm riêng w = 22,9 g/kg:

| Thành phần | Phần mol (%) | Ghi chú |
|-----------|--------------|---------|
| N₂  | 75,31 | thành phần chính |
| O₂  | 20,20 | |
| Ar  | 0,90  | khí trơ |
| CO₂ | 0,041 | ~420 ppm (ĐBSCL 430-450 ppm) |
| H₂O | 3,55  | **thay đổi 2,5 - 3,1 % theo mùa** |
| Ne, He, CH₄ | < 0,003 | không đáng kể |

- Khối lượng mol hỗn hợp: **28,58 g/mol** (khô: 28,97).
- Khối lượng riêng không khí ẩm 30 °C/85 %: **1,150 kg/m³**.
- Nhiệt dung đẳng áp: 1,049 kJ/(kg·K) tính theo kg không khí khô.

## 3. Đặc thù môi trường ĐBSCL cần lưu ý

| Yếu tố | Đặc điểm | Ảnh hưởng thiết kế |
|--------|----------|-------------------|
| Độ ẩm cao quanh năm | w 15 - 20 g/kg | năng suất ổn định, ít cần máy chạy không tải |
| Mùa khô (12-4) RH 74-79 % | điểm sương ~21-24 °C | năng suất giảm ~25 % so mùa mưa |
| Nhiệt độ cao trưa | 32-36 °C | COP máy nén giảm -> nên hút khí ban đêm/sáng |
| Bụi PM2.5 mùa khô | 20 - 40 µg/m³ | lọc G4 + carbon thay được |
| Muối biển gần cửa sông | aerosol NaCl mùa khô | khung, dàn nên dùng nhôm phủ / inox 304 |
| Mưa lớn mùa mưa | 1.500 - 2.400 mm/năm | che mưa miệng hút, lỗ thoát nước |

## 4. Giản đồ tâm lý (dải thiết kế)

Bảng tra đầy đủ được sinh tự động: `sim/results/psychro_table.csv`
(T 22-36 °C × RH 60-95 % -> điểm sương, w, năng suất, điện năng).

Trích các điểm đặc trưng (dàn lạnh 9 °C, 14 L/s):

| T (°C) | RH (%) | Điểm sương | w (g/kg) | Nước (L/h) | Điện (W) | kWh/L |
|--------|--------|-----------|----------|------------|----------|-------|
| 24 | 85 | 21,3 | 15,9 | 0,55 | 120 | 0,218 |
| 26 | 70 | 20,1 | 14,8 | 0,48 | 127 | 0,264 |
| 30 | 75 | 25,1 | 20,1 | 0,79 | 200 | 0,254 |
| 30 | 85 | 27,2 | 22,9 | 0,94 | 238 | 0,252 |
| 32 | 75 | 27,0 | 22,6 | 0,93 | 247 | 0,266 |
| 32 | 85 | 29,2 | 25,8 | 1,10 | 291 | 0,264 |
| 34 | 70 | 27,8 | 23,7 | 0,99 | 275 | 0,279 |
| 36 | 60 | 27,0 | 22,6 | 0,93 | 272 | 0,293 |

> Nhận xét: trong dải ĐBSCL, năng suất dao động ~0,4 - 1,1 L/h; điện năng riêng
> ~0,22 - 0,29 kWh/L. Điều kiện càng ẩm càng hiệu quả (nhiều nước ngưng hơn trên cùng
> một đơn vị công nén). Từ 32 °C/90 % trở lên máy nén đạt công suất tối đa 800 W nên
> năng suất bị giới hạn (xem tài liệu 03).

## 5. Dải môi trường mở rộng 20 - 60 °C (RH trung bình 60 %)

Yêu cầu vận hành: 20 - 60 °C, độ ẩm theo thời tiết (trung bình 60 %). Mô phỏng:
`sim/envelope_test.py` -> `sim/results/envelope.csv` (T 20-60 °C × RH 40-80 %).

| T môi trường | Dàn lạnh | Nước (L/h) | Điện (W) | kWh/L | Trạng thái |
|--------------|----------|------------|----------|-------|------------|
| 20 °C | 6,0 °C | 0,20 | 82 | 0,42 | bình thường |
| 24 °C | 9,0 °C | 0,27 | 99 | 0,37 | bình thường |
| 28 °C | 9,0 °C | 0,45 | 150 | 0,34 | bình thường |
| 32 °C | 9,0 °C | 0,66 | 204 | 0,31 | bình thường |
| 36 °C | 9,0 °C | 0,93 | 272 | 0,29 | bình thường |
| 40 °C | 9,0 °C | 1,05 | 336 | 0,32 | bình thường |
| 44 °C | 9,0 °C | 1,00 | 346 | 0,35 | bình thường |
| 48 °C | 9,0 °C | 0,94 | 354 | 0,38 | suy giảm |
| 52 °C | 9,0 °C | 0,88 | 420 | 0,48 | suy giảm |
| 56 °C | 9,0 °C | 0,83 | 422 | 0,51 | giới hạn |
| 60 °C | 9,0 °C | 0,77 | 420 | 0,54 | giới hạn - giám sát |

Điểm biên (từ CSV):

| Điều kiện | Nước (L/h) | Điện (W) | kWh/L | Ghi chú |
|-----------|------------|----------|-------|---------|
| 20 °C / 40 % | 0,04 | 56 | 1,38 | ẩm thấp + mát: năng suất rất thấp |
| 20 °C / 80 % | 0,30 | 70 | 0,24 | rất hiệu quả |
| 60 °C / 40 % | 0,77 | 420 | 0,54 | giới hạn bởi công suất máy nén |
| 60 °C / 80 % | 0,77 | 420 | 0,54 | giới hạn bởi công suất máy nén |

> Kết luận: máy vận hành được toàn dải 20-60 °C. Hiệu quả tốt nhất 28-38 °C; trên
> 45 °C hiệu suất giảm do nhiệt độ ngưng tụ cao (chấp nhận được, vẫn tạo nước);
> trên 60 °C máy tự dừng bảo vệ. Ở 20 °C năng suất thấp vì độ ẩm tuyệt đối thấp -
> đây là giới hạn vật lý của AWG, không phải lỗi thiết kế.
