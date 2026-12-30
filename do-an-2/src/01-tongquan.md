# Tổng quan đề tài

Đề tài tiếp tục phát triển nền tảng TaskPilot từ Đồ án 1 nhằm khắc phục các hạn chế nảy sinh khi mở rộng hệ thống. Chương này trình bày lý do chọn đề tài, mục tiêu cụ thể, phạm vi thực hiện và vị trí của TaskPilot so với các sản phẩm liên quan.

## Lý do chọn đề tài

Trong Đồ án 1, nhóm đã xây dựng TaskPilot – ứng dụng web quản lý dự án phần mềm theo Scrum và Kanban [@da1]. Điểm nổi bật của hệ thống là trợ lý AI Copilot, cho phép người dùng ra lệnh bằng tiếng Việt để tạo công việc, chuyển trạng thái hoặc gợi ý phân công qua cơ chế gọi hàm. Tuy nhiên, khi tiếp tục mở rộng, kiến trúc ban đầu bộc lộ bốn nút thắt lớn.

**Thứ nhất, mã nguồn module AI khó bảo trì.** Toàn bộ luồng hội thoại tập trung trong lớp `AiStreamingService` (3.527 dòng), còn các hàm công cụ dồn vào lớp `TaskPilotAiTools` (2.155 dòng). Do gắn kết quá chặt, mọi thay đổi nhỏ đều tác động trực tiếp đến hai lớp này. Điều đó gây xung đột khi làm việc song song và cản trở kiểm thử đơn vị.

**Thứ hai, trợ lý AI chưa khai thác được tài liệu dự án.** Copilot ở Đồ án 1 chỉ truy vấn dữ liệu có cấu trúc như công việc, sprint và bình luận. Trước câu hỏi về đặc tả hay biên bản họp, mô hình thiếu căn cứ thực tế. Điều này dễ dẫn đến câu trả lời thiếu chính xác (ảo giác – hallucination).

**Thứ ba, hệ thống thiếu công cụ cộng tác tích hợp.** Vì chưa có nhắn tin, chia sẻ tệp và họp trực tuyến, thành viên phải trao đổi trên ứng dụng bên ngoài. Quyết định kỹ thuật vì thế tách rời khỏi công việc tương ứng, gây khó khăn cho việc tra cứu lại.

**Thứ tư, trọng số gợi ý phân công còn cố định.** Hệ thống chấm điểm ứng viên theo mức phù hợp kỹ năng, khối lượng công việc và kết quả trước đây bằng bộ trọng số tĩnh. Dù quản lý dự án thường xuyên ưu tiên chuyên môn hơn độ rảnh rỗi, gợi ý vẫn lặp lại người ít việc nhất.

Từ bốn nút thắt trên, nhóm chọn đề tài “Phát triển hệ thống quản lý dự án thông minh tích hợp AI Agent” cho Đồ án 2.

## Mục đích và mục tiêu

Mục đích tổng quát của đề tài là nâng cấp TaskPilot thành không gian làm việc thống nhất cho nhóm phần mềm. Thành viên vừa quản lý tiến độ, vừa trao đổi, họp và tra cứu tài liệu tại một nơi, còn trợ lý AI hiểu rõ ngữ cảnh của dự án.

Từ mục đích đó, nhóm xác lập tám mục tiêu cụ thể trong {bang:muc-tieu} để làm căn cứ đối chiếu ở Chương 5.

!bang muc-tieu | Mục tiêu của Đồ án 2 | 1.3 4.2 10
Mã | Mục tiêu | Kết quả cần đạt
MT1 | Tái cấu trúc module AI | Tách các lớp quá lớn thành thành phần có trách nhiệm rõ ràng, có kiểm thử tự động, không làm thay đổi chức năng đang có
MT2 | Hỏi đáp trên tài liệu dự án (RAG) | Nạp được tài liệu PDF, Word, Markdown; tìm theo ngữ nghĩa trên pgvector; trợ lý trả lời theo tài liệu; độ chính xác từ 80% trở lên
MT3 | Lưu trữ tệp và trò chuyện | Tệp dùng chung có phân quyền; tin nhắn thời gian thực qua WebSocket
MT4 | Họp trực tuyến và ghi hình | Nhóm từ 4 đến 6 người họp được bằng video trên trình duyệt; cuộc họp được ghi hình và xem lại
MT5 | Trọng số thích ứng | Trọng số gợi ý phân công thay đổi theo quyết định của người quản lý
MT6 | Đăng nhập bằng Google và GitHub | Đăng nhập OAuth2 dùng chung cơ chế JWT hiện có
MT7 | Trang phân tích dự án | Có biểu đồ Burndown, Velocity và Workload
MT8 | Giám sát vận hành | Thu thập được chỉ số của ứng dụng, có bảng theo dõi trên Grafana
!het

Mỗi mục tiêu trên được ánh xạ sang các yêu cầu chức năng ở Chương 3 và đánh giá bằng bằng chứng thực nghiệm tại Mục 5.6.

