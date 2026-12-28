# Tổng quan đề tài

Chương này giải thích vì sao nhóm tiếp tục phát triển TaskPilot trong Đồ án 2, hệ thống cần đạt được những gì, và đề tài khác gì so với các sản phẩm quản lý dự án đang có trên thị trường.

## Lý do chọn đề tài

Ở Đồ án 1, nhóm đã xây dựng TaskPilot, một ứng dụng web giúp nhóm phần mềm quản lý dự án theo Scrum và Kanban [@da1]. Điểm khác biệt của TaskPilot là trợ lý AI Copilot: người dùng ra lệnh bằng tiếng Việt, trợ lý chọn hàm phù hợp trong hệ thống để tạo task, chuyển trạng thái hoặc gợi ý người nhận việc. Phiên bản đó chứng minh được ý tưởng, nhưng khi tiếp tục mở rộng, nhóm gặp bốn hạn chế.

**Thứ nhất, mã nguồn module AI khó bảo trì.** Gần như toàn bộ luồng xử lý hội thoại nằm trong lớp `AiStreamingService` dài 3.527 dòng, còn các hàm mà AI được gọi nằm trong lớp `TaskPilotAiTools` dài 2.155 dòng. Mỗi thay đổi nhỏ đều đụng vào hai lớp này, nên hai thành viên rất khó làm việc song song và khó viết kiểm thử.

**Thứ hai, trợ lý AI không biết nội dung tài liệu của dự án.** Trợ lý chỉ đọc được dữ liệu có cấu trúc trong cơ sở dữ liệu như task, sprint, bình luận. Khi thành viên hỏi về một yêu cầu nằm trong tài liệu đặc tả, trợ lý không có căn cứ để trả lời, hoặc trả lời theo kiến thức chung của mô hình ngôn ngữ.

**Thứ ba, hệ thống thiếu công cụ cộng tác.** Các thành viên phải dùng ứng dụng khác để nhắn tin, gửi tệp và họp. Vì vậy quyết định trong cuộc họp hoặc trong khung chat không nằm cùng chỗ với công việc, và người vào dự án sau rất khó tra lại.

**Thứ tư, trọng số gợi ý phân công là cố định.** Hệ thống chấm điểm từng thành viên theo mức độ phù hợp kỹ năng, khối lượng công việc và kết quả trước đây. Ba trọng số được đặt sẵn, nên gợi ý không thay đổi dù người quản lý liên tục chọn khác đi. Ví dụ, khi Lan là quản lý dự án và luôn ưu tiên người đúng chuyên môn, hệ thống vẫn tiếp tục gợi ý người đang rảnh nhất.

Bốn hạn chế này là lý do nhóm chọn đề tài “Phát triển hệ thống quản lý dự án thông minh tích hợp AI Agent” cho Đồ án 2.

## Mục đích và mục tiêu

Mục đích của đồ án là phát triển TaskPilot từ một công cụ quản lý công việc có trợ lý AI thành một không gian làm việc thống nhất. Trong không gian đó, nhóm dự án vừa quản lý công việc, vừa trao đổi, họp và tra cứu tài liệu, còn trợ lý AI hiểu được ngữ cảnh của chính dự án.

Từ mục đích trên, nhóm đặt ra tám mục tiêu cụ thể trong {bang:muc-tieu}. Mã mục tiêu được dùng lại ở Chương 5 để đối chiếu kết quả.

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

## Đối tượng và phạm vi

### Đối tượng nghiên cứu

Đồ án nghiên cứu các đối tượng sau:

- Quy trình cộng tác của nhóm phần mềm nhỏ, gồm giao việc, trao đổi, họp và nghiệm thu công việc.
- Kỹ thuật RAG, gồm trích xuất văn bản, chia đoạn, biểu diễn bằng vector và tìm kiếm tương đồng.
- Các giao thức thời gian thực trên trình duyệt, gồm WebSocket, STOMP và WebRTC.
- Cách học trọng số từ lựa chọn của con người khi số mẫu rất ít.
- Cách tổ chức mã nguồn của một ứng dụng Modular Monolith khi số chức năng tăng nhanh.

### Phạm vi thực hiện

