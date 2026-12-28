# Quy trình làm việc của nhóm phát triển Thư viện Sao Mai

Cập nhật ngày 21/09/2026. Người soạn: Khánh, trưởng nhóm.

## Nhịp làm việc

Nhóm làm theo sprint dài 2 tuần, bắt đầu vào thứ Hai. Buổi lập kế hoạch diễn ra lúc 09:00 sáng thứ Hai đầu sprint và kéo dài tối đa 90 phút. Mỗi ngày nhóm họp nhanh lúc 09:15 trong 15 phút. Buổi trình bày kết quả (sprint review) diễn ra lúc 15:00 chiều thứ Sáu của tuần thứ hai, có mời đại diện thư viện. Buổi nhìn lại (retrospective) diễn ra ngay sau đó và chỉ có người trong nhóm.

## Ước lượng công việc

Nhóm ước lượng bằng điểm theo dãy Fibonacci. Một công việc lớn hơn 8 điểm phải được tách nhỏ trước khi đưa vào sprint, vì các việc lớn thường kéo dài sang sprint sau. Tổng điểm nhận vào một sprint không vượt quá mức trung bình của ba sprint gần nhất.

## Nhánh mã nguồn

Mỗi công việc có một nhánh riêng, đặt tên theo mẫu `feat/<mã việc>-<mô tả ngắn>` hoặc `fix/<mã việc>-<mô tả ngắn>`. Các nhánh tách ra từ `develop` và gộp trở lại `develop`. Nhánh `main` chỉ nhận mã khi phát hành. Không ai được đẩy thẳng lên `develop` hoặc `main`.

## Duyệt mã nguồn

Mỗi yêu cầu gộp mã cần ít nhất 1 người duyệt. Riêng thay đổi trong mô-đun Phí phạt cần 2 người duyệt, vì sai ở đây là sai tiền của bạn đọc. Một yêu cầu gộp mã không nên quá 400 dòng thay đổi. Người được gán duyệt phải phản hồi trong 1 ngày làm việc.

## Khi nào một công việc được coi là xong

Một công việc chỉ được chuyển sang cột Hoàn thành khi đủ năm điều kiện: mã đã gộp vào `develop`, kiểm thử đơn vị đều đạt, độ bao phủ của phần mã mới từ 75% trở lên, tài liệu liên quan đã cập nhật, và người kiểm thử đã xác nhận trên môi trường staging.

## Mức độ lỗi và thời hạn sửa

Lỗi được chia bốn mức. Mức S1 là lỗi làm quầy không mượn trả được hoặc mất dữ liệu, phải sửa trong 4 giờ. Mức S2 là lỗi làm hỏng một chức năng chính nhưng có cách làm tạm, phải sửa trong 1 ngày làm việc. Mức S3 là lỗi nhỏ, sửa trong sprint hiện tại. Mức S4 là góp ý về giao diện, đưa vào danh sách chờ.

## Trao đổi và báo vướng mắc

Câu hỏi về công việc được đặt ở kênh chung của nhóm, không nhắn riêng, để người khác cùng đọc được. Ai bị kẹt quá 2 giờ thì phải báo trưởng nhóm, không đợi tới buổi họp ngày hôm sau. Quyết định quan trọng phải ghi vào biên bản họp trong ngày.

## Nghỉ phép

Thành viên muốn nghỉ báo trước ít nhất 3 ngày làm việc và ghi vào lịch chung. Trước ngày phát hành 5 ngày, nhóm hạn chế nghỉ trừ trường hợp ốm đau.
