# 03 - Tính toán nhiệt động

Mã nguồn: `sim/psychro.py`, `sim/energy_model.py`, `sim/climate_year.py`.
Chạy: `python sim/run_all.py` (không cần thư viện ngoài).

## 1. Công thức dùng trong mô hình

**Ẩm độ** (SI, p = 101,325 kPa):

- Áp suất hơi bão hoà (Magnus/WMO): `es(t) = 0,6112 · exp(17,62·t / (243,12 + t))` [kPa]
- Điểm sương: `td = 243,12·ln(e/0,6112) / (17,62 − ln(e/0,6112))`, với `e = RH·es(t)`
- Độ ẩm riêng: `w = 0,622·e/(p − e)` [kg/kg khô]
- Entanpi không khí ẩm: `h = 1,006·t + w·(2501 + 1,86·t)` [kJ/kg khô]

**Năng lượng:**

- Khí vào → bộ tiền làm lạnh (đối lưu ngược với khí thải) → dàn lạnh:
  - **Dàn lạnh thích nghi:** `t_coil = kẹp(điểm sương − 6 K, 5 °C, 9 °C)` - tự hạ nhiệt
    khi môi trường mát/khô, giữ 9 °C khi nóng ẩm.
  - Hiệu suất nhiệt độ bộ tiền làm lạnh: `t_pre = t_in − ε·(t_in − t_coil)`, ε = 0,50
  - **Giới hạn entanpi:** dòng khí thải lạnh chỉ hấp thụ được
    `Δh_max = h(t_in, w_ex) − h(t_coil, w_ex)` - đây là giới hạn vật lý, mô hình
    giải trạng thái sau tiền làm lạnh bằng cân bằng entanpi (không vượt Δh_max).
- Tải lạnh dàn: `Q = ṁ_khô · [h(pre) − h(coil, sat)]`
- Lượng nước: `ṁ_nước = ṁ_khô · (w_in − w_out)`, `w_out = 0,95·ws(t_coil)`
- **Công suất máy nén theo nhiệt độ:** `Q_max = 800 W` khi ≤ 35 °C, sau đó giảm
  ~1,2 %/K: `Q_max = 800·max(0,55; 1 − 0,012·(t − 35))` (tính chất máy nén kín).
- COP máy nén: `COP = η · T_evap/(T_cond − T_evap)`, η = 0,38 (η_Carnot thực tế),
  `T_evap = t_coil − 3`, `T_cond = t_amb + 12` [K]; thêm hệ số 0,85 khi t_amb > 50 °C.
- Điện: `P = Q/COP + P_phụ` (P_phụ = 10 W: 2 quạt + điều khiển)
- **Bảo vệ:** t_amb > 60 °C -> dừng máy nén, chỉ nuôi điều khiển.

**Tham số thiết kế:** lưu lượng 14 L/s (≈ 50 m³/h), dàn lạnh 5-9 °C thích nghi,
công suất lạnh danh định 800 W, khí rời dàn bão hoà 95 %.

## 2. Điểm thiết kế 30 °C / 85 % RH (đại diện mùa mưa)

### 2.1 Mô hình 0 chiều (sandbox cơ bản - `sim/energy_model.py`)

| Đại lượng | Giá trị |
|-----------|---------|
| Độ ẩm riêng vào w_in | 22,90 g/kg |
| Điểm sương | 27,2 °C |
| Khối lượng không khí khô | 16,24 g/s |
| Trạng thái sau tiền làm lạnh | 22,8 °C / 17,47 g/kg |
| Nước ngưng tại bộ tiền làm lạnh | **318 g/h** ("miễn phí" - nhờ khí thải, ~34 % tổng nước) |
| Nước ngưng tại dàn lạnh | 626 g/h |
| **Tổng nước** | **0,944 L/h ≈ 22,7 L/ngày** |
| Tải ẩn dàn lạnh | ~425 W |
| Tải hiện dàn lạnh | ~245 W |
| **Tổng tải lạnh** | **670 W** |
| COP máy nén | 2,95 |
| Điện máy nén + phụ trợ | 227 W + 10 W = **238 W** |
| **Điện năng riêng** | **0,252 kWh/L** |

