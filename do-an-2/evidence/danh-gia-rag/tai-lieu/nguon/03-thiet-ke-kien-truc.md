# Thiết kế kiến trúc hệ thống Thư viện Sao Mai

Phiên bản 1.0, ngày 28/09/2026. Người soạn: Long, phụ trách backend.

## 1. Tổng quan

Hệ thống là một ứng dụng khối đơn chia mô-đun, gồm năm mô-đun: Danh mục, Mượn trả, Bạn đọc, Phí phạt và Thông báo. Mỗi mô-đun có bảng dữ liệu riêng và chỉ gọi mô-đun khác qua giao diện đã công bố. Nhóm chưa tách thành nhiều dịch vụ, vì năm người khó vận hành nhiều dịch vụ cùng lúc.

Backend viết bằng Go 1.23. Trang web dùng Vue 3. Ứng dụng điện thoại dùng Flutter để chung một bộ mã cho Android và iOS.

## 2. Lưu trữ dữ liệu

Dữ liệu chính nằm trong MariaDB 11.4. Chỉ có một cơ sở dữ liệu trung tâm cho cả ba cơ sở, nhờ vậy số lượng sách còn lại luôn thống nhất. Công cụ tìm kiếm là Meilisearch, được cập nhật từ cơ sở dữ liệu chính qua hàng đợi RabbitMQ. Nếu Meilisearch ngừng chạy, trang tìm kiếm tự chuyển sang truy vấn trực tiếp cơ sở dữ liệu với tốc độ chậm hơn.

Ảnh bìa nằm trong kho đối tượng. Mỗi ảnh tối đa 2 MB và được thu nhỏ về chiều ngang 600 điểm ảnh khi tải lên.

## 3. Bộ nhớ đệm

Redis giữ thông tin chi tiết của một đầu sách trong 10 phút và danh sách sách mới trong 1 giờ. Số lượng sách còn lại không được đưa vào bộ nhớ đệm, vì con số này phải đúng ngay tại quầy.

## 4. Đăng nhập và bảo mật

Sau khi đăng nhập, người dùng nhận access token có hạn 20 phút và refresh token có hạn 14 ngày. Tài khoản bị khóa tạm khi nhập sai mật khẩu 5 lần trong 15 phút, và tự mở lại sau 30 phút. Thủ thư và quản trị viên phải bật xác thực hai bước; bạn đọc thì không bắt buộc.

## 5. Chế độ ngoại tuyến tại quầy

Máy ở quầy vẫn lập phiếu mượn và nhận trả được khi mất mạng. Chế độ ngoại tuyến chạy tối đa 4 giờ và lưu tối đa 500 giao dịch trên máy. Khi có mạng trở lại, máy gửi các giao dịch lên theo thứ tự thời gian. Nếu hai cơ sở cùng cho mượn một cuốn, giao dịch đến máy chủ trước được giữ, giao dịch sau được đánh dấu để thủ thư xử lý tay.

## 6. Quy ước API

API dùng JSON và trả lỗi theo RFC 9457. Danh sách được phân trang, mặc định 20 dòng một trang và tối đa 100 dòng. Mỗi yêu cầu ghi dữ liệu mang một khóa chống gửi trùng, máy chủ nhớ khóa này trong 24 giờ.

## 7. Mã vạch và thẻ từ

Giai đoạn 1 dùng mã vạch Code 128 dán ở bìa sau. Thẻ từ RFID để tự mượn trả tại máy được để sang giai đoạn 2, vì cần thay toàn bộ tem của kho sách.
