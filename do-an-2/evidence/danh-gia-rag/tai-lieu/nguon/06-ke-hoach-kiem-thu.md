# Kế hoạch kiểm thử hệ thống Thư viện Sao Mai

Phiên bản 1.1, ngày 09/11/2026. Người soạn: Bảo, phụ trách kiểm thử.

## 1. Các mức kiểm thử

Lập trình viên tự viết kiểm thử đơn vị. Người kiểm thử viết kiểm thử API và kiểm thử giao diện. Bộ kiểm thử hồi quy có 180 ca và được chạy đầy đủ trước mỗi lần phát hành. Hiện nay 65% số ca đã tự động hóa. Mục tiêu là đạt 80% khi kết thúc giai đoạn 1.

## 2. Dữ liệu kiểm thử

Dữ liệu kiểm thử gồm 20.000 đầu sách và 3.000 bạn đọc giả lập, được sinh bằng tập lệnh. Nhóm không dùng thông tin của bạn đọc thật. Trước mỗi lượt chạy, cơ sở dữ liệu kiểm thử được đưa về trạng thái ban đầu trong khoảng 4 phút.

## 3. Thiết bị và trình duyệt

Trang web được kiểm thử trên hai phiên bản mới nhất của Chrome, Edge và Safari. Ứng dụng được kiểm thử trên Android 10 trở lên, với ít nhất một máy màn hình nhỏ 5 inch. Màn hình quầy được kiểm thử kèm máy quét mã vạch cắm cổng USB.

## 4. Kiểm thử tải

Kịch bản tải mô phỏng 300 người dùng cùng lúc trong 30 phút, gồm 70% tìm kiếm, 20% xem chi tiết và 10% đặt trước. Kết quả đạt khi 95% yêu cầu trả lời trong 2 giây và tỷ lệ lỗi dưới 1%.

## 5. Kiểm thử bảo mật

Công cụ quét lỗ hổng chạy tự động vào tối thứ Bảy hằng tuần. Trước ngày phát hành, một đơn vị bên ngoài kiểm thử xâm nhập trong 5 ngày. Lỗ hổng mức cao phải được sửa xong trước khi phát hành.

## 6. Khả năng tiếp cận

Trang tìm kiếm và trang đăng ký thẻ phải đạt WCAG 2.1 mức AA. Người kiểm thử thử dùng hai trang này chỉ bằng bàn phím và bằng phần mềm đọc màn hình.

## 7. Nghiệm thu

Thư viện nghiệm thu theo 12 kịch bản nghiệp vụ do thủ thư tự thực hiện. Hệ thống đạt nghiệm thu khi không còn lỗi mức S1 và S2, đồng thời còn không quá 5 lỗi mức S3. Biên bản nghiệm thu do thủ thư trưởng ký.
