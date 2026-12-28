# Biên bản họp nhóm Thư viện Sao Mai

## Cuộc họp ngày 05/10/2026

Có mặt: Khánh, Vy, Long, Thảo, Bảo. Thư ký: Vy.

Nhóm thống nhất giữ một cơ sở dữ liệu trung tâm thay vì mỗi cơ sở một bản, vì đồng bộ nhiều bản dễ lệch số lượng sách. Về phân công, Long phụ trách mô-đun Mượn trả và chế độ ngoại tuyến, Thảo phụ trách trang web và ứng dụng điện thoại, Vy phụ trách mô-đun Phí phạt cùng tài liệu nghiệp vụ, Bảo phụ trách kiểm thử.

Nhóm so sánh hai công cụ tìm kiếm và chọn Meilisearch thay cho Elasticsearch. Lý do là Meilisearch chạy ổn với 2 GB bộ nhớ, trong khi Elasticsearch cần khoảng 8 GB, còn máy chủ của thư viện có ít bộ nhớ.

## Cuộc họp ngày 19/10/2026

Có mặt: Khánh, Vy, Long, Thảo. Bảo vắng có phép. Thư ký: Thảo.

Đại diện thư viện đề nghị tăng hạn mức của thẻ phổ thông, vì nhiều gia đình dùng chung một thẻ. Nhóm đồng ý tăng từ 5 cuốn lên 7 cuốn, thời hạn mượn vẫn là 14 ngày. Quyết định này thay cho con số trong đặc tả phiên bản 1.2.

Thẻ thiếu nhi được miễn tiền phạt trong 3 ngày trễ đầu tiên. Từ ngày trễ thứ tư, tiền phạt tính như thẻ phổ thông.

Bản iOS của ứng dụng được dời sang giai đoạn 2, vì thư viện chưa có tài khoản nhà phát triển của Apple. Giai đoạn 1 chỉ phát hành bản Android.

## Cuộc họp ngày 16/11/2026

Có mặt: Khánh, Vy, Long, Thảo, Bảo. Thư ký: Bảo.

Bảo báo cáo kết quả đo tải: với 300 người dùng cùng lúc trong 30 phút, 95% yêu cầu trả lời trong 1,8 giây và tỷ lệ lỗi là 0,4%. Nhóm ghi nhận một lỗi mức S2: khi máy ở quầy có mạng trở lại, một số giao dịch ngoại tuyến bị gửi hai lần nên phiếu mượn bị trùng. Long nhận sửa và phải xong trước ngày 20/11/2026.

Nhóm chốt lịch chạy thử. Cơ sở Đồi Xanh chạy thử từ ngày 07/12/2026. Hai cơ sở Bờ Sông và Phố Cũ chạy từ ngày 21/12/2026 nếu Đồi Xanh không gặp lỗi nặng. Vy chuẩn bị 2 buổi hướng dẫn cho thủ thư, mỗi buổi 3 giờ, tổ chức trong tuần đầu tháng 12.
