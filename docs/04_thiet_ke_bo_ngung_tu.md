# 04 - Thiết kế bộ hút khí và ngưng tụ

## 1. Sơ đồ nguyên lý

```
      khí trời (20-60 °C)
            │
   ┌────────▼─────────┐
   │ Miệng hút + lọc  │  lưới muỗi → lọc G4 rửa được → carbon hoạt tính
   └────────┬─────────┘
   ┌────────▼─────────┐
   │ Quạt hút 120 mm  │  14 L/s (~50 m³/h)
   └────────┬─────────┘
   ┌────────▼─────────┐      khí thải ấm ra ngoài
   │ Bộ tiền làm lạnh │ ◄──────────────────┐
   │ đối lưu ngược ε≈0,5│                    │
   └────────┬─────────┘                      │
   ┌────────▼─────────┐                      │
   │ Dàn lạnh 5-9 °C  │  ngưng nước          │
   │ (thích nghi)     │──────┐               │
   └────────┬─────────┘      │               │
   ┌────────▼─────────┐      │               │
   │ Bộ tách sương    │──────┼───────────────┘
   └────────┬─────────┘      │
            │ khí khô hơn    ▼
            │        ┌──────────────┐
            │        │ Khay + lọc   │──► hậu xử lý nước (UV-C, carbon, khoáng)
            │        └──────────────┘
   vòng môi chất: máy nén → dàn nóng (khí thải riêng) → mao dẫn → dàn lạnh
   bảo vệ: thermostat dàn nóng, cầu chì nhiệt, áp cao, giám sát nhiệt độ xả
```

## 2. Thông số chính

| Hạng mục | Thông số |
|----------|----------|
| Kích thước tổng (D×R×C) | 450 × 320 × 300 mm |
| Khối lượng | ~9 kg |
| **Dải môi trường** | **20 - 60 °C, RH trung bình 60 %** (dừng bảo vệ > 60 °C) |
| Lưu lượng khí xử lý | 14 L/s (50 m³/h) |
| Dàn lạnh | 200 × 150 mm, 6-8 hàng, bề mặt ≥ 3,0 m², **5-9 °C thích nghi** |
| Bộ tiền làm lạnh | tấm nhôm, ~2,0 m², ε ≈ 0,5 |
| Máy nén | kín **R134a cấp high-temp** (hoặc R600a/R290 loại chịu nhiệt), ~6-8 cm³, 800 W tại 6/42 °C, ngưng tụ tối đa 75 °C |
| Điện danh định | **238 W** tại 30 °C/85 %; tối đa **~420 W** tại 60 °C |
| Điện năng | ~0,24 kWh/L (mô hình), 3,5 - 3,9 kWh/ngày ở ĐBSCL |
| Năng suất | 12,9 - 18,2 L/ngày (ĐBSCL); 0,2 - 1,05 L/h trong dải 20-60 °C |
| Bồn nước | 10 L, inox 304 |
| Nguồn | 220 V AC hoặc 24 V DC (inverter), tùy chọn pin mặt trời 800 Wp |

## 3. Các bộ phận

### 3.1 Miệng hút và lọc (`cad/openscad/intake_duct.scad`)

- Cửa hút 120 mm có lưới chống côn trùng, nghiêng che mưa.
- Khe lọc 8 mm: tấm lọc G4 (rửa bằng nước), phía sau lớp carbon hoạt tính 5 mm.
- Chuyển tiếp ống 220 × 170 mm về mặt cắt dàn lạnh 200 × 150.

### 3.2 Quạt hút

- Quạt axial 120 mm, 12 V DC, lưu lượng 50 m³/h tại ~60 Pa, công suất ~3 W.
- Gắn qua đệm chống rung vào thành duct.

### 3.3 Bộ tiền làm lạnh (`cad/openscad/assembly.scad`)

- Bộ trao đổi nhiệt tấm nhôm 200 × 150 × 60 mm, khe khí 2 mm xen kẽ hai đường khí
  chéo (khí vào đi xuống, khí thải đi lên).