### Kích dàn lạnh (sizing sơ bộ)

- Chênh nhiệt độ trung bình logarit (LMTD), môi chất bay hơi 6 °C:
  ΔT₁ = 22,8 − 6 = 16,8 K; ΔT₂ = 9 − 6 = 3 K → LMTD = 8,0 K.
- Hệ số truyền nhiệt ướt U ≈ 30 W/m²K (dàn cánh nhôm, khống chế phía không khí).
- `A = Q/(U·LMTD) = 670/(30·8,0) = 2,8 m²` → **chọn ≥ 3,0 m²** tổng diện tích bề mặt
  (ống + cánh), dàn 6-8 hàng, cánh nhôm mạ hydrophilic.
- Mặt cắt dàn 200 × 150 mm → tốc độ mặt 0,47 m/s (thấp = ít trở lực, quạt nhỏ).

### Kích bộ tiền làm lạnh

- Q_pre = ṁ·[h_in − h_pre] = 347 W; U ≈ 40 W/m²K (tấm nhôm, có ngưng ẩm phía nóng)
  → A ≈ 2,0 m² (khoảng 40 tấm 200 × 150 mm, khe 2 mm).

## 3. Kết quả mô phỏng cả năm (ĐBSCL, 365 ngày × 24 giờ)

### 3.1 Sandbox nâng cao (ghép nối vật lý - `sim/system.py`)

Mô hình nâng cao thay thế các giả định cố định của mô hình 0 chiều bằng các mô-đun
ghép nối, mỗi mô-đun được test bằng `sim/test_sim.py` (24 test):

| Mô-đun | Nội dung |
|--------|----------|
| `coil1d.py` | dàn lạnh 1 chiều theo từng hàng ống: ε-NTU ướt (Lewis = 1), hiệu suất cánh Schmidt, trở lực lõi Kays & London |
| `fan.py` | đường cong quạt P-Q × trở lực hệ thống -> lưu lượng làm việc (giải bằng chia đôi) |
| `compressor.py` | bản đồ máy nén: công suất/COP theo T bay hơi và T ngưng tụ |
| `system.py` | giải đồng thời quạt + dàn + máy nén + thermostat 5-9 °C |
| `controller.py` | cơ chế bồn 10 L, phao hai mức 3-10 L, chạy/nghỉ tối thiểu, nhu cầu 15 L/ngày theo giờ |
| `test_sim.py` | bất biến vật lý: bảo toàn khối lượng/năng lượng, đơn điệu, giá trị bảng hơi nước chuẩn |

Kết quả sandbox nâng cao:

| Chỉ tiêu | Giá trị |
|----------|---------|
| Điểm thiết kế 30 °C / 85 % | **1,27 L/h, 270 W, 0,212 kWh/L**, gió 20 L/s, T bay hơi 9,6 °C |
| Dải môi trường 20-60 °C | 0,26 - 1,26 L/h, 0,19 - 0,37 kWh/L, vận hành liên tục |
| Mô phỏng năm + điều khiển bồn | **14,9 L/ngày cấp cho hộ 3 người** (nhu cầu 15 L), thiếu hụt 0,06 L/ngày |
| Điện năng năm | **3,17 kWh/ngày ≈ 0,212 kWh/L** |
| Giờ máy nén chạy | 16,5 h/ngày |

So với mô hình 0 chiều (0,238 kWh/L), mô hình nâng cao cho thấy hiệu suất tốt hơn nhờ
lưu lượng gió thực tế từ cân bằng quạt-hệ thống lớn hơn giả định 14 L/s; đồng thời nó
tính đúng chu kỳ bật/tắt của máy nén và mức bồn nước.