## Đối tượng và phạm vi

### Đối tượng nghiên cứu

Đồ án tập trung nghiên cứu năm chủ đề kỹ thuật gắn với các hạn chế nêu trên:

- Quy trình cộng tác của nhóm phần mềm nhỏ, gồm giao việc, trao đổi, họp và nghiệm thu.
- Kỹ thuật RAG từ trích xuất văn bản, chia đoạn, biểu diễn vector đến tìm kiếm tương đồng.
- Các giao thức thời gian thực trên trình duyệt gồm WebSocket, STOMP và WebRTC.
- Cách học trọng số xếp hạng từ lựa chọn của người quản lý khi số mẫu còn ít.
- Tổ chức ranh giới phụ thuộc trong kiến trúc Modular Monolith khi mã nguồn mở rộng.

### Phạm vi thực hiện

TaskPilot hướng tới nhóm từ 4 đến 6 thành viên làm việc theo Scrum hoặc Kanban trên trình duyệt web. Ứng dụng di động gốc chưa nằm trong phạm vi hiện tại.

Báo cáo tập trung vào phần xây dựng mới và tái cấu trúc trong Đồ án 2. Các chức năng kế thừa từ Đồ án 1 chỉ được nhắc lại khi cần làm rõ thiết kế. Các nền tảng lý thuyết đã trình bày ở Đồ án 1 [@da1] như Scrum, Kanban, LLM, Function Calling, AHP, Spring Boot và React cũng không được lặp lại.

Đề tài không huấn luyện mô hình ngôn ngữ mới, không tự vận hành máy chủ video riêng và chưa hỗ trợ mô hình đa tổ chức (multi-tenant).

## Phương pháp và kế hoạch thực hiện

Nhóm triển khai theo từng giai đoạn ngắn gồm khảo sát, thiết kế, hiện thực, kiểm thử và viết tài liệu. Mã nguồn nằm trong hai kho backend và frontend trên GitHub. Từ tháng 11/2026, nhóm chuyển hẳn sang làm việc trên nhánh riêng và chỉ hợp nhất qua pull request sau khi các bước CI đều đạt.

{bang:ke-hoach} đối chiếu kế hoạch đề cương với thời điểm hợp nhất thực tế. Do các phần lõi về cộng tác và họp hoàn tất bản đầu sớm, thời gian còn lại được dùng để siết chặt bảo mật và mở rộng kiểm thử.

!bang ke-hoach | Kế hoạch theo đề cương và thời điểm thực hiện | 4.6 3.6 7.3
Giai đoạn | Kế hoạch | Thực hiện
Tái cấu trúc module AI | 01/09 – 15/09/2026 | Bản đầu ngày 04/09; hoàn thiện cùng cơ chế chuyển mô hình dự phòng ngày 08/10
Hỏi đáp trên tài liệu (RAG) | 15/09 – 05/10/2026 | Backend ngày 13/09, frontend ngày 21/09
Trò chuyện và lưu trữ tệp | 05/10 – 20/10/2026 | Ngày 08/10; bổ sung trò chuyện nhóm và tin nhắn nâng cao đến ngày 04/12
Họp trực tuyến và ghi hình | 20/10 – 15/11/2026 | Bản đầu ngày 08/10; ghi hình phía máy chủ ngày 23/11, nâng lên 1080p ngày 03/12
Đăng nhập OAuth2 | 15/11 – 24/11/2026 | Ngày 27/10; siết chặt bảo mật từ 15/11 đến 24/11
Giám sát vận hành | 24/11 – 10/12/2026 | Ngày 23/11
Trọng số thích ứng và trang phân tích | 10/12 – 22/12/2026 | Trọng số ngày 20/12, trang phân tích ngày 22/12
Kiểm thử và viết báo cáo | 22/12/2026 – 01/01/2027 | Đang thực hiện
!het

## Các sản phẩm liên quan

Do Đồ án 1 đã khảo sát tính năng quản lý công việc của Jira, Trello và Asana, phần này chỉ đối chiếu ba năng lực mới. Đó là AI Agent hiểu dữ liệu dự án, công cụ trao đổi – họp tích hợp và hỗ trợ phân công công việc.

**Jira (Atlassian)** cho phép giao việc và nhắc tên agent trong bình luận nhờ đồ thị dữ liệu Teamwork Graph [@jira-ai]. Tuy nhiên, tính năng AI đòi hỏi gói Cloud trả phí, còn trao đổi và họp vẫn nằm ở sản phẩm riêng.

**Asana** có AI Teammates tạo công việc theo đúng phân quyền và yêu cầu phê duyệt ở thao tác nhạy cảm [@asana-ai]. Dù vậy, AI Meetings chỉ tổng hợp nội dung từ Zoom, Google Meet hoặc Microsoft Teams [@asana-meet], nên cuộc họp vẫn diễn ra ngoài nền tảng.