Hệ thống hướng tới nhóm phần mềm từ 4 đến 6 người, quản lý dự án theo Scrum hoặc Kanban. Người dùng truy cập bằng trình duyệt; nhóm chưa làm ứng dụng di động riêng.

Báo cáo này tập trung vào phần phát triển mới trong Đồ án 2. Các chức năng đã có từ Đồ án 1, như quản lý dự án, sprint, task, bình luận, thông báo và kỹ năng, chỉ được nhắc lại khi cần để hiểu phần mới. Phần lý thuyết về Scrum, Kanban, LLM, Function Calling, phương pháp AHP, Spring Boot và React đã được trình bày trong báo cáo Đồ án 1 [@da1] nên không lặp lại.

Đồ án không bao gồm việc huấn luyện mô hình ngôn ngữ, không tự vận hành máy chủ video, và chưa hỗ trợ nhiều tổ chức độc lập trên cùng một hệ thống (multi-tenant).

## Phương pháp và kế hoạch thực hiện

Nhóm làm việc theo từng giai đoạn ngắn, mỗi giai đoạn gồm nghiên cứu, thiết kế, hiện thực, kiểm thử và cập nhật tài liệu. Mã nguồn nằm trong hai kho backend và frontend trên GitHub. Ở giai đoạn đầu, một số thay đổi được đưa thẳng vào nhánh chính. Từ tháng 11/2026, nhóm chuyển sang làm trên nhánh riêng và gộp qua pull request sau khi các bước kiểm tra tự động đều đạt.

{bang:ke-hoach} so sánh kế hoạch trong đề cương với thời điểm từng phần thực sự được gộp vào nhánh chính. Các phần lõi về cộng tác và họp trực tuyến có bản đầu tiên sớm hơn kế hoạch, nên nhóm dùng thời gian còn lại để sửa lỗi, tăng độ an toàn và bổ sung kiểm thử.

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

Phần này xem xét các sản phẩm đã giải quyết một phần bài toán của đề tài, để xác định khoảng trống mà TaskPilot có thể tập trung. Trong Đồ án 1, nhóm đã so sánh các chức năng quản lý công việc của Jira, Trello và Asana. Vì vậy ở đây nhóm chỉ xét ba khía cạnh mới của Đồ án 2: AI Agent hiểu dữ liệu dự án, công cụ trao đổi và họp tích hợp, và hỗ trợ phân công công việc.

**Jira của Atlassian** cho phép giao việc trực tiếp cho agent, nhắc tên agent trong bình luận và đưa agent vào quy trình làm việc. Agent lấy ngữ cảnh từ Teamwork Graph, là đồ thị liên kết dữ liệu giữa các công cụ của tổ chức [@jira-ai]. Đây là hệ sinh thái rất mạnh, nhưng tính năng AI cần gói Cloud trả phí, còn trò chuyện và họp diễn ra ở những sản phẩm khác.

**Asana** cung cấp AI Teammates, là các agent có thể tạo task, gán người nhận và tôn trọng quyền truy cập của người dùng; một số thao tác phải được phê duyệt [@asana-ai]. Tính năng AI Meetings ghi lại nội dung cuộc họp trên Zoom, Google Meet hoặc Microsoft Teams rồi đề xuất việc cần làm [@asana-meet]. Như vậy bản thân cuộc họp vẫn nằm ngoài Asana.

**ClickUp** gần với hướng của đề tài nhất vì có cả trò chuyện, gọi video (SyncUps), ghi hình và ghi chú bằng AI [@clickup-sync]. Tính năng AI Assign tự gán người nhận việc dựa trên câu mô tả mà người quản lý viết cho từng thành viên [@clickup-assign]. Người quản lý phải tự viết và tự cập nhật các mô tả này.

**Microsoft Teams** mạnh về trò chuyện và họp. Agent Facilitator ghi chú cuộc họp, tóm tắt quyết định và tạo công việc, nhưng cần giấy phép Microsoft Copilot [@teams-fac]. Phần quản lý dự án theo sprint không phải trọng tâm của Teams.

