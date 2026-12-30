# Kết luận và hướng phát triển

Chương cuối tổng kết kết quả đạt được đối chiếu với mục tiêu ban đầu, nhìn nhận thẳng thắn những hạn chế còn tồn tại và đề xuất các hướng phát triển ưu tiên cho giai đoạn tiếp theo.

## Kết quả đạt được

Sau bốn tháng triển khai, nhóm đã hoàn thành sáu trong tám mục tiêu đề ra (MT1, MT2, MT3, MT6, MT7, MT8). Hai mục tiêu còn lại về họp trực tuyến (MT4) và gợi ý thích ứng (MT5) đã hoàn thiện về kỹ thuật nhưng mới đạt một phần do chưa được kiểm chứng trên đủ người dùng thật. TaskPilot không còn chỉ là công cụ theo dõi công việc đơn lẻ. Trong cùng một dự án, thành viên có thể trò chuyện, chia sẻ tệp, họp trực tuyến, xem lại bản ghi và hỏi trợ lý AI trực tiếp về tài liệu dự án.

Về kỹ thuật, đồ án đạt được năm kết quả nổi bật:

- **Module AI dễ bảo trì hơn.** Lớp xử lý chính `AiStreamingService` giảm từ 3.527 xuống 187 dòng. Từng thành phần nhỏ nay kiểm thử được riêng lẻ, và số tệp kiểm thử backend tăng từ 3 lên 180.
- **Trợ lý AI được kiểm soát bằng mã nguồn thay vì chỉ bằng lời nhắc.** Mọi thao tác ghi dữ liệu đều phải chờ người dùng xác nhận độc lập, và quyền truy cập luôn được kiểm tra ở backend trong từng lần gọi hàm.
- **Hỏi đáp tài liệu đạt độ chính xác cao.** Trên bộ 60 câu hỏi có đáp án ghi sẵn, trợ lý đạt 91,7% ở bản gốc. Phép đo còn giúp phát hiện và sửa ba lỗi ẩn mà kiểm thử tự động bỏ sót; sau hai bản sửa đầu, tỉ lệ đúng đạt 95,0%.
- **Gợi ý phân công học được từ người quản lý.** Quy trình lưu vết, học trọng số, kiểm định theo thời gian, phê duyệt, kích hoạt và hoàn tác đã vận hành trọn vẹn. Mô phỏng xác nhận bước kiểm định ngăn được phần lớn thay đổi sai lệch.
- **Hệ thống có khả năng quan sát vận hành.** Số liệu trên Grafana giúp xác định chính xác API chậm do backend và cơ sở dữ liệu đặt xa nhau, thay vì phỏng đoán và tối ưu nhầm chỗ.

Quá trình làm việc còn để lại hai bài học kinh nghiệm rõ ràng. Thứ nhất, khi nhiều người dùng chung một cơ sở dữ liệu, quy ước bằng lời là chưa đủ. Sau sự cố trùng phiên bản migration, nhóm đưa việc kiểm tra vào CI để chặn dứt điểm xung đột. Thứ hai, kiểm thử với API giả lập không thay được kiểm thử trên backend thật; tầng thứ hai đã phát hiện mười lỗi mà tầng đầu bỏ sót.

## Hạn chế

- **Chất lượng AI chưa được chứng minh trong dự án thật.** Độ chính xác RAG mới đo trên bộ tài liệu nhỏ do Claude soạn. Với 40 câu hỏi do người khác viết, trợ lý chỉ đúng 72,5% vì dễ tin vào giả định sai. Phần trọng số thích ứng cũng chưa có dữ liệu từ người dùng thật.
- **API phản hồi chậm và backend có lúc tạm ngừng.** Mỗi lượt gọi API trên bản triển khai mất trung bình 2,3 giây. Space miễn phí tự ngủ khi không có người dùng và mất khoảng một phút rưỡi để khởi động lại.
- **Thuật toán học còn hẹp.** Hệ thống chỉ học sự đánh đổi giữa kỹ năng và tải công việc, chưa phù hợp người quản lý coi trọng kết quả trước đây. Mô hình cũng chỉ học theo lựa chọn của người quản lý chứ không trực tiếp tìm ra người làm tốt nhất.
- **Backend chỉ chạy được một bản.** Bộ phân phối tin nhắn STOMP, danh sách thao tác AI chờ xác nhận và mã đổi token sau đăng nhập đều đang nằm trong bộ nhớ của một tiến trình duy nhất.
- **Trò chuyện chậm dần khi phòng đông người.** Backend kiểm tra quyền tuần tự từng người nhận trước khi chuyển tin. Do cơ sở dữ liệu ở xa, mỗi người thêm vào làm tin đến chậm thêm khoảng 1,2 giây.
- **Cuộc họp chưa được thử với nhiều người.** Phiên họp đông nhất mới có hai người, và hệ thống chưa đặt giới hạn số người tối đa trong một phòng họp.

## Hướng phát triển

Các công việc tiếp theo được chia thành ba giai đoạn ưu tiên theo mức độ ảnh hưởng đến người dùng:

**Ngắn hạn – Cải thiện trải nghiệm hiện tại.** Ưu tiên đầu tiên là đặt backend và cơ sở dữ liệu trong cùng một vùng trên máy chủ không ngủ, vì đây là nguyên nhân chính khiến mọi màn hình đều chậm. Song song đó, nhóm sẽ kiểm tra quyền của tất cả người nhận tin bằng một truy vấn duy nhất, giới hạn số người trong phòng họp và tổ chức họp thử 4 đến 6 người. Phần ghi hình cũng cần sớm nâng cấp sang API mới, vì LiveKit đã đánh dấu API đang dùng là lỗi thời [@lk-egress].

**Trung hạn – Chứng minh chất lượng của AI.** Với RAG, nhóm sẽ đo lại trên tài liệu của một dự án thật do người ngoài nhóm đặt câu hỏi và chấm độc lập. Để trợ lý từ chối đúng lúc hơn, hai hướng cần thử là buộc mô hình đối chiếu giả định trong câu hỏi với tài liệu trước khi trả lời, và thêm bước xếp hạng lại (reranking) vì ngưỡng tương đồng cố định không lọc được đoạn lạc đề. Với gợi ý phân công, dùng chính TaskPilot để quản lý các dự án tiếp theo sẽ tạo dữ liệu thật tự nhiên. Khi có đủ mẫu, nhóm sẽ tăng tập kiểm định lên 20 và mở rộng sang lưới hai tham số. Trong lúc chờ, có thể thử nghiệm trên bộ dữ liệu mở TAWOS về các dự án Agile [@tawos], dù cần lưu ý bộ này không có sẵn điểm kỹ năng và điểm nghiệm thu như TaskPilot.

**Dài hạn – Mở rộng hệ thống.** Muốn chạy nhiều bản backend, các trạng thái trong bộ nhớ cần được chuyển sang kho lưu trữ dùng chung, và tin nhắn thời gian thực đi qua một message broker. Sau đó, nhóm có thể phát triển tiếp các hướng nêu trong đề cương gồm ứng dụng di động, hỗ trợ đa tổ chức (multi-tenant) và phân tích hình ảnh trong bản ghi cuộc họp.
