# 01 - Mục tiêu và yêu cầu thiết kế

## Mục tiêu

Thiết kế **bộ phận hút khí - ngưng tụ** cho máy tạo nước từ không khí (AWG - Atmospheric
Water Generator) cỡ gia đình, phù hợp với khí hậu **Đồng bằng sông Cửu Long (ĐBSCL)**.
Phạm vi chỉ gồm: quạt hút, lọc khí, bộ tiền làm lạnh đối lưu ngược, dàn lạnh ngưng tụ
dưới điểm sương, tách sương, khay hứng nước. Vòng tuần hoàn môi chất lạnh được mô tả ở
mức hệ thống (máy nén - mao dẫn - dàn nóng), không đi sâu thiết kế máy nén.

## Yêu cầu chức năng

| Mã | Yêu cầu | Mục tiêu |
|----|---------|----------|
| F1 | Nước uống + nấu ăn cho hộ 3 người | ≥ 15 L/ngày (trung bình năm) |
| F2 | Hoạt động quanh năm tại ĐBSCL | 12 - 19 L/ngày theo mùa |
| F3 | Điện năng thấp | ≤ 0,30 kWh/L (lý thuyết mô hình: 0,24) |
| F4 | Điện năng mỗi ngày | ≤ 4,0 kWh |
| F5 | Chạy được bằng điện lưới và năng lượng mặt trời (24 V DC - inverter) | tùy chọn |
| F6 | Làm việc trong dải môi trường **20 - 60 °C**, độ ẩm trung bình 60 % (theo dự báo thời tiết) | vận hành liên tục, không dừng ngoài ý muốn đến 60 °C |

## Yêu cầu phi chức năng

- **An toàn**: môi chất lạnh R600a (dễ cháy) - khoang máy nén kín, thông gió; nước qua
  UV-C trước khi dùng; cách điện chống ẩm theo TCVN 5699 (IEC 60335).
- **Bảo trì**: lọc khí tháo rửa được; dàn lạnh tiếp cận từ mặt trước; khay nước tháo nhanh.
- **Chất lượng nước**: nước ngưng là nước cất tự nhiên nhưng có thể bám bụi/vi sinh trên
  dàn -> cần chuỗi lọc hậu xử lý (xem tài liệu 04).
- **Tiêu chuẩn tham chiếu**: QCVN 01:2009/BYT (nước ăn uống), QCVN 6-1:2010/BYT (nước
  uống đóng chai) cho mục tiêu chất lượng nước đầu ra.

## Môi trường đặt máy

- Ngoài trời có mái che / sân sau nhà, nơi thoáng khí; hoặc phòng kỹ thuật nóng.
- Nhiệt độ môi trường **20 - 60 °C**, độ ẩm theo thời tiết, trung bình 60 %
  (điều kiện thiết kế; vùng ĐBSCL thực tế 24-36 °C là dải làm việc thuận lợi nhất).
- Bụi, muối biển mùa khô (gần biển), PM2.5 - cần lọc thô G4 + carbon hoạt tính.

## Ngoài phạm vi

- Xử lý nước sau ngưng (chỉ nêu chuỗi đề xuất, không thiết kế chi tiết).
- Vỏ máy, kết cấu thẩm mỹ, ứng dụng điện thoại.
- Thiết kế máy nén/môi chất lạnh chi tiết (chỉ chọn thông số vận hành).