### 3.2 Mô hình 0 chiều (tham chiếu ban đầu)


| Chỉ tiêu | Giá trị |
|----------|---------|
| Năng suất trung bình năm | **16,2 L/ngày** |
| Năng suất thấp nhất (tháng 1) | **12,9 L/ngày** |
| Năng suất cao nhất (tháng 5) | **18,2 L/ngày** |
| Điện năng riêng (cả năm) | **0,238 kWh/L** |
| Điện năng/ngày (chạy tối đa) | **3,85 kWh** |
| Chế độ phục vụ 15 L/ngày (chu kỳ máy nén) | **3,47 kWh/ngày ≈ 0,231 kWh/L** |

Chi tiết theo tháng: `sim/results/monthly.csv`; tổng hợp: `sim/results/year_summary.json`.

**Nhận xét:**

- Tháng 1-2 (mùa khô) đạt ~13 L/ngày, vẫn đủ cho 3 người nếu có bồn 10 L đệm.
- Từ tháng 4-11 vượt nhu cầu 15 L/ngày -> máy chạy chu kỳ, tiết kiệm điện.
- Điều kiện càng ẩm, điện năng riêng càng thấp (0,23 - 0,25 kWh/L) - đặc trưng tốt
  của thiết kế dành cho ĐBSCL.

## 4. Dải môi trường 20 - 60 °C (RH trung bình 60 %)

Kết quả đầy đủ: `sim/results/envelope.csv`; bảng tóm tắt ở tài liệu 02, mục 5.

| Chỉ tiêu | Giá trị |
|----------|---------|
| Vận hành liên tục | **20 - 60 °C** (dừng bảo vệ khi > 60 °C) |
| Năng suất trong dải | **0,04 - 1,05 L/h** tùy T/RH |
| Vùng hiệu quả nhất | **28 - 38 °C** (0,29 - 0,35 kWh/L) |
| Điện tiêu thụ trong dải | 56 - 422 W |
| 60 °C | 0,77 L/h, 420 W, 0,54 kWh/L - giới hạn bởi công suất máy nén |

- Trên ~38 °C, công suất máy nén bắt đầu giới hạn năng suất (đạt đỉnh 1,05 L/h).
- Trên 45 °C, COP giảm do nhiệt độ ngưng tụ tăng (~72 °C tại 60 °C môi trường).
- Ở 20 °C năng suất thấp (0,04 - 0,30 L/h) do độ ẩm tuyệt đối thấp - giới hạn vật lý
  của AWG; thiết kế tự hạ dàn lạnh xuống 5-6 °C để tối ưu phần nào.
- Mô phỏng năm ĐBSCL không đổi so với trước (dàn lạnh vẫn 9 °C trong toàn bộ điều kiện
  ĐBSCL; kết quả 16,2 L/ngày, 0,238 kWh/L).

## 5. Phạm vi và độ tin cậy của mô hình

- Hiệu lực: mô hình **0 chiều** (cân bằng khối lượng/entanpi), chưa gồm trở lực dòng,
  quá nhiệt, tổn thất chu kỳ đóng-ngắt, nước bám cánh (tách sương không hoàn hảo),
  thời gian chờ làm lạnh.
- Sai số ước tính: ± 20 - 25 % so với thực nghiệm. Khi chế tạo mẫu cần đo lại:
  năng suất (L/h), công suất điện, nhiệt độ dàn.
- Đối chứng công nghiệp: AWG thương mại cùng điều kiện đạt 0,4 - 0,8 kWh/L; thiết kế
  này có bộ tiền làm lạnh nên kỳ vọng thực tế 0,30 - 0,40 kWh/L.
- So sánh chi phí vận hành: 3,5 - 3,9 kWh/ngày ≈ 105 - 117 kWh/tháng (≈ 220.000 -
  350.000 đ/tháng theo giá điện bậc thang) - hoặc gần như 0 nếu dùng điện mặt trời.