Từ {bang:san-pham}, nhóm rút ra ba điểm mà đề tài tập trung giải quyết. Một là gợi ý phân công phải giải thích được: người quản lý xem được điểm kỹ năng, tải công việc và kết quả trước đây của từng ứng viên, thay vì chỉ nhận một cái tên. Hai là việc điều chỉnh gợi ý phải dựa trên dữ liệu và kiểm soát được, tức là có kiểm định, phê duyệt và hoàn tác. Ba là trao đổi, họp, tài liệu và công việc nằm chung một nơi, với cùng một cơ chế phân quyền theo dự án.

!bang san-pham | So sánh TaskPilot với các sản phẩm liên quan | 2.4 4.2 4.2 4.7
Sản phẩm | AI Agent trên dữ liệu dự án | Trao đổi và họp | Gợi ý người nhận việc
Jira | Có, dùng Teamwork Graph | Ở sản phẩm khác trong hệ sinh thái | Không thấy tài liệu mô tả cách chấm điểm theo kỹ năng và tải công việc
Asana | Có, AI Teammates | Ghi nội dung họp từ Zoom, Meet, Teams | Agent gán được người nhận, theo hướng dẫn của người dùng
ClickUp | Có, ClickUp Brain | Có sẵn trò chuyện, gọi video, ghi hình | AI Assign, dựa trên câu mô tả từng thành viên
Microsoft Teams | Có, cần giấy phép Copilot | Có sẵn và rất mạnh | Không phải trọng tâm
TaskPilot | Có, 85 hàm AI gọi được và RAG trên tài liệu dự án | Có sẵn trò chuyện, tệp, họp, ghi hình | Chấm điểm công khai theo ba tiêu chí, trọng số học từ quyết định của từng quản lý
!het

Nhóm không đặt mục tiêu cạnh tranh về số lượng tính năng với các sản phẩm thương mại nêu trên. Thông tin so sánh dựa trên tài liệu công khai của nhà cung cấp tại thời điểm viết báo cáo.

## Đóng góp chính của đồ án

Các đóng góp chính của Đồ án 2 gồm:

1. Phân hệ RAG chạy trực tiếp trên PostgreSQL. Hàng đợi nạp tài liệu có thể tiếp tục từ chỗ dừng khi hết hạn ngạch của nhà cung cấp mô hình, và kết quả chỉ được công bố khi toàn bộ tài liệu đã xử lý xong.
2. Cơ chế xác nhận trước khi ghi dữ liệu cho AI Agent. Mô hình ngôn ngữ chỉ được đề xuất thao tác, còn việc thực thi luôn cần người dùng xác nhận qua một yêu cầu riêng, có kiểm tra lại quyền và dữ liệu ngay trước khi chạy.
3. Quy trình học trọng số có kiểm soát từ quyết định của người quản lý, gồm lưu vết, tạo đề xuất, kiểm định trên dữ liệu mới, phê duyệt, kích hoạt và hoàn tác.
4. Không gian cộng tác tích hợp, gồm trò chuyện, tệp, họp và ghi hình, trong đó quyền truy cập được kiểm tra lại cả khi tin nhắn được gửi ra, không chỉ khi người dùng kết nối.
5. Bộ kiểm thử tự động ở nhiều tầng, giúp nhóm thay đổi một hệ thống lớn mà vẫn phát hiện sớm lỗi hồi quy.

## Bố cục báo cáo

Phần còn lại của báo cáo gồm năm chương. Chương 2 trình bày cơ sở lý thuyết của các kỹ thuật mới. Chương 3 phân tích yêu cầu và thiết kế hệ thống. Chương 4 mô tả quá trình xây dựng, giao diện và các khó khăn kỹ thuật. Chương 5 trình bày kết quả kiểm thử và đánh giá theo từng mục tiêu. Chương 6 kết luận và nêu hướng phát triển. Phụ lục gồm phân công công việc, danh sách API, hướng dẫn cài đặt kèm kịch bản demo, và phần khai báo sử dụng công cụ AI.

Các hình không ghi nguồn đều được vẽ hoặc chụp trực tiếp từ hệ thống TaskPilot. Tên người và dữ liệu xuất hiện trong ảnh giao diện là dữ liệu thử nghiệm.
