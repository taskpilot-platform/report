# Hướng dẫn triển khai và vận hành Thư viện Sao Mai

Cập nhật ngày 02/11/2026. Người soạn: Long.

## Các môi trường

Nhóm có ba môi trường: phát triển, staging và chạy thật. Staging được làm mới vào mỗi Chủ nhật bằng bản sao của dữ liệu thật đã ẩn danh. Không ai được chép dữ liệu thật chưa ẩn danh về máy cá nhân.

Môi trường chạy thật có 2 máy chủ ứng dụng, mỗi máy 4 vCPU và 8 GB bộ nhớ, cùng 1 máy chủ cơ sở dữ liệu 8 vCPU và 32 GB bộ nhớ.

## Khung giờ triển khai

Bản mới chỉ được đưa lên môi trường chạy thật từ 21:00 đến 23:00 các ngày thứ Ba, thứ Tư và thứ Năm, tức là sau giờ đóng cửa. Nhóm không triển khai vào thứ Sáu, cuối tuần và ngày trước kỳ nghỉ lễ, vì khi đó khó gọi đủ người nếu có sự cố.

## Các bước triển khai

Trước khi triển khai, người trực kiểm tra ba việc: bộ kiểm thử hồi quy đã đạt trên staging, bản sao lưu gần nhất đã hoàn tất, và người duyệt phát hành đã đồng ý trên kênh chung. Sau đó người trực chạy tập lệnh `deploy.sh` với số phiên bản. Hệ thống dùng hai cụm song song, bản mới chạy trên cụm rảnh rồi mới chuyển lưu lượng sang.

## Quay về bản cũ

Bản cũ được giữ trên cụm còn lại trong 24 giờ. Nếu bản mới lỗi, người trực chạy `rollback.sh` để chuyển lưu lượng về, việc này mất dưới 5 phút. Vì vậy, thay đổi cấu trúc cơ sở dữ liệu phải tương thích ngược ít nhất một phiên bản.

## Sao lưu và khôi phục

Hệ thống sao lưu toàn bộ lúc 02:00 mỗi ngày và sao lưu phần thay đổi mỗi 30 phút. Các bản sao lưu được giữ 35 ngày. Khi có sự cố nặng, lượng dữ liệu mất tối đa là 30 phút và thời gian khôi phục tối đa là 2 giờ. Nhóm diễn tập khôi phục mỗi quý một lần.

## Theo dõi và trực sự cố

Hệ thống báo động khi tỷ lệ lỗi vượt 2% trong 5 phút, hoặc khi 95% yêu cầu trả lời chậm hơn 3 giây trong 10 phút liên tiếp. Mỗi tuần có một người trực. Người trực phải phản hồi trong 15 phút kể từ khi nhận báo động, kể cả ban đêm.

## Khóa và mật khẩu hệ thống

Khóa và mật khẩu hệ thống nằm trong Vault, không ghi vào mã nguồn hay tệp cấu hình. Các khóa được thay mỗi 90 ngày, và thay ngay khi có người rời nhóm.
