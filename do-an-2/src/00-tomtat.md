#! Tóm tắt đồ án

Ở Đồ án 1, nhóm đã xây dựng TaskPilot – ứng dụng web quản lý dự án tích hợp trợ lý AI tương tác trên dữ liệu nghiệp vụ. Khi mở rộng hệ thống, phiên bản đầu bộc lộ bốn hạn chế chính. Mã nguồn AI dồn vào vài lớp quá lớn, và trợ lý chưa khai thác được tài liệu dự án. Ngoài ra, việc trao đổi, họp vẫn phải dùng công cụ ngoài, còn trọng số gợi ý phân công giữ cố định theo thiết lập ban đầu.

Đồ án 2 giải quyết đồng bộ bốn hạn chế trên. Nhóm tái cấu trúc module AI theo hướng tách rõ trách nhiệm và bổ sung bước xác nhận trước mọi thao tác ghi dữ liệu. Phân hệ truy xuất tăng cường sinh văn bản (Retrieval-Augmented Generation – RAG) cho phép trợ lý trả lời có dẫn nguồn từ tài liệu dự án. Không gian cộng tác mới tích hợp lưu trữ tệp phân quyền, trò chuyện thời gian thực và họp trực tuyến có ghi hình. Với gợi ý phân công, trọng số được học lại từ quyết định của người quản lý, qua bước kiểm định và phê duyệt trước khi kích hoạt. Hệ thống cũng hoàn thiện đăng nhập Google, GitHub, trang phân tích tiến độ và giám sát vận hành.

Hệ thống giữ kiến trúc Modular Monolith trên Spring Boot và React. Ở lần kiểm thử gần nhất, toàn bộ 915 ca backend, 256 ca frontend và 181 ca trình duyệt đều đạt. Lớp điều phối AI chính giảm từ 3.527 xuống 187 dòng. Trên bộ 60 câu hỏi có đáp án chuẩn, trợ lý đạt độ chính xác 91,7% (vượt mục tiêu 80%) và lên 95,0% sau hai bản sửa. Tuy vậy, trợ lý còn dễ tin vào giả định sai trong câu hỏi. API trên môi trường triển khai cũng chậm (trung bình 2,3 giây) do khoảng cách giữa backend và cơ sở dữ liệu.

So với đề cương, nhóm dùng tìm kiếm lưới (grid search) theo đợt thay cho Online Gradient Descent, kèm phân tích đối chiếu ở Chương 5. Hai nội dung chưa kiểm chứng thực tế gồm chất lượng gợi ý phân công trong dự án thật và chất lượng cuộc họp đông người.

**Từ khóa:** quản lý dự án, AI Agent, Retrieval-Augmented Generation, WebRTC, OAuth 2.0, học trọng số từ phản hồi.