- Khí thải rời dàn lạnh 9 °C được hâm nóng lại tới ≤ 30 °C, thu hồi ~347 W "miễn phí"
  và ngưng thêm ~318 g/h ở điểm thiết kế (~34 % tổng nước).
- Bẫy nước ngưng ở đáy, dẫn về khay chung.

### 3.4 Dàn lạnh ngưng tụ (`cad/openscad/condenser_core.scad`)

- Ống đồng Ø9,52 mm, bước 25 mm, 6-8 hàng so le; cánh nhôm 0,12 mm, bước 2 mm,
  phủ hydrophilic để nước chảy thành màng thay vì bám giọt (giảm trở lực, tăng U).
- **Nhiệt độ bề mặt thích nghi 5-9 °C** (luôn > 0 °C nên không đóng băng trong toàn
  dải 20-60 °C): giữ thấp hơn điểm sương 6 K; môi trường mát/khô tự hạ xuống 5-6 °C
  để vẫn ngưng được nước; môi trường nóng ẩm giữ 9 °C để tối ưu COP.
- Bộ tách sương: tấm inox gấp khúc lưới 2 mm phía sau dàn, thu nước cuốn theo.

### 3.5 Khay nước và xử lý nước (`cad/openscad/drip_tray.scad`)

- Khay inox 304 230 × 180 mm, dốc 12 mm về lỗ thoát Ø13 → lọc thô 100 µm.
- Chuỗi hậu xử lý (ngoài phạm vi CAD): bơm màng 12 V → lọc 5 µm → carbon block →
  **UV-C 11 W** (nguồn riêng, khi xả nước) → lõi khoáng (calcite + Mg) → bồn 10 L.
- Nước ngưng là nước cất: cần khoáng hóa nhẹ cho vị và canxi/magiê.
- Mục tiêu chất lượng: QCVN 01:2009/BYT; kiểm nghiệm định kỳ vi sinh.

### 3.6 Vòng môi chất (hệ thống)

- Máy nén kín R134a high-temp (hoặc R600a/R290 chịu nhiệt) → dàn nóng ống-cánh
  **quá cỡ ~40 %** phía sau (quạt 92-120 mm chịu nhiệt, ~4-6 W) → phin sấy →
  mao dẫn Ø0,8 × 1,5 m → dàn lạnh.
- Điều khiển: ESP32 + cảm biến SHT31 (T/RH), cảm biến nhiệt độ xả máy nén, cảm biến
  mức bồn, relay máy nén. Logic: chạy khi bồn < 80 %, dừng khi đầy; ưu tiên khung giờ
  mát (đêm/sáng) để COP cao nhất; **dàn lạnh thích nghi 5-9 °C**; đếm giờ bảo trì lọc.
- **Bảo vệ quá nhiệt** (bắt buộc cho dải đến 60 °C): thermostat dàn nóng 78 °C,
  cầu chì nhiệt 90 °C, công tắc áp cao, PTC khởi động; quạt chạy trễ 2 phút sau khi
  tắt máy nén; dừng máy nén khi môi trường > 60 °C.

## 4. An toàn

| Rủi ro | Biện pháp |
|--------|-----------|
| Môi chất lạnh dễ cháy | khoang máy nén kín, chỉ hàn kín bằng thợ chuyên; không đặt gần bếp |
| Điện + nước | đầu nối IP54 trở lên, dây nối đất, UV-C khóa liên động khi mở nắp |
| Vi sinh trong nước | UV-C khi xả nước + xả bồn 3 ngày/lần, vệ sinh dàn 2 tuần/lần |
| Ẩm mốc | lọc và khay tháo rửa; chu kỳ sấy khô dàn khi tắt máy (quạt chạy 2 phút) |
| **Quá nhiệt (môi trường đến 60 °C)** | thermostat + cầu chì nhiệt + áp cao, dừng > 60 °C; linh kiện cấp 105 °C |

## 5. Vận hành ở nhiệt độ cao (45 - 60 °C)

Tại 60 °C môi trường, nhiệt độ ngưng tụ ~72 °C (sát giới hạn 75 °C của máy nén) và
công suất lạnh giảm ~30 %. Các biện pháp để máy vẫn "hoạt động tốt":

