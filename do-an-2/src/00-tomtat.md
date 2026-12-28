#! Tóm tắt đồ án

Trong Đồ án 1, nhóm đã xây dựng TaskPilot, một ứng dụng web quản lý dự án phần mềm có trợ lý AI thực hiện được các thao tác trên dữ liệu dự án. Hệ thống khi đó còn bốn hạn chế: mã nguồn module AI dồn vào vài lớp quá lớn, trợ lý AI không đọc được tài liệu của dự án, thành viên phải dùng ứng dụng khác để trao đổi và họp, và trọng số gợi ý phân công không thay đổi theo từng người quản lý.

Đồ án 2 giải quyết bốn hạn chế trên. Nhóm tách module AI thành các phần nhỏ hơn và bổ sung bước xác nhận trước mọi thao tác ghi dữ liệu. Nhờ phân hệ truy xuất tăng cường sinh văn bản (Retrieval-Augmented Generation – RAG), trợ lý AI trả lời dựa trên tài liệu của dự án. Không gian cộng tác mới gồm lưu trữ tệp, trò chuyện thời gian thực và họp trực tuyến có ghi hình. Phần gợi ý phân công học lại trọng số từ quyết định của người quản lý, có kiểm định trên dữ liệu mới và cần quản trị viên phê duyệt trước khi áp dụng. Nhóm cũng hoàn thiện đăng nhập bằng Google và GitHub, trang phân tích tiến độ và hệ thống giám sát vận hành.

Hệ thống theo kiến trúc Modular Monolith, dùng Spring Boot và React. Ở lần kiểm thử gần nhất, toàn bộ 915 ca backend, 256 ca frontend và 181 ca trên trình duyệt đều đạt. Lớp xử lý luồng AI chính giảm từ 3.527 xuống 187 dòng. Trên bộ 60 câu hỏi có đáp án ghi sẵn, trợ lý AI trả lời đúng 91,7%, cao hơn mục tiêu 80%, và đạt 95,0% sau khi nhóm sửa hai lỗi tìm được nhờ phép đo. Tuy nhiên, trợ lý còn dễ tin vào giả định sai trong câu hỏi, và mỗi lượt gọi API trên bản triển khai mất trung bình 2,3 giây, chủ yếu vì backend và cơ sở dữ liệu đặt xa nhau.

So với đề cương, nhóm dùng tìm kiếm lưới (grid search) theo đợt thay cho Online Gradient Descent, với lý do và kết quả so sánh ở Chương 5. Hai nội dung chưa được kiểm chứng là chất lượng gợi ý phân công trong dự án thật và chất lượng cuộc họp đông người.

**Từ khóa:** quản lý dự án, AI Agent, Retrieval-Augmented Generation, WebRTC, OAuth 2.0, học trọng số từ phản hồi.