**ClickUp** gần với định hướng hợp nhất nhất khi tích hợp sẵn nhắn tin, gọi video (SyncUps), ghi hình và ghi chú AI [@clickup-sync]. Tuy nhiên, AI Assign dựa trên đoạn mô tả do người quản lý tự viết cho từng thành viên [@clickup-assign]. Cách làm này đòi hỏi cập nhật thủ công thay vì học từ quyết định cũ.

**Microsoft Teams** rất mạnh về trò chuyện và họp trực tuyến, có agent Facilitator tóm tắt quyết định và tạo đầu việc [@teams-fac]. Đổi lại, tính năng cần giấy phép Microsoft Copilot và nền tảng không chuyên sâu về quản lý sprint.

{bang:san-pham} tóm tắt đối chiếu giữa bốn sản phẩm trên và TaskPilot theo ba tiêu chí đã chọn.

!bang san-pham | So sánh TaskPilot với các sản phẩm liên quan | 2.4 4.2 4.2 4.7
Sản phẩm | AI Agent trên dữ liệu dự án | Trao đổi và họp | Gợi ý người nhận việc
Jira | Có, dùng Teamwork Graph | Ở sản phẩm khác trong hệ sinh thái | Không thấy tài liệu mô tả cách chấm điểm theo kỹ năng và tải công việc
Asana | Có, AI Teammates | Ghi nội dung họp từ Zoom, Meet, Teams | Agent gán được người nhận, theo hướng dẫn của người dùng
ClickUp | Có, ClickUp Brain | Có sẵn trò chuyện, gọi video, ghi hình | AI Assign, dựa trên câu mô tả từng thành viên
Microsoft Teams | Có, cần giấy phép Copilot | Có sẵn và rất mạnh | Không phải trọng tâm
TaskPilot | Có, 85 hàm AI gọi được và RAG trên tài liệu dự án | Có sẵn trò chuyện, tệp, họp, ghi hình | Chấm điểm công khai theo ba tiêu chí, trọng số học từ quyết định của từng quản lý
!het

Từ khảo sát trên, nhóm chọn ba trụ cột tạo sự khác biệt cho TaskPilot. Thứ nhất, gợi ý phân công phải giải thích được qua điểm kỹ năng, tải công việc và kết quả trước đây. Thứ hai, việc điều chỉnh trọng số phải dựa trên dữ liệu, có kiểm định, phê duyệt và hoàn tác. Thứ ba, trao đổi, họp, tài liệu và công việc cùng dùng chung cơ chế phân quyền theo dự án. Thông tin so sánh dựa trên tài liệu công khai của nhà cung cấp, và đề tài không đặt mục tiêu cạnh tranh về độ rộng tính năng thương mại.

## Đóng góp chính của đồ án

Đồ án 2 mang lại năm đóng góp kỹ thuật chính có thể kiểm chứng:

1. **Phân hệ RAG bền vững trên PostgreSQL.** Hàng đợi nạp tài liệu có thể tiếp tục sau khi chạm hạn ngạch và chỉ công bố kết quả trong một giao dịch khi hoàn tất.
2. **Kiểm soát thao tác ghi cho AI Agent.** Mô hình ngôn ngữ chỉ được đề xuất, còn việc thực thi luôn cần người dùng xác nhận kèm tái kiểm tra quyền và phiên bản dữ liệu.
3. **Quy trình học trọng số có kiểm soát.** Chu trình khép kín gồm lưu vết bảng điểm, tạo đề xuất, kiểm định theo thời gian, phê duyệt, kích hoạt và hoàn tác.
4. **Không gian cộng tác hợp nhất.** Trò chuyện, tệp, họp và ghi hình cùng chịu một biên bảo mật, trong đó quyền truy cập được kiểm tra lại cả khi phát tin nhắn.
5. **Bộ kiểm thử tự động đa tầng.** Kết hợp kiểm thử đơn vị, tích hợp PostgreSQL thật, trình duyệt và backend đang chạy để phát hiện sớm lỗi hồi quy.

## Bố cục báo cáo

Phần còn lại gồm năm chương và phụ lục. Chương 2 trình bày cơ sở lý thuyết các kỹ thuật mới. Chương 3 đi từ phân tích yêu cầu đến thiết kế kiến trúc, phân hệ, cơ sở dữ liệu và triển khai. Chương 4 mô tả quá trình xây dựng, giao diện và bốn sự cố kỹ thuật tiêu biểu. Chương 5 báo cáo kết quả kiểm thử, đo lường và đối chiếu mục tiêu. Chương 6 kết luận, nêu hạn chế và hướng phát triển. Phụ lục gồm phân công, danh sách API, hướng dẫn cài đặt kèm kịch bản demo và khai báo sử dụng công cụ AI.

Các hình không ghi nguồn đều do nhóm vẽ hoặc chụp trực tiếp từ TaskPilot; tên người và dữ liệu trong ảnh là dữ liệu thử nghiệm.
