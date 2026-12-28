# Sổ tay giao diện Thư viện Sao Mai

Phiên bản 0.9, ngày 12/10/2026. Người soạn: Thảo, phụ trách frontend.

## Màu sắc và chữ

Màu chính là xanh lá đậm, màu nhấn là vàng nhạt. Màu đỏ chỉ dùng cho nợ phạt và lỗi, màu cam chỉ dùng cho trạng thái ngoại tuyến. Chữ nội dung cỡ 16 điểm ảnh trên web và không nhỏ hơn 14 điểm ảnh ở bất kỳ màn hình nào. Độ tương phản giữa chữ và nền tối thiểu là 4,5:1.

## Nút bấm và biểu mẫu

Mỗi màn hình chỉ có một nút chính. Nút chính luôn ghi rõ hành động, ví dụ "Gia hạn 7 ngày" thay vì "Đồng ý". Vùng bấm trên điện thoại cao tối thiểu 44 điểm ảnh. Lỗi của biểu mẫu hiện ngay dưới ô nhập, không gom vào một hộp thoại.

## Trang chi tiết sách

Trang chi tiết gồm ảnh bìa, tên sách, tác giả, số cuốn còn lại ở từng cơ sở và nút Đặt trước. Khi hết sách ở mọi cơ sở, nút Đặt trước vẫn bấm được và hiện số người đang chờ. Phần nhận xét của bạn đọc chưa làm trong giai đoạn 1.

## Trạng thái chờ và lỗi

Khi dữ liệu tải lâu hơn nửa giây, trang hiện khung xám thay cho nội dung. Sau 10 giây mà chưa có dữ liệu, trang hiện câu "Mạng đang chậm" kèm nút Thử lại. Không dùng vòng xoay che toàn bộ màn hình.

## Màn hình quầy

Màn hình quầy dùng chữ cỡ 18 điểm ảnh và thao tác được hoàn toàn bằng bàn phím. Các phím tắt gồm F2 để lập phiếu mượn, F4 để nhận trả, F9 để in phiếu và Esc để quay lại. Âm báo khi quét thành công và khi quét lỗi phải khác nhau rõ ràng.

## Thử nghiệm với người dùng

Thảo thử bản mẫu với 6 bạn đọc và 3 thủ thư vào ngày 08/10/2026. Kết quả là 5 trong 6 bạn đọc tự gia hạn được sách mà không cần hướng dẫn. Hai thủ thư đề nghị phóng to ô quét mã, và đề nghị này đã được sửa trong bản 0.9.
