# AWG Mekong Condenser

**Máy tạo nước từ không khí (AWG) cho hộ gia đình 3 người - tối ưu cho khí hậu
Đồng bằng sông Cửu Long, Việt Nam.**

Thiết kế, mô phỏng và CAD cho **bộ phận hút khí + ngưng tụ nước** của máy tạo nước
từ không khí: hút khí ẩm bằng quạt, ngưng tụ dưới điểm sương trên dàn ống-cánh,
hứng nước vào khay và dẫn sang bộ lọc nước.

## Mục đích

| Yêu cầu | Chỉ tiêu |
|---|---|
| Nước uống + nấu ăn cho hộ 3 người | ≥ 15 L/ngày |
| Dải môi trường | 20 - 60 °C, RH trung bình 60 % |
| Điện năng thấp | ≤ 0,30 kWh/L |
| Điện năng mỗi ngày | ≤ 4,0 kWh |
| Chạy được bằng điện lưới / điện mặt trời | 24 V DC tùy chọn |

AWG là thiết bị tiêu thụ điện đáng kể, nên thiết kế tập trung vào hiệu suất:
**bộ tiền làm lạnh đối lưu ngược** thu hồi nhiệt từ khí thải, dàn lạnh thích nghi
5-9 °C (không đóng băng trong toàn dải 20-60 °C), điều khiển bồn nước thông minh.

## Mô tả thiết kế

```
khí trời -> ống hút + quạt + lọc G4/carbon -> bộ tiền làm lạnh đối lưu ngược
        -> dàn lạnh 5-9 °C (ngưng tụ dưới điểm sương) -> tách sương
        -> khí thải qua bộ tiền làm lạnh -> ra ngoài
nước ngưng -> khay dốc -> phễu Ø13 -> (ngoài phạm vi: lọc 5 µm, carbon, UV-C, khoáng, bồn 10 L)
vòng môi chất: máy nén -> dàn nóng -> mao dẫn -> dàn lạnh
```

| Hạng mục | Thông số |
|---|---|
| Cụm ngưng tụ (kín, 3 cửa: khí vào/khí ra/nước ra) | 260 × 395 × 246 mm |
| Ống hút khí | 220 × 170 × 140 mm, mặt bích quạt 120 mm |
| Dàn lạnh ống-cánh | 200 × 150 × 110 mm, 8 hàng × 6 cột ống đồng Ø9,52, 100 lá cánh nhôm 0,12 mm bước 2 mm, 6 circuit serpentine, ≥ 3 m² |
| Bộ tiền làm lạnh | tấm nhôm ~2 m², hiệu suất ε ≈ 0,5 |
| Lưu lượng khí | ~20 L/s (điểm làm việc quạt-hệ thống) |
| Máy nén | R134a high-temp, 800 W lạnh tại 6/42 °C |
| Điện danh định | ~270 W (điểm thiết kế), tối đa ~420 W tại 60 °C |
| Chi phí vật tư | ~5,24 triệu VND (chưa gồm điện mặt trời) |

### Hình mô hình 3D

![Bản lắp ráp cụm ngưng tụ](cad/out/assembly_final.png)

![Dàn ngưng tụ - nhìn phối cảnh](cad/out/core_final.png)

![Dàn ngưng tụ - nhìn chính diện](cad/out/core_front.png)

### GIF xoay - từ ngoài vào trong

![Xoay mô hình và tắt từng lớp](cad/out/assembly_turntable.gif)

*Mô hình xoay 360° trong khi các lớp được gỡ dần: vỏ kín → ống hút khí → khay
nước + tách sương → bộ tiền làm lạnh → dàn ngưng tụ bên trong.* GIF được render
bằng renderer phần mềm riêng từ STL từng cụm (`tools/make_gif.py`).

### Bản vẽ kỹ thuật

- [Bản vẽ A3 2 tờ (PDF)](cad/PDF/condenser_module_drawing.pdf) - tờ 1: cụm kín nhìn
  ngoài; tờ 2: dàn ngưng chi tiết với kích thước và callout lỗ ống.
- [Mô hình STEP bản lắp ráp](cad/out/condenser_assembly.step),
  [STEP dàn ngưng](cad/out/condenser_core.step), [GLB](cad/out/condenser_assembly.glb).

