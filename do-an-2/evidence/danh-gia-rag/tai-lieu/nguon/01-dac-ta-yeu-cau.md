# Đặc tả yêu cầu phần mềm Thư viện Sao Mai

Phiên bản 1.2, ngày 14/09/2026. Người soạn: Vy, phân tích nghiệp vụ.

## 1. Mục đích và phạm vi

Thư viện cộng đồng Sao Mai có ba cơ sở là Đồi Xanh, Bờ Sông và Phố Cũ. Hiện nay mỗi cơ sở ghi việc mượn trả vào một bảng tính riêng, nên thủ thư không biết một cuốn sách đang nằm ở cơ sở nào và bạn đọc phải gọi điện để hỏi. Phần mềm mới gom toàn bộ danh mục sách, hồ sơ bạn đọc và lịch sử mượn trả của ba cơ sở vào một nơi.

Giai đoạn 1 gồm trang web cho bạn đọc, màn hình quầy cho thủ thư và ứng dụng điện thoại. Các phần sau nằm ngoài phạm vi của giai đoạn 1: bán sách, đọc sách điện tử trong ứng dụng, thanh toán bằng thẻ ngân hàng và mượn liên thư viện với đơn vị khác.

## 2. Vai trò người dùng

Hệ thống có bốn vai trò. Bạn đọc tìm sách, đặt trước, gia hạn và xem lịch sử mượn của chính mình. Thủ thư lập phiếu mượn, nhận trả, thu tiền phạt và sửa thông tin đầu sách. Kế toán chỉ xem và xuất báo cáo thu tiền phạt, không được sửa phiếu mượn. Quản trị viên quản lý tài khoản, phân quyền và cấu hình các mức phí.

## 3. Thẻ bạn đọc và hạn mức mượn

Thư viện phát hành ba loại thẻ. Thẻ phổ thông được mượn tối đa 5 cuốn cùng lúc, mỗi cuốn trong 14 ngày. Thẻ nghiên cứu được mượn tối đa 12 cuốn cùng lúc, mỗi cuốn trong 30 ngày, và chỉ cấp cho người có giấy giới thiệu của trường hoặc cơ quan. Thẻ thiếu nhi dành cho bạn đọc dưới 15 tuổi, được mượn tối đa 3 cuốn trong 14 ngày và phải có người giám hộ xác nhận khi đăng ký.

Mỗi thẻ có hiệu lực 12 tháng kể từ ngày cấp. Hệ thống nhắc bạn đọc gia hạn thẻ khi còn 30 ngày.

## 4. Gia hạn và đặt trước

Mỗi lượt mượn được gia hạn tối đa 2 lần, mỗi lần thêm 7 ngày. Bạn đọc không gia hạn được khi sách đã quá hạn hoặc khi có người khác đang đặt trước cuốn đó.

Bạn đọc được đặt trước tối đa 3 cuốn cùng lúc. Khi sách về, hệ thống gửi thông báo và quầy giữ sách trong 48 giờ. Hết 48 giờ mà bạn đọc chưa tới lấy, lượt đặt bị hủy và sách chuyển cho người đặt kế tiếp.

## 5. Phí phạt và bồi thường

Sách trả trễ bị phạt 2.000 đồng cho mỗi cuốn mỗi ngày. Tiền phạt của một cuốn không vượt quá 50.000 đồng, dù trễ bao lâu. Khi tổng nợ của một bạn đọc vượt 100.000 đồng, hệ thống khóa quyền mượn cho tới khi bạn đọc trả hết nợ.

Bạn đọc làm mất hoặc làm hỏng nặng phải bồi thường 150% giá bìa. Nếu tìm lại được sách trong vòng 60 ngày, thư viện hoàn lại số tiền bồi thường sau khi trừ tiền phạt trả trễ.

Trong giai đoạn 1, bạn đọc trả tiền phạt bằng tiền mặt tại quầy hoặc chuyển khoản qua mã QR. Thủ thư in biên nhận cho cả hai cách.

## 6. Tìm kiếm sách

Bạn đọc tìm theo tên sách, tác giả, chủ đề hoặc mã ISBN. Ô tìm kiếm phải hiểu cả chữ không dấu, ví dụ gõ "tat den" vẫn ra cuốn "Tắt đèn". Với danh mục 200.000 đầu sách, kết quả phải hiện ra trong vòng 2 giây. Mỗi kết quả cho biết sách còn hay hết ở từng cơ sở.

## 7. Thông báo

Hệ thống gửi thư điện tử nhắc trả sách hai lần: 3 ngày trước hạn và đúng ngày đến hạn. Khi sách đặt trước đã về, hệ thống gửi cả thư điện tử và thông báo trên ứng dụng. Bạn đọc tắt được thông báo trên ứng dụng, nhưng không tắt được thư nhắc trả sách.

## 8. Yêu cầu phi chức năng

Thư viện mở cửa từ 08:00 đến 20:30, từ thứ Ba đến Chủ nhật, và nghỉ thứ Hai để kiểm kê. Trong giờ mở cửa, hệ thống phải sẵn sàng ít nhất 99,5% thời gian. Hệ thống phục vụ được 300 người dùng cùng lúc. Thông tin cá nhân của bạn đọc được mã hóa khi lưu và bị xóa sau 24 tháng kể từ khi thẻ hết hiệu lực.
