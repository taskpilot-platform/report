# Kết luận và hướng phát triển

Chương này tóm tắt kết quả của đồ án, nêu những điểm còn hạn chế và đề xuất các việc nên làm tiếp theo.

## Kết quả đạt được

Sau bốn tháng, nhóm đã hoàn thành sáu trong tám mục tiêu. Hai mục tiêu còn lại, về họp trực tuyến và gợi ý thích ứng, mới đạt một phần vì chưa được thử với đủ người dùng thật. TaskPilot không còn chỉ là nơi theo dõi công việc. Trong cùng một dự án, thành viên có thể trò chuyện, chia sẻ tệp, họp và xem lại bản ghi, rồi hỏi trợ lý AI về chính tài liệu của dự án.

Về kỹ thuật, đồ án có năm kết quả chính:

- **Module AI dễ bảo trì hơn.** Lớp xử lý chính giảm từ 3.527 xuống 187 dòng. Từng phần nhỏ được kiểm thử riêng, và số tệp kiểm thử backend tăng từ 3 lên 180.
- **Trợ lý AI được kiểm soát bằng mã nguồn, không chỉ bằng lời nhắc.** Thao tác ghi dữ liệu phải chờ người dùng xác nhận, và quyền truy cập được kiểm tra ở backend trong từng lần gọi hàm.
- **Trợ lý AI trả lời đúng phần lớn câu hỏi về tài liệu.** Trên bộ 60 câu hỏi có đáp án ghi sẵn, trợ lý đúng 91,7%. Phép đo cũng giúp nhóm tìm ra và sửa ba lỗi mà kiểm thử tự động không phát hiện được. Sau khi sửa hai lỗi đầu, tỉ lệ này là 95,0%.
- **Gợi ý phân công học được từ người quản lý.** Quy trình học, kiểm định, phê duyệt, kích hoạt và hoàn tác đã chạy trọn vẹn. Mô phỏng cho thấy bước kiểm định ngăn được phần lớn thay đổi sai.
- **Hệ thống quan sát được.** Nhờ số liệu trên Grafana, nhóm xác định được API chậm vì backend và cơ sở dữ liệu đặt xa nhau, thay vì phỏng đoán và tối ưu nhầm chỗ.

Đồ án cũng để lại hai bài học về cách làm việc. Thứ nhất, khi nhiều người dùng chung một cơ sở dữ liệu, quy ước bằng lời là chưa đủ. Sau sự cố trùng phiên bản migration, nhóm đưa việc kiểm tra phiên bản vào CI. Thứ hai, kiểm thử với API giả lập không thay được kiểm thử với backend thật. Bộ kiểm thử thứ hai tìm ra mười lỗi mà bộ thứ nhất không phát hiện.

## Hạn chế

- **Chất lượng của AI chưa được chứng minh trong dự án thật.** Độ chính xác của RAG mới được đo trên một bộ tài liệu nhỏ do Claude soạn. Với 40 câu hỏi do người khác viết, trợ lý chỉ đúng 72,5%, vì dễ tin vào giả định sai trong câu hỏi. Trọng số thích ứng chưa có dữ liệu từ người dùng thật.
- **API phản hồi chậm và backend có lúc ngừng.** Mỗi lượt gọi API mất trung bình 2,3 giây. Space miễn phí ngủ khi không có người dùng, và cần khoảng một phút rưỡi để khởi động lại.
- **Thuật toán học còn hẹp.** Hệ thống chỉ học sự đánh đổi giữa kỹ năng và tải công việc, nên chưa phù hợp với người quản lý coi trọng kết quả trước đây. Thuật toán cũng chỉ học theo lựa chọn của người quản lý, chứ không tìm ra người làm tốt nhất.
- **Backend chỉ chạy được một bản.** Bộ phân phối tin nhắn, danh sách thao tác AI chờ xác nhận và mã đổi token sau đăng nhập đều nằm trong bộ nhớ của một tiến trình.
- **Trò chuyện chậm dần khi phòng đông người.** Backend kiểm tra quyền của từng người nhận trước khi chuyển tin. Vì cơ sở dữ liệu ở xa, mỗi người thêm vào làm tin đến chậm thêm khoảng 1,2 giây.
- **Cuộc họp chưa được thử với nhiều người.** Cuộc họp đông nhất mới có hai người, và hệ thống chưa giới hạn số người trong một phòng họp.

## Hướng phát triển

Các việc dưới đây được chia thành ba nhóm, xếp theo mức độ ảnh hưởng đến người dùng.

**Cải thiện trải nghiệm hiện tại.** Việc đầu tiên là đặt backend và cơ sở dữ liệu trong cùng một vùng, trên một máy chủ không ngủ, vì đây là nguyên nhân chính khiến mọi màn hình đều chậm. Song song đó, nhóm sẽ kiểm tra quyền của mọi người nhận tin bằng một truy vấn duy nhất, giới hạn số người trong phòng họp và thử họp với 4 đến 6 người. Phần ghi hình cũng cần chuyển sang API mới, vì LiveKit đã đánh dấu API đang dùng là lỗi thời [@lk-egress].

**Chứng minh chất lượng của AI.** Với RAG, nhóm sẽ đo lại trên tài liệu của một dự án thật, do người ngoài nhóm đặt câu hỏi và chấm. Để trợ lý từ chối đúng lúc hơn, nhóm sẽ thử hai cách. Cách thứ nhất là yêu cầu trợ lý đối chiếu giả định trong câu hỏi với tài liệu trước khi trả lời. Cách thứ hai là thêm bước xếp hạng lại (reranking), vì ngưỡng tương đồng hiện nay không lọc được đoạn lạc đề. Với gợi ý phân công, cách thu thập dữ liệu thật nhất là dùng chính TaskPilot để quản lý các dự án tiếp theo. Khi có đủ dữ liệu, nhóm sẽ tăng mẫu kiểm định lên 20 và mở rộng sang lưới hai tham số. Trong thời gian chờ, thuật toán có thể được thử trên TAWOS, một bộ dữ liệu công khai về các dự án Agile mã nguồn mở [@tawos]. Tuy nhiên, bộ dữ liệu này không có sẵn điểm kỹ năng và điểm nghiệm thu như TaskPilot, nên kết quả chỉ dùng để tham khảo.

**Mở rộng hệ thống.** Để chạy nhiều bản backend, các trạng thái trong bộ nhớ phải được chuyển sang một nơi lưu trữ dùng chung, và tin nhắn thời gian thực phải đi qua một message broker. Sau đó, nhóm có thể phát triển những hướng đã nêu trong đề cương, gồm ứng dụng di động, hỗ trợ nhiều tổ chức trên cùng một hệ thống (multi-tenant) và phân tích hình ảnh trong bản ghi cuộc họp.