## Thử nghiệm bằng mô phỏng trên máy tính

### Sandbox mô phỏng

Toàn bộ bằng Python thuần (không cần thư viện ngoài), ghép nối các mô-đun vật lý:

| Mô-đun | Nội dung |
|---|---|
| `sim/psychro.py` | tâm lý học khí ẩm, thành phần không khí |
| `sim/coil1d.py` | dàn lạnh 1-D từng hàng ống: ε-NTU ướt (Lewis = 1), hiệu suất cánh Schmidt, trở lực lõi Kays & London |
| `sim/fan.py` | đường cong quạt P-Q × trở lực hệ thống (có trở lực lọc bẩn) |
| `sim/compressor.py` | bản đồ máy nén (công suất, COP theo T bay hơi/ngưng tụ) |
| `sim/system.py` | giải đồng thời quạt + dàn + máy nén + thermostat |
| `sim/controller.py` | cơ chế bồn 10 L, phao 3-10 L, bảo vệ chạy/nghỉ, nhu cầu 15 L/ngày |
| `sim/climate_year.py` | khí hậu 8760 giờ ĐBSCL |
| `sim/test_sim.py` | **24 test bất biến vật lý** (bảo toàn khối lượng/năng lượng, đơn điệu, giá trị bảng hơi nước chuẩn) |
| `sim/field_test.py` | kiểm thử thực địa theo kịch bản |

### Kết quả kiểm thử

**1. Test đơn vị: 24/24 đạt** (`python -m unittest test_sim`).

**2. Điểm thiết kế 30 °C / 85 % RH:**

| Chỉ tiêu | Giá trị |
|---|---|
| Năng suất | **1,27 L/h** (30,5 L/ngày nếu chạy 24 h) |
| Lưu lượng gió (điểm làm việc) | 20,4 L/s |
| Nhiệt độ bay hơi | 9,6 °C |
| Tải lạnh | 901 W |
| COP máy nén | 3,49 |
| Điện tiêu thụ | 270 W |
| **Hiệu suất** | **0,212 kWh/L** |

**3. Kiểm thử thực địa (`field_test.py`) - chỉ tiêu 15 L/ngày:**

| Kịch bản | L/ngày | kWh/L | Đánh giá |
|---|---|---|---|
| Điểm thiết kế 30 °C / 85 % | 30,5 | 0,212 | ĐẠT |
| Mùa khô (T1) 25 °C / 79 % | 17,5 | 0,191 | ĐẠT |
| Mùa mưa (T9) 27 °C / 87 % | 24,8 | 0,199 | ĐẠT |
| Đêm mát 22 °C / 90 % | 16,1 | 0,174 | ĐẠT |
| Trưa nắng gắt 36 °C / 60 % | 27,9 | 0,250 | ĐẠT |
| Lọc bẩn +25 Pa | 30,3 | 0,214 | ĐẠT |
| Xấu nhất: 34 °C / 50 % + lọc bẩn | 18,5 | 0,352 | ĐẠT |
| Cực đoan 60 °C / 60 % | 29,5 | 0,190 | ĐẠT |

**4. Mô phỏng năm ĐBSCL + cơ chế điều khiển bồn** (`run_system.py`):

| Chỉ tiêu | Giá trị |
|---|---|
| Cấp nước trung bình | **14,9 L/ngày** (nhu cầu 15) |
| Thiếu hụt | 0,06 L/ngày (tháng 2-3 thiếu nhẹ 0,2-0,4 L/ngày) |
| Điện năng | **3,17 kWh/ngày** |
| Hiệu suất | **0,212 kWh/L** |
| Giờ máy nén chạy | 16,5 h/ngày |

**5. Kiểm tra CAD bằng máy:**

- `cad model interference`: **0 cặp chi tiết chồng khối** (211 chi tiết).
- Kích thước bao đúng thiết kế; mô hình xuất STEP/STL/GLB thành công.

> **Giới hạn:** mô hình là 0/1 chiều với các tương quan kỹ thuật ước lượng
> (±20-25 % so với thực nghiệm), chưa phải CFD. Cần chế tạo mẫu và đo lại
> năng suất/điện năng trước khi sản xuất. Nước ngưng cần hậu xử lý
> (UV-C + carbon + khoáng) và kiểm nghiệm theo QCVN 01:2009/BYT.

