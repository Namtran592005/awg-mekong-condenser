# 05 - Triển khai thực tế tại ĐBSCL

Đánh giá triển khai cho hộ gia đình, trường học, bệnh viện, cơ quan văn phòng và
các điểm nhỏ phân tán ở chợ - với **điện mặt trời là nguồn ưu tiên**.

## 1. Bối cảnh

ĐBSCL có độ ẩm rất thuận lợi cho AWG (w 15-20 g/kg quanh năm, xem tài liệu 02),
nhưng nguồn nước ngọt lại dồi dào. Vì vậy điểm nghẽn của AWG ở đây **không phải
độ ẩm hay nước - mà là chất lượng nguồn nước an toàn và chi phí điện**. AWG phát
huy giá trị khi: nguồn nước nhiễm phèn/mặn/asen, mất nước khi sự cố, hoặc cần độc
lập năng lượng (bệnh viện, điểm chợ xa).

## 2. Quy mô 300 L/ngày

300 L/ngày ≈ **10 mô-đun** của thiết kế này (mỗi mô-đun ~30 L/ngày tại điểm thiết kế,
17-25 L/ngày ở điều kiện ĐBSCL thực tế).

| Hạng mục | Giá trị (ước tính từ mô hình) |
|---|---|
| Công suất điện liên tục | ~2,6 - 2,8 kW |
| Điện năng/ngày | **~64 kWh** (≈ 1.900 kWh/tháng) |
| Diện tích dàn lạnh tổng | ~35 m² (10 × 3,5 m²) |
| Đầu tư linh kiện (10 mô-đun + bồn lớn + khung) | ~60 - 80 triệu đ |
| Mùa khô (tháng 2-3, RH ban ngày ~60 %) | cần 12-13 mô-đun hoặc thiếu 15-20 % vài tuần |

## 3. Ưu tiên điện mặt trời (solar-first)

Nguyên tắc vận hành: **AWG chạy từ PV khi có nắng; pin chỉ để chạy đêm/dự phòng;
điện lưới (nếu có) chỉ là dự phòng cuối**. Bồn nước là kho năng lượng rẻ nhất -
sản xuất ban ngày, dùng cả ngày.

```
PV -> inverter hybrid -> [AWG mô-đun + điều khiển ESP32]
                     -> [pin dự phòng đêm]        -> [bồn nước lớn: đệm ngày/đêm]
(điện lưới chỉ dự phòng khi mất pin + PV thấp)
```

Thông số ước tính (nắng ĐBSCL ~4,5 kWh/kWp/ngày, hiệu suất hệ thống 0,8):

| | Hộ 3 người (15 L/ngày) | Tổ chức (300 L/ngày) |
|---|---|---|
| Điện AWG mỗi ngày | 3,2 kWh | 64 kWh |
| PV cần | ~1 kWp | ~17-18 kWp |
| Pin dự phòng | 2,5 kWh | ~30 kWh (chạy đêm) |
| Bồn nước đệm | 10 L | 1.000 - 1.500 L |
| Chi phí năng lượng (ước tính) | ~17 triệu đ | ~420 - 490 triệu đ |
| Quy đổi nước (10 năm) | ~200 đ/L | ~450 - 525 đ/L |

Ghi chú: không có pin thì chỉ chạy được ban ngày - cần thêm 2-3 mô-đun bù (hoặc
chấp nhận ít nước hơn). Pin LiFePO4 đắt hơn bồn nước nhiều lần: với chợ/trường,
bồn lớn + chạy ngày là phương án kinh tế nhất; bệnh viện cần pin để duy trì đêm.

Ưu điểm solar-first: không hóa đơn điện hằng tháng, chạy được khi mất điện, giảm
tải lưới; nhược điểm: vốn đầu tư lớn gấp nhiều lần riêng cụm AWG.

## 4. So sánh chi phí nước uống

| Nguồn | Chi phí |
|---|---|
| RO từ nước máy | ~100 - 300 đ/L |
| Nước bình 20 L mua sẵn | ~2.500 - 3.000 đ/L |
| AWG - điện lưới (~2.500 đ/kWh) | ~530 đ/L tiền điện |
| **AWG - điện mặt trời** | **~450 - 525 đ/L (khấu hao 10 năm, không tiền điện)** |

## 5. Triển khai theo điểm

| Điểm đặt | Nhu cầu uống | Cấu hình đề xuất |
|---|---|---|
| Trường học 800 HS | 240 - 400 L/ngày | 1 khối 300 L hoặc 10 mô-đun |
| Bệnh viện 200 người | 200 - 400 L/ngày | như trên + pin dự phòng đêm |
| Văn phòng 100 người | ~50 L/ngày | 2 mô-đun |
| Chợ | 15 - 30 L/điểm | 1 mô-đun/điểm, nhiều điểm, giám sát WiFi tập trung |

Mô hình phân tán nhỏ phù hợp thiết kế mô-đun: mỗi điểm 1-3 máy, ESP32 báo mức
nước/chất lượng về trung tâm, một đội kỹ thuật đi bảo trì vòng.

## 6. Vận hành và bảo trì

| Việc | Chu kỳ |
|---|---|
| Vệ sinh tấm lọc G4 | 2 tuần |
| Thay carbon hoạt tính | 1 - 3 tháng |
| Vệ sinh dàn lạnh / cánh | 2 - 4 tuần (mùa khô bụi, gần biển nhiều hơn) |
| Xả rửa bồn nước | 3 ngày |
| Đèn UV-C | 1 năm |
| Kiểm nghiệm vi sinh (QCVN 01:2009/BYT) | định kỳ |

Lưu ý vận hành: đặt máy ở khu kỹ thuật/sân thượng (tiếng ồn, nhiệt thải);
mùa hạn mặn gần biển cần vệ sinh cánh thường xuyên; máy nén/rò môi chất cần thợ
lạnh - nên có hợp đồng bảo trì.

## 7. Khuyến nghị

1. Giai đoạn này giữ mô-đun 15-30 L/ngày (đã kiểm chứng sandbox), nhân bản theo
   nhu cầu thay vì một khối 300 L đơn nhất.
2. Mô hình lai là thực tế nhất ở ĐBSCL: nước mưa + RO nước máy + AWG dự phòng
   mùa khô/sự cố. AWG là giải pháp an ninh nước, không phải giải pháp tiết kiệm.
3. Ưu tiên điểm có nguồn nước rủi ro cao, có người trông coi, có khu kỹ thuật.
4. Solar-first nên bắt đầu từ hộ/nhỏ (đã có trong BOM 800 Wp), lên 300 L khi có
   yêu cầu cụ thể - vốn PV + pin là phần lớn chi phí.

## 8. Giới hạn

Các số trên là ước tính hệ thống từ mô hình sandbox (±20-25 %), giá tham khảo thị
trường Việt Nam 2026; chưa gồm đất đai, lắp đặt, xét nghiệm chất lượng nước và
nhân công bảo trì. Cần khảo sát hiện trường trước khi đầu tư.