| Hạng mục | Biện pháp |
|----------|-----------|
| Máy nén | cấp high-temp, ngưng tụ ≤ 75 °C; PTC + bảo vệ nhiệt nội |
| Dàn nóng | diện tích +40 %, quạt 120 mm lưu lượng cao; vệ sinh định kỳ |
| Quạt | loại chịu nhiệt 70 °C, vòng bi bạc/ống trượt cấp cao |
| Điện tử | khoang riêng cách nhiệt, PCB phủ conformal + hộp IP65, linh kiện 105 °C, tụ 105 °C |
| Vật liệu | PA66-GF/kim loại quanh khoang nóng (ABS chỉ ≤ 80 °C), gioăng silicone |
| Điều khiển | giảm tải (duty) khi 50-55 °C, dừng > 60 °C; ưu tiên chạy đêm |
| Nước uống | bồn cách nhiệt, đặt xa khoang nóng tránh nước ấm |

Kết quả mô hình: vẫn tạo 0,77 L/h tại 60 °C (0,54 kWh/L) - chậm hơn nhưng ổn định;
hiệu quả tốt nhất ở 28-38 °C.

## 6. Bộ hồ sơ CAD (text-to-CAD)

| Tệp | Nội dung |
|-----|----------|
| `cad/build123d/condenser_awg.py` | **mô hình chính (build123d)**: dàn ống-cánh với cánh có lỗ xỏ ống, 6 circuit serpentine + cút U, ống góp + nhánh phân phối, tấm kẹp, ống hút khí, **vỏ kín 3 cửa (khí vào/khí ra/nước ra)**, tiền làm lạnh, tách sương, khay nước + phễu xả |
| `cad/build123d/condenser_module_drawing.py` | **bản vẽ kỹ thuật A3, 2 tờ (PDF)**: tờ 1 cụm kín nhìn ngoài, tờ 2 dàn ngưng bên trong - khung ISO, title block, dung sai chung ISO 2768-m, hole callout, ghi chú chế tạo |
| `cad/openscad/common.scad` | tham số chung (bản phác thảo đầu) |
| `cad/openscad/intake_duct.scad` | ống hút, khe lọc, chuyển tiếp |
| `cad/openscad/condenser_core.scad` | khối dàn lạnh rút gọn |
| `cad/openscad/drip_tray.scad` | khay nước dốc + lỗ thoát |
| `cad/openscad/assembly.scad` | lắp ráp tổng thể |
| `cad/python/cadlib.py` | thư viện hình học + xuất STL (bản đầu) |
| `cad/python/awg_condenser.py` | mô hình tham số xuất `cad/out/*.stl` (bản đầu) |

Kiểm tra chất lượng mô hình (đã chạy):
- `cad model interference` trên bản lắp ráp: **0 cặp chồng khối** (211 chi tiết).
- Bản vẽ PDF: `cad/PDF/condenser_module_drawing.pdf` (2 tờ A3 - 1:5 và 1:2,5).

Cách xem: mở STL bằng ứng dụng 3D Viewer của Windows (hoặc Inkscape không hỗ trợ STL -
dùng trình xem 3D). Nếu cài OpenSCAD (miễn phí, openscad.org) có thể mở các tệp
`.scad` để chỉnh tham số và xuất STL/STEP trực tiếp.

## 7. Hướng phát triển tiếp

1. Chạy CFD (hoặc thử nghiệm mẫu) kiểm tra phân bố khí trên mặt dàn.
2. Đo thực nghiệm năng suất/điện năng trên mẫu để hiệu chỉnh mô hình ±25 %.
3. **Thử nghiệm sốc nhiệt 20-60 °C**: chu kỳ bật/tắt ở 60 °C, đo nhiệt độ xả máy nén,
   nhiệt độ khoang điện tử; kiểm tra bảo vệ quá nhiệt.
4. Bổ sung bản vẽ 2D gia công (khay, duct) với dung sai, vật liệu, hàn.
5. Thiết kế đầy đủ vòng môi chất (chọn máy nén, mao dẫn, lượng nạp môi chất ~ 60-80 g).