## Triển khai thực tế

Mô hình triển khai phân tán nhỏ cho trường học, bệnh viện, cơ quan văn phòng và
các điểm chợ ở ĐBSCL - với **điện mặt trời là nguồn ưu tiên** (pin chỉ dự phòng
ban đêm, bồn nước là bộ đệm năng lượng rẻ nhất): quy mô 300 L/ngày, chi phí năng
lượng, so sánh với RO/nước bình, bảo trì và khuyến nghị - xem
[Triển khai thực tế](docs/05_trien_khai_thuc_te.md).

## Cấu trúc dự án

```
awg-mekong-condenser/
├─ docs/                  tài liệu thiết kế (tiếng Việt)
│  ├─ 01_muc_tieu_va_yeu_cau.md
│  ├─ 02_moi_truong_khi_hau.md      khí hậu + thành phần không khí ĐBSCL
│  ├─ 03_tinh_toan_nhiet_dong.md    công thức + kết quả mô phỏng
│  ├─ 04_thiet_ke_bo_ngung_tu.md    thiết kế chi tiết + an toàn
│  └─ 05_trien_khai_thuc_te.md      triển khai thực tế, ưu tiên điện mặt trời
├─ sim/                   mô phỏng + test (Python chuẩn)
│  ├─ psychro.py, coil1d.py, fan.py, compressor.py, system.py
│  ├─ controller.py, climate_year.py, run_system.py, run_all.py
│  ├─ field_test.py, test_sim.py, psychro_table.py, envelope_test.py
│  └─ results/            JSON + CSV kết quả
├─ cad/
│  ├─ build123d/          mô hình CAD chuẩn ngành + bản vẽ
│  │  ├─ condenser_awg.py
│  │  └─ condenser_module_drawing.py
│  ├─ openscad/           bản phác thảo tham số đầu
│  ├─ python/             text-to-CAD Python đầu tiên (STL)
│  ├─ PDF/                bản vẽ kỹ thuật xuất ra
│  └─ out/                STEP/GLB/PNG/GIF + STL
├─ tools/
│  └─ make_gif.py         renderer phần mềm: GIF xoay + tắt lớp từ STL
└─ bom/bom.csv            danh mục vật tư + giá
```

## Chạy mô phỏng

```powershell
cd sim
python -m unittest test_sim -v   # 24 test vật lý
python field_test.py            # kịch bản thực địa
python run_system.py            # điểm thiết kế + dải môi trường + năm + điều khiển
python run_all.py               # mô hình 0 chiều (đối chứng)
```

## Chạy CAD

Cần công cụ [text-to-cad](https://www.texttocad.dev) (`cad`):

```powershell
cd cad\build123d
cad server start
cad run condenser_awg.py            # dựng mô hình, in link viewer
cad model interference <id>        # kiểm tra giao cắt
cad run condenser_module_drawing.py # bản vẽ A3 2 tờ -> ..\PDF\
```

## Vật tư chính (BOM)

Máy nén R134a high-temp, dàn lạnh ống-cánh, bộ tiền làm lạnh tấm nhôm, dàn nóng +
quạt, quạt hút 120 mm, phin sấy + mao dẫn, khay inox 304, bơm màng + lọc, UV-C 11 W,
lõi khoáng + bồn 10 L, ESP32 + cảm biến, vỏ máy, bộ bảo vệ nhiệt... Xem
[`bom/bom.csv`](bom/bom.csv) - tổng ~5,24 triệu VND (tùy chọn điện mặt trời 800 Wp
+ pin LiFePO4: +11,5 triệu VND).

## Giấy phép

Phát hành theo **GNU General Public License v3.0** (GPL-3.0-or-later) - xem
[LICENSE](LICENSE). Copyright (C) 2026 Namtran592005.

GPL là giấy phép copyleft: ai sửa đổi và phân phối lại bản dựa trên dự án này cũng
phải mở mã nguồn. Nếu muốn thư viện được dùng chung với phần mềm độc quyền, có thể
đổi sang GNU LGPL-3.0; nếu triển khai qua mạng, GNU AGPL-3.0 phù hợp hơn - chỉ cần
thay tệp LICENSE và dòng này.
