# Phân tích và thiết kế hệ thống

Chương này chuyển hóa các mục tiêu của Đồ án 2 thành bản thiết kế kỹ thuật cho TaskPilot. Nội dung đi từ phân tích tác nhân và yêu cầu, sang kiến trúc tổng thể, thiết kế chi tiết từng phân hệ (trợ lý AI, RAG, không gian cộng tác, đăng nhập, gợi ý thích ứng, phân tích tiến độ), lược đồ cơ sở dữ liệu và mô hình triển khai kết hợp giám sát.

## Phân tích yêu cầu

### Tác nhân

Mô hình phân quyền của TaskPilot gồm hai lớp độc lập để vừa cô lập dữ liệu từng dự án vừa tránh cấp quyền quá mức cho quản trị viên. Lớp toàn hệ thống gồm người dùng thông thường và quản trị viên. Lớp dự án gồm quản lý (`MANAGER`) và thành viên (`MEMBER`), áp dụng riêng theo từng dự án. Nhờ đó, một người dùng có thể là quản lý ở dự án này nhưng chỉ là thành viên ở dự án khác. Từ hai lớp trên, hệ thống xác định bốn tác nhân chính:

- **Khách:** người dùng chưa đăng nhập vào hệ thống.
- **Thành viên dự án:** tham gia xử lý công việc, trò chuyện, họp trực tuyến và hỏi trợ lý AI trong các dự án được cấp quyền.
- **Quản lý dự án:** có toàn bộ quyền của thành viên, đồng thời quản lý kho tài liệu RAG, phân công và nghiệm thu công việc.
- **Quản trị viên:** quản lý tài khoản, cấu hình thứ tự mô hình AI và duyệt trọng số thích ứng. Vai trò này không tự động cho phép xem nội dung nghiệp vụ của mọi dự án.

### Yêu cầu chức năng

Nhằm bảo đảm khả năng truy vết giữa mục tiêu đề ra và phần kiểm chứng ở Chương 5, {bang:cn} liệt kê 16 yêu cầu chức năng mới của Đồ án 2. Mỗi chức năng được gắn trực tiếp với mã mục tiêu tương ứng tại {bang:muc-tieu}.

!bang cn | Yêu cầu chức năng của Đồ án 2 | 1.4 8.6 3.6 1.9
Mã | Chức năng | Tác nhân | Mục tiêu
CN01 | Hỏi trợ lý AI bằng tiếng Việt, xem câu trả lời hiển thị dần | Thành viên | MT1
CN02 | Xem trước, xác nhận hoặc hủy thao tác ghi dữ liệu do trợ lý AI đề xuất | Thành viên | MT1
CN03 | Tự chuyển sang mô hình AI dự phòng khi mô hình đang dùng gặp lỗi | Hệ thống | MT1
CN04 | Tải lên, theo dõi trạng thái, thử lại và xóa tài liệu dùng cho trợ lý AI | Quản lý | MT2
CN05 | Hỏi trợ lý AI về nội dung tài liệu của dự án | Thành viên | MT2
CN06 | Tải lên, xem, tải về và xóa tệp dùng chung | Thành viên | MT3
CN07 | Trò chuyện trong dự án và trong phòng trò chuyện nhóm | Thành viên | MT3
CN08 | Tạo, lên lịch và tham gia cuộc họp; chia sẻ màn hình; bật phụ đề | Thành viên | MT4
CN09 | Ghi hình cuộc họp | Người chủ trì, quản lý | MT4
CN10 | Xem lại bản ghi, lời thoại và bản tóm tắt cuộc họp do AI tạo | Thành viên | MT4
CN11 | Nhận gợi ý người nhận việc kèm điểm thành phần, rồi chấp nhận, đổi người hoặc từ chối | Quản lý | MT5
CN12 | Nộp, rút lại, nghiệm thu, trả lại và mở lại công việc | Thành viên, quản lý | MT5
CN13 | Tạo đề xuất trọng số, kiểm định, phê duyệt, kích hoạt và hoàn tác | Quản trị viên | MT5
CN14 | Đăng nhập và liên kết tài khoản Google, GitHub | Khách, thành viên | MT6
CN15 | Xem biểu đồ Burndown, Velocity và Workload | Thành viên | MT7
CN16 | Theo dõi chỉ số, log và trace của hệ thống | Nhóm vận hành | MT8
!het

### Sơ đồ use case

{hinh:usecase} mô hình hóa toàn bộ các chức năng trên theo bốn tác nhân. Mũi tên rỗng từ Quản lý dự án về Thành viên dự án biểu thị quan hệ kế thừa, nghĩa là quản lý thực hiện được mọi thao tác của thành viên.

!hinh usecase | diagrams/out/ch3_usecase.png | Sơ đồ use case các chức năng của Đồ án 2 | 15.5

### Đặc tả các use case chính

Phần này đặc tả sáu use case cốt lõi thể hiện rõ nhất các cơ chế bảo mật, đồng bộ và kiểm soát dữ liệu mới của Đồ án 2. Các chức năng xem hoặc cập nhật thông thường không đặc tả lại chi tiết.

!bang uc1 | Đặc tả use case Hỏi trợ lý AI về tài liệu dự án | 3.2 12.3
Mục | Nội dung
Tác nhân | Thành viên dự án
Điều kiện trước | Dự án có ít nhất một tài liệu ở trạng thái `READY`
Luồng chính | 1. Thành viên dự án đặt câu hỏi liên quan đến nội dung tài liệu.<br>2. Trợ lý AI gọi hàm tìm kiếm tài liệu kèm mã dự án và câu truy vấn.<br>3. Hệ thống xác thực quyền thành viên hiện hành, sau đó tìm kiếm các đoạn văn bản gần nghĩa nhất.<br>4. Trợ lý tổng hợp câu trả lời dựa trên các đoạn thu được và dẫn tên tài liệu nguồn.
Luồng thay thế | 3a. Người dùng không còn là thành viên dự án: hệ thống từ chối truy cập ngay, không tạo vector cho câu hỏi.<br>3b. Không tìm thấy đoạn đủ độ tương đồng: trợ lý thông báo không có căn cứ trong tài liệu.
Kết quả | Người dùng nhận câu trả lời kèm định danh tài liệu nguồn để kiểm chứng
!het

!bang uc2 | Đặc tả use case Xác nhận thao tác do AI đề xuất | 3.2 12.3
Mục | Nội dung
Tác nhân | Thành viên dự án có quyền thực hiện thao tác tương ứng
Điều kiện trước | Người dùng đang tương tác trong một phiên hội thoại với trợ lý AI
Luồng chính | 1. Người dùng đưa ra yêu cầu thay đổi hoặc xóa dữ liệu (chẳng hạn xóa một công việc).<br>2. Trợ lý đề xuất lời gọi hàm; hệ thống chưa thực thi mà trả về thẻ xem trước chứa toàn bộ tham số.<br>3. Người dùng chọn Xác nhận trên thẻ thao tác.<br>4. Hệ thống tái kiểm tra chủ sở hữu, thời hạn hiệu lực, quyền hạn và phiên bản dữ liệu rồi mới thực thi.
Luồng thay thế | 3a. Người dùng chọn Hủy: đề xuất bị loại bỏ.<br>4a. Quá 10 phút kể từ lúc đề xuất: thao tác hết hạn, buộc người dùng yêu cầu lại.<br>4b. Dữ liệu đã bị người khác chỉnh sửa hoặc quyền hạn đã thay đổi: hệ thống từ chối và yêu cầu xem trước mới.
Kết quả | Dữ liệu chỉ biến đổi đúng với nội dung đã được người dùng phê duyệt
!het

!bang uc3 | Đặc tả use case Họp trực tuyến và ghi hình | 3.2 12.3
Mục | Nội dung
Tác nhân | Thành viên dự án; người chủ trì hoặc quản lý dự án khi ghi hình
Điều kiện trước | Dự án đang hoạt động; trình duyệt đã cấp quyền micro và camera
Luồng chính | 1. Quản lý dự án khởi tạo cuộc họp tức thời hoặc theo lịch.<br>2. Các thành viên tham gia; hệ thống cấp token vào phòng có hiệu lực 5 phút.<br>3. Người chủ trì kích hoạt ghi hình để máy chủ LiveKit kết xuất toàn bộ bố cục phòng họp.<br>4. Khi cuộc họp kết thúc và tệp xử lý xong, bản ghi xuất hiện trong lịch sử cuộc họp.
Luồng thay thế | 2a. Tài khoản không thuộc dự án: hệ thống từ chối cấp token.<br>3a. Dịch vụ ghi hình máy chủ gặp lỗi: trình duyệt người chủ trì kích hoạt cơ chế ghi dự phòng.<br>4a. Webhook từ LiveKit thất lạc: tác vụ nền chủ động truy vấn lại trạng thái sau tối đa 120 giây.
Kết quả | Bản ghi video, lời thoại và danh sách người tham gia được gắn liền với cuộc họp
!het

!bang uc4 | Đặc tả use case Chọn người nhận việc theo gợi ý | 3.2 12.3
Mục | Nội dung
Tác nhân | Quản lý dự án
Điều kiện trước | Công việc chưa hoàn thành; dự án có các thành viên sẵn sàng nhận việc
Luồng chính | 1. Quản lý dự án mở công việc và yêu cầu danh sách gợi ý phân công.<br>2. Hệ thống chấm điểm từng ứng viên, lưu ảnh chụp bảng điểm và hiển thị thứ hạng.<br>3. Quản lý chấp nhận ứng viên đứng đầu hoặc chủ động chọn một ứng viên khác.<br>4. Hệ thống gán người thực hiện đồng thời lưu vết quyết định trong cùng một giao dịch.
Luồng thay thế | 3a. Quản lý từ chối toàn bộ gợi ý: hệ thống ghi nhận phản hồi nhưng không gán người nhận.<br>4a. Trạng thái công việc đã đổi kể từ lúc xem gợi ý: hệ thống báo xung đột và yêu cầu lấy bảng gợi ý mới.
Kết quả | Công việc được phân công và quyết định trở thành dữ liệu đầu vào cho quá trình học trọng số
!het

!bang uc5 | Đặc tả use case Duyệt trọng số thích ứng | 3.2 12.3
Mục | Nội dung
Tác nhân | Quản trị viên
Điều kiện trước | Một cặp dự án – quản lý có ít nhất 20 quyết định hợp lệ để học và 5 quyết định hợp lệ mới hơn để kiểm định
Luồng chính | 1. Quản trị viên chọn dự án, quản lý dự án và mốc thời gian phân tách.<br>2. Hệ thống tối ưu trọng số trên tập dữ liệu trước mốc thời gian.<br>3. Hệ thống kiểm định trọng số ứng viên so với trọng số gốc trên tập dữ liệu sau mốc.<br>4. Khi chỉ số đạt yêu cầu, quản trị viên phê duyệt và sau đó kích hoạt đề xuất.
Luồng thay thế | 3a. Đề xuất không vượt qua kiểm định: đề xuất kết thúc và hệ thống giữ nguyên trọng số gốc.<br>4a. Phát hiện sai lệch sau khi kích hoạt: quản trị viên hoàn tác kèm lý do bắt buộc.
Kết quả | Chỉ bảng gợi ý của đúng quản lý dự án đó trong phạm vi dự án đó được cập nhật trọng số
!het

!bang uc6 | Đặc tả use case Đăng nhập bằng Google hoặc GitHub | 3.2 12.3
Mục | Nội dung
Tác nhân | Khách
Điều kiện trước | Tài khoản Google hoặc GitHub sở hữu địa chỉ email đã xác minh
Luồng chính | 1. Người dùng chọn đăng nhập bằng Google hoặc GitHub và cấp quyền trên trang nhà cung cấp.<br>2. Hệ thống đối chiếu tham số bảo vệ phiên, trích xuất danh tính và email đã xác minh.<br>3. Nếu email chưa tồn tại, hệ thống tạo tài khoản mới; nếu danh tính đã liên kết, hệ thống mở tài khoản tương ứng.<br>4. Người dùng được chuyển hướng vào không gian làm việc chính.
Luồng thay thế | 2a. Email chưa xác minh: hệ thống từ chối đăng nhập.<br>3a. Email trùng với tài khoản mật khẩu đã tồn tại: hệ thống không tự gộp, yêu cầu đăng nhập bằng mật khẩu rồi chủ động liên kết trong trang Hồ sơ.
Kết quả | Người dùng sở hữu phiên làm việc JWT thống nhất với luồng đăng nhập mật khẩu
!het

### Yêu cầu phi chức năng

Ngoài nghiệp vụ, thiết kế phải thỏa mãn năm nhóm yêu cầu chất lượng cốt lõi trong {bang:pcn}. Cột cuối chỉ rõ giải pháp kiến trúc được chọn để đáp ứng từng ràng buộc.

!bang pcn | Yêu cầu phi chức năng và hướng giải quyết | 2.6 5.6 7.3
Nhóm | Yêu cầu | Hướng giải quyết
Bảo mật | Người dùng chỉ thấy dữ liệu của dự án mình tham gia, kể cả khi đi qua trợ lý AI | Kiểm tra quyền ở máy chủ cho từng yêu cầu, từng lần AI gọi hàm và từng tin nhắn gửi ra
Toàn vẹn dữ liệu | Không có kết quả dở dang khi một bước bị lỗi giữa chừng | Công bố kết quả trong một giao dịch, có khóa phiên bản và cơ chế bù trừ khi lưu tệp
Chịu lỗi | Một dịch vụ bên ngoài ngừng hoạt động không làm dừng cả hệ thống | Chuỗi mô hình dự phòng, hàng đợi có thử lại, ghi hình dự phòng trên trình duyệt
Dễ bảo trì | Hai thành viên làm việc song song mà ít xung đột | Các module chỉ giao tiếp qua giao diện chung, mỗi lớp có một trách nhiệm
Chi phí | Chạy được trong gói miễn phí của các nhà cung cấp | Một bản ứng dụng duy nhất, giới hạn hạn ngạch ngay trong ứng dụng
!het

## Kiến trúc tổng thể

### Bối cảnh hệ thống

Ở cấp độ hệ thống, TaskPilot tích hợp nhiều dịch vụ đám mây bên ngoài nhưng vẫn phải bảo vệ tuyệt đối khóa truy cập và tránh làm tăng độ trễ truyền thông đa phương tiện. {hinh:context} mô tả ranh giới tương tác giữa người dùng, trình duyệt React và các dịch vụ phụ thuộc. Trình duyệt giao tiếp với backend Spring Boot qua ba kênh chuyên biệt: REST cho thao tác thông thường, SSE cho luồng sinh câu trả lời AI và WebSocket cho tin nhắn thời gian thực.

Riêng lưu lượng âm thanh và hình ảnh cuộc họp đi trực tiếp từ trình duyệt tới LiveKit Cloud, vì đi vòng qua backend chỉ làm tăng độ trễ mà không mang lại lợi ích. Mọi khóa bí mật dịch vụ đều giữ ở phía máy chủ. Khi trình duyệt cần kết nối LiveKit, backend chỉ cấp token ngắn hạn giới hạn đúng một phòng họp và một người dùng.

!hinh context | diagrams/out/ch3_context.png | Bối cảnh hệ thống TaskPilot và các dịch vụ bên ngoài | 13.6

### Các module và ranh giới

Với nhóm phát triển hai người và hạ tầng một máy chủ nhỏ, chi phí vận hành microservices sẽ lớn hơn lợi ích đạt được. Vì vậy, backend duy trì kiến trúc Modular Monolith từ Đồ án 1: tách bạch rõ theo miền nghiệp vụ nhưng đóng gói và chạy trong một tiến trình duy nhất. {hinh:modules} trình bày sáu module Maven cùng chiều phụ thuộc bắt buộc.

!hinh modules | diagrams/out/ch3_modules.png | Sáu module của backend và chiều phụ thuộc | 13.6

Ba module nghiệp vụ `users`, `projects` và `ai` không phụ thuộc trực tiếp vào nhau. Khi cần trao đổi dữ liệu, chúng gọi qua các giao diện trừu tượng (port) đặt tại module `contracts`, hiện gồm 35 giao diện. Ví dụ, để chấm điểm ứng viên, module `ai` gọi `TaskPerformanceReadPort`, còn lớp hiện thực nằm trong `projects` là nơi quản lý bảng công việc. Nhờ ranh giới này, việc sửa cấu trúc bảng công việc không làm ảnh hưởng mã nguồn của `ai`.

Đối với tác vụ không đòi hỏi phản hồi tức thì, các module liên lạc qua sự kiện bất đồng bộ. Chẳng hạn, khi quản lý xóa một thành viên khỏi dự án, `projects` phát sự kiện thu hồi quyền truy cập để tầng WebSocket nhận biết và đóng ngay mọi kênh đang mở của tài khoản đó.

## Thiết kế trợ lý AI

### Tách module AI

Mục tiêu của đợt tái cấu trúc là phân tách rõ trách nhiệm nội bộ mà không làm thay đổi cách các phần khác gọi vào module AI. Nhờ giữ nguyên hợp đồng giao tiếp ngoài, bộ điều khiển HTTP và giao diện người dùng không phải sửa đổi. {hinh:ai-ba} so sánh cấu trúc phụ thuộc trước và sau khi tách.

!hinh ai-ba | diagrams/out/ch3_ai_before_after.png | Cấu trúc module AI trước và sau khi tách | 13.2

Trước khi tách, `AiStreamingService` tự đảm nhiệm mọi công đoạn từ nhận câu hỏi, chọn mô hình, lọc hàm, chạy công cụ đến đẩy kết quả và lưu lịch sử. Trong thiết kế mới, lớp này chỉ còn tiếp nhận yêu cầu rồi điều phối xuống các thành phần phía sau. Tương tự, `TaskPilotAiTools` giữ nguyên chữ ký các hàm mà mô hình được gọi, nhưng chuyển phần xử lý nghiệp vụ sang 12 lớp chuyên trách theo từng miền như công việc, sprint, cuộc họp và tài liệu.

{bang:mau} chỉ rõ vị trí và mức độ vận dụng bốn mẫu thiết kế ở Chương 2. Hai mẫu cuối chỉ áp dụng theo ý tưởng, bởi việc dựng đầy đủ các lớp trung gian theo giáo trình sẽ kéo dài mã nguồn mà không giải quyết thêm vấn đề thực tiễn nào.

!bang mau | Các mẫu thiết kế trong module AI và mức độ áp dụng | 3.4 7.6 4.5
Mẫu | Áp dụng ở đâu | Mức độ
Facade | `AiStreamingService` che luồng xử lý hội thoại; `TaskPilotAiTools` che 12 lớp hàm theo miền | Đầy đủ
Ports and Adapters | Module `ai` truy cập dữ liệu dự án và người dùng qua giao diện trong `contracts` | Đầy đủ
Command | `PendingAiActionService` lưu thao tác chờ xác nhận gồm tham số, hàm thực thi, hàm hủy và trạng thái | Theo ý tưởng, không có giao diện `Command` riêng
Chain of Responsibility | `CandidateChainBuilder` tạo danh sách mô hình, bộ xử lý thử lần lượt đến khi có mô hình trả lời | Theo ý tưởng, là vòng lặp trên danh sách
!het

### Một lượt hội thoại

Thiết kế luồng xử lý một câu hỏi phải giải quyết đồng thời ba bài toán: chống gửi trùng do mạng chập chờn, kiểm soát độ dài lời nhắc và chặn mô hình lặp vô hạn. {hinh:ai-turn} mô tả trình tự từ lúc tiếp nhận yêu cầu đến khi trả xong kết quả, với ba cơ chế bảo vệ nổi bật:

- **Chống xử lý trùng.** Trình duyệt gắn mã `clientMessageId` cho từng câu hỏi. Nếu mạng lỗi làm trình duyệt gửi lại, backend nhận diện mã đã ghi nhận và tránh gọi mô hình lần thứ hai.
- **Thu hẹp tập công cụ.** Hệ thống hiện cung cấp 85 hàm công cụ. Đưa toàn bộ mô tả vào mọi lời nhắc sẽ làm ngữ cảnh rất dài và tăng xác suất chọn sai. Vì vậy, bộ chọn lọc chấm điểm hàm theo phạm vi, từ khóa và ý định câu hỏi để chỉ gửi 12 hàm phù hợp nhất (mở rộng tối đa 15). Nếu câu hỏi không mang ý định sửa dữ liệu, toàn bộ hàm ghi đều bị loại.
- **Giới hạn tài nguyên thực thi.** Một lượt hỏi chạy tối đa 4 vòng gọi hàm trong giới hạn 60 giây, đồng thời cấm gọi lặp cùng một hàm quá 3 lần liên tiếp để cắt đứt vòng lặp vô hạn.

!hinh ai-turn | diagrams/out/ch3_ai_turn.png | Trình tự xử lý một lượt hội thoại với trợ lý AI | 14.2

### Xác nhận trước khi ghi dữ liệu

Mô hình ngôn ngữ vẫn có thể diễn giải sai ý định người dùng hoặc bị dẫn dắt bởi chỉ dẫn độc hại ẩn trong tài liệu và bình luận. Do đó, nhóm kiểm soát rủi ro bằng mã nguồn thay vì chỉ dựa vào lời nhắc: mô hình chỉ được phép đề xuất thao tác ghi, còn quyền thực thi thuộc hoàn toàn về người dùng ({hinh:confirm}).

!hinh confirm | diagrams/out/ch3_confirm.png | Trình tự xác nhận một thao tác ghi do AI đề xuất | 15.4

Khi mô hình đề xuất thao tác ghi (chẳng hạn xóa một công việc), hệ thống đóng băng toàn bộ tham số và tính mã băm SHA-256 trên tên hàm, tham số, người dùng, phiên và phiên bản dữ liệu. Thẻ xác nhận trên giao diện mang theo mã băm này. Khi người dùng bấm Xác nhận, trình duyệt gửi yêu cầu HTTP độc lập mà không đi qua mô hình. Backend chỉ thực thi khi thỏa đủ bốn điều kiện: đúng người yêu cầu, chưa quá 10 phút, nội dung băm khớp bản đã xem trước, và quyền cùng phiên bản dữ liệu vẫn nguyên vẹn. Nếu chính mô hình tự gọi hàm xác nhận, hệ thống lập tức từ chối với mã 403. Kho thao tác chờ nằm trong bộ nhớ ứng dụng nên sẽ mất nếu backend khởi động lại. Nhóm chấp nhận sự đánh đổi này vì hậu quả chỉ là người dùng phải yêu cầu lại, còn dữ liệu nghiệp vụ không bị ảnh hưởng.

### Chuyển sang mô hình dự phòng

Khi vận hành trên gói miễn phí của nhiều nhà cung cấp, tình huống chạm hạn ngạch diễn ra thường xuyên. Hệ thống giải quyết bằng một chuỗi mô hình theo thứ tự ưu tiên: đầu tiên là `gpt-oss-120b` trên Groq, kế tiếp là các mô hình Gemini của Google và cuối cùng là mô hình dự phòng trên OpenRouter. Quản trị viên có thể đổi lại thứ tự này ngay trên trang cấu hình.

Mỗi lỗi trả về được phân loại nguyên nhân trước khi quyết định bước tiếp theo. Với lỗi tạm thời hoặc sau 20 giây chưa nhận phản hồi đầu tiên, hệ thống thử lại chính mô hình đó bằng một khóa API khác. Khi hết hạn ngạch hoặc bị từ chối yêu cầu, luồng xử lý chuyển sang mô hình kế tiếp. Trường hợp nhiều mô hình dùng chung hạn ngạch từ cùng nhà cung cấp, cả nhóm đó được bỏ qua đồng loạt để tránh chờ vô ích. Khi cạn 60 giây, hết mô hình khả dụng hoặc người dùng đóng trang, lượt hỏi dừng ngay để tiết kiệm hạn ngạch.

## Thiết kế phân hệ RAG

### Nạp tài liệu

Yêu cầu khắt khe nhất của khâu nạp tài liệu là không được mất công sức đã thực hiện nếu hạn ngạch chạm trần giữa chừng. Một tệp đặc tả dài có thể sinh hàng nghìn đoạn, trong khi hạn mức tạo vector bị giới hạn chặt theo từng phút. {hinh:rag-ingest} tách quá trình xử lý thành luồng bất đồng bộ qua bảng tạm.

Khi quản lý tải tài liệu lên, hệ thống lưu tệp gốc, ghi một dòng trạng thái `QUEUED` rồi trả lời ngay để người dùng không phải chờ. Tiến trình nền định kỳ 3 giây nhận một tài liệu, trích xuất văn bản bằng Apache Tika và chia thành các đoạn 700 ký tự, chồng lấn 100 ký tự. Toàn bộ đoạn được ghi vào bảng tạm `document_chunk_staging` với vector rỗng, sau đó tiến trình sinh vector dần theo lô tối đa 20 đoạn.

Trước lúc gửi đi tạo vector, hệ thống ghép tên tài liệu gốc vào đầu mỗi đoạn văn bản. Cách làm này giúp hai đoạn có câu chữ tương tự nhưng thuộc hai nguồn khác nhau vẫn phân biệt rõ ràng, ví dụ quy định cũ trong đặc tả và quyết định mới trong biên bản họp. Phần tiêu đề ghép thêm chỉ phục vụ sinh vector, còn nội dung lưu trong cơ sở dữ liệu vẫn giữ nguyên gốc.

!hinh rag-ingest | diagrams/out/ch3_rag_ingest.png | Luồng nạp tài liệu vào phân hệ RAG | 13

Nếu ứng dụng khởi động lại hoặc hết hạn ngạch, lần chạy sau chỉ xử lý phần đoạn còn trống vector. Khi toàn bộ đoạn đã có vector, hệ thống mới chuyển dữ liệu sang bảng chính trong một giao dịch duy nhất. Nhờ vậy, trợ lý AI không bao giờ truy xuất phải tài liệu đang nạp dở dang.

### Hàng đợi trên PostgreSQL

Nhằm đơn giản hóa hạ tầng mà không cần triển khai thêm message broker như RabbitMQ, bảng `documents` kiêm nhiệm luôn vai trò hàng đợi công việc. {hinh:rag-states} mô tả vòng đời trạng thái của một tài liệu trong hàng đợi này.

!hinh rag-states | diagrams/out/ch3_rag_states.png | Vòng đời của một tài liệu trong hàng đợi nạp | 15.5

Hai cơ chế bảo đảm an toàn khi xử lý đồng thời. Thứ nhất, mệnh đề `FOR UPDATE SKIP LOCKED` cho phép tiến trình bỏ qua các dòng đang bị khóa bởi luồng khác mà không phải chờ [@pg-lock]. Thứ hai, mỗi lượt nhận việc có thời hạn giữ chỗ (lease) 10 phút và làm tăng giá trị `processing_version`. Khi ứng dụng dừng đột ngột, tài liệu sẽ được thu hồi sau 10 phút. Nếu tiến trình cũ phục hồi muộn, số phiên bản lạc hậu sẽ chặn nó ghi đè kết quả mới.

Ngoài ra, tình huống hết hạn ngạch được tách biệt khỏi lỗi xử lý thật. Hệ thống chỉ hẹn thời điểm thử lại và giữ nguyên bộ đếm thất bại. Nếu không phân biệt hai trường hợp này, một tài liệu dài sẽ bị đánh dấu hỏng chỉ vì phải chờ nhiều lượt; sự cố thực tế tương ứng được kể lại tại Chương 4.

### Truy xuất

Khi người dùng hỏi về nội dung tài liệu, hệ thống áp dụng quy trình truy xuất kết hợp kiểm soát quyền và đa dạng hóa nguồn như tại {hinh:rag-query}.

!hinh rag-query | diagrams/out/ch3_rag_query.png | Trình tự truy xuất tài liệu khi trợ lý AI trả lời | 15.4

Quyền thành viên được kiểm tra trước bước tạo vector để ngăn người ngoài dự án làm hao hụt hạn ngạch. Bản thân câu hỏi được gắn thêm mô tả nhiệm vụ theo khuyến nghị của Google đối với mô hình `gemini-embedding-2` [@gemini-emb]. Câu truy vấn chỉ tìm trong phạm vi `project_id` tương ứng, lấy 20 đoạn gần nhất và loại bỏ các đoạn có độ tương đồng dưới 0,40. Để tránh câu trả lời chỉ bám vào một tài liệu đơn lẻ, bộ chọn lọc giữ tối đa 2 đoạn mỗi tài liệu rồi mới lấy bù cho đủ 6 đoạn. Lưu lượng tạo vector cho câu hỏi cũng được ưu tiên tách riêng khỏi luồng nạp tài liệu nhằm duy trì trải nghiệm phản hồi nhanh.

## Thiết kế không gian cộng tác

### Trò chuyện thời gian thực

Hệ thống cung cấp hai không gian trao đổi: kênh chung của từng dự án và các phòng trò chuyện nhóm do người dùng tự tạo. Cả hai dùng chung hạ tầng WebSocket và cơ chế kiểm soát quyền trong {hinh:chat}.

!hinh chat | diagrams/out/ch3_chat_seq.png | Trình tự gửi và nhận tin nhắn, kèm các bước kiểm tra quyền | 15.4

Điểm nhấn bảo mật là quyền truy cập được xác thực ở ba mốc: khi mở kết nối, khi đăng ký kênh và ngay trước lúc từng tin nhắn được phát ra. Mốc thứ ba xử lý tình huống thu hồi quyền giữa phiên. Giả sử thành viên A đang mở khung chat thì bị quản lý loại khỏi dự án. Nếu chỉ kiểm tra lúc đăng ký ban đầu, thành viên A vẫn tiếp tục nhận được tin mới. Nhờ kiểm tra lại ở chiều gửi ra, hệ thống đóng kết nối của thành viên A trước khi phát tin, còn các thành viên hợp lệ khác vẫn nhận bình thường.

Tin nhắn chỉ được đẩy lên kênh sau khi giao dịch ghi vào cơ sở dữ liệu thành công. Khi trình duyệt mất mạng rồi kết nối lại, nó gửi kèm mã tin cuối cùng đã nhận để tải bù phần bị lỡ qua REST thay vì nạp lại toàn bộ lịch sử.

### Lưu trữ tệp

Vì kho tệp đối tượng và cơ sở dữ liệu là hai hệ thống tách biệt, chúng không thể tham gia chung một giao dịch ACID. Nếu tệp đã tải lên thành công nhưng bước ghi cơ sở dữ liệu gặp lỗi, tệp đó sẽ tồn tại vĩnh viễn không được tham chiếu. Hệ thống ngăn ngừa bằng cơ chế ghi nhận trước hai bước: lưu một dòng “dự định tải lên” trước khi truyền tệp, rồi mới xác nhận sau khi hoàn tất. Một công việc nền căn cứ vào các bản ghi chưa xác nhận để dọn sạch tệp thừa.

Về phân bổ hạ tầng, tệp thông thường được lưu tại Supabase Storage, còn video và bản ghi cuộc họp ưu tiên Google Drive do dung lượng lớn. Khi nơi lưu chính gặp sự cố, hệ thống tự chuyển sang kho còn lại. Mọi lượt tải đều đi qua backend để kiểm soát quyền thành viên. Riêng video hỗ trợ yêu cầu khoảng byte theo chuẩn HTTP Range [@rfc9110], cho phép trình duyệt tua nhanh mà không cần tải trọn tệp.

### Họp trực tuyến và ghi hình

{hinh:meeting} mô tả toàn bộ quy trình tham gia phòng họp, ghi hình phía máy chủ và xem lại bản ghi.

Khi người dùng bấm bắt đầu ghi hình, backend khóa độc quyền trạng thái ghi trong một giao dịch ngắn trước khi gọi LiveKit. Cách làm này tránh tạo trùng hai phiên ghi nếu nhiều người có quyền bấm cùng lúc. LiveKit kết xuất toàn bộ bố cục phòng họp thành tệp MP4 1080p lưu tại Backblaze B2, rồi thông báo qua webhook có chữ ký số. Backend xác minh cả chữ ký lẫn mã băm nội dung trước khi tin cậy dữ liệu.

Do webhook không bảo đảm đến nơi tuyệt đối, tác vụ nền chủ động hỏi lại LiveKit về các bản ghi đang chờ ngay khi khởi động và lặp lại mỗi 120 giây. {hinh:storage} trình bày vòng đời lưu trữ: bản ghi mới đặt trên Backblaze B2, sau 3 ngày được chuyển sang Google Drive riêng của hệ thống để tiết kiệm dung lượng. Bản gốc chỉ bị xóa sau khi xác nhận dung lượng và mã kiểm tra MD5 hoàn toàn trùng khớp.

!hinh meeting | diagrams/out/ch3_meeting_seq.png | Trình tự tham gia cuộc họp, ghi hình và xem lại | 12.6

!hinh storage | diagrams/out/ch3_recording_storage.png | Vòng đời của tệp ghi hình cuộc họp | 15.5

## Thiết kế đăng nhập và quản lý phiên

{hinh:oauth} trình bày luồng đăng nhập bằng Google. Quy trình đối với GitHub hoàn toàn tương tự, chỉ khác ở giao diện API truy xuất hồ sơ và danh sách email đã xác minh.

!hinh oauth | diagrams/out/ch3_oauth_seq.png | Trình tự đăng nhập bằng tài khoản Google | 12.4

Thiết kế này tích hợp ba lớp bảo vệ chính. Thứ nhất, cơ sở dữ liệu chỉ lưu mã băm của `state` và `nonce` với thời hạn 300 giây, dùng một lần duy nhất, ngăn kẻ đọc lén dữ liệu giả mạo phản hồi. Thứ hai, PKCE được bật theo mặc định của Spring Security 7 [@spring-oauth] và bảo toàn xuyên suốt quá trình lưu yêu cầu. Thứ ba, token không bao giờ xuất hiện trên thanh địa chỉ sau chuyển hướng; trình duyệt chỉ nhận mã trao đổi dùng một lần hạn 60 giây để đổi token qua yêu cầu riêng.

Hệ thống tuyệt đối không tự động gộp tài khoản khi trùng địa chỉ email nhằm ngăn kẻ chiếm giữ email bên thứ ba xâm nhập tài khoản TaskPilot có sẵn. Người dùng buộc phải đăng nhập bằng mật khẩu hiện tại trước rồi mới chủ động liên kết thêm Google hoặc GitHub.

Sau khi hoàn tất xác thực, mọi phương thức đăng nhập dùng chung cơ chế quản lý phiên JWT. Access token có thời hạn 15 phút, còn refresh token hạn 7 ngày và xoay vòng sau mỗi lượt dùng. Mỗi tài khoản gắn một số `token_version`; khi đổi mật khẩu, thay đổi vai trò hoặc bị khóa, số này tăng lên làm mọi token cũ mất hiệu lực ngay lập tức.

## Thiết kế gợi ý phân công thích ứng

### Chấm điểm ứng viên

Điểm của từng ứng viên được tính theo {ct:score} với ba thành phần chuẩn hóa về đoạn [0, 1]:

- **Phù hợp kỹ năng:** tính bằng 0,6 lần tỉ lệ kỹ năng đáp ứng cộng 0,4 lần mức thành thạo trung bình trên thang 5. Nếu công việc không khai báo kỹ năng, mọi ứng viên cùng nhận giá trị trung tính 0,5.
- **Tải công việc:** tính theo hàm *n* / (*n* + 5), với *n* là số công việc chưa hoàn thành trong dự án. Cách tính này giúp chênh lệch giữa 0 và 3 công việc rõ rệt hơn giữa 20 và 23 công việc.
- **Kết quả trước đây:** trung bình điểm nghiệm thu tối đa 20 công việc gần nhất, được kéo về mức trung tính 0,5 khi ít dữ liệu. Nhờ vậy, thành viên mới đạt một điểm 5 sao không lập tức vượt qua người đã làm ổn định 15 công việc.

Bộ trọng số gốc AHP kế thừa từ Đồ án 1 là 0,23 cho kỹ năng, 0,65 cho tải công việc và 0,12 cho kết quả trước đây. Mỗi khi quản lý xin gợi ý, hệ thống lưu lại ảnh chụp (snapshot) bảng điểm tại thời điểm đó. Vì khối lượng việc và điểm nghiệm thu biến động hằng ngày, việc lưu ảnh chụp bảo đảm thuật toán học trên đúng thông tin mà người quản lý đã nhìn thấy khi ra quyết định.

### Đưa bài toán về một tham số

Ba trọng số có tổng bằng 1 tạo ra hai tham số tự do về lý thuyết. Tuy nhiên, do đa số thành viên chưa có đủ lịch sử nghiệm thu để tiêu chí thứ ba phân biệt rõ, nhóm giữ cố định trọng số kết quả trước đây ở mức 0,12. Phần 0,88 còn lại được chia giữa kỹ năng và tải công việc theo một tham số *α* ∈ [0, 1]:

!congthuc alpha

Khi *α* = 0, hệ thống chỉ xét độ rảnh rỗi; khi *α* = 1, hệ thống chỉ xét năng lực chuyên môn. Trọng số gốc tương ứng *α* ≈ 0,261. Thuật toán khảo sát 21 giá trị cách đều từ 0 đến 1 cộng thêm giá trị gốc (tổng 22 điểm), bảo đảm kết quả học không bao giờ tệ hơn cấu hình gốc trên tập học.

Ví dụ sau minh họa vai trò của *α*. Giả sử quản lý cần phân công một công việc Java giữa hai ứng viên chưa có điểm nghiệm thu: ứng viên A thành thạo mức 5/5 nhưng đang giữ 3 công việc, còn ứng viên B biết mức 2/5 nhưng đang rảnh. Với trọng số gốc, B đạt 0,235 điểm so với 0,046 của A nên hệ thống gợi ý B. Nếu quản lý thường xuyên ưu tiên chuyên môn và *α* học được tăng lên 0,65, điểm đảo chiều thành 0,517 cho A và 0,495 cho B, đưa A lên dẫn đầu.

### Quy trình học và kiểm định

{hinh:adaptive} khái quát ba giai đoạn của quy trình học trọng số. Một quyết định chỉ được tính là mẫu học hợp lệ khi thỏa đồng thời bốn điều kiện: công việc có khai báo kỹ năng, có ít nhất hai ứng viên, quản lý chấp nhận hoặc đổi người trực tiếp trên bảng gợi ý, và công việc đã được một quản lý khác người thực hiện nghiệm thu. Dữ liệu luôn tách riêng theo từng cặp dự án – quản lý dự án (`scope`) để không pha trộn các phong cách điều hành khác nhau.

!hinh adaptive | diagrams/out/ch3_adaptive_flow.png | Quy trình học trọng số từ quyết định của người quản lý | 14.6

Khi chọn giá trị *α*, hệ thống so sánh lần lượt theo bốn tiêu chí: số lần xếp đúng người đứng đầu (Top-1) cao nhất, chỉ số MRR lớn hơn, khoảng cách tới trọng số gốc gần hơn và cuối cùng là *α* nhỏ hơn. Hai tiêu chí cuối bảo đảm thuật toán tất định và không trôi xa cấu hình gốc khi thiếu lý do xác đáng. Kết quả tìm được còn phải qua bước kiểm định trên các quyết định mới hơn theo thời gian (temporal holdout): phải đoán đúng nhiều hơn trọng số gốc ít nhất một công việc và không được làm giảm MRR.

### Vòng đời của một đề xuất

{hinh:adaptive-st} thể hiện máy trạng thái của một đề xuất trọng số. Hai bước phê duyệt và kích hoạt được tách rời để quản trị viên rà soát kết quả trước khi thay đổi ảnh hưởng đến người dùng.

!hinh adaptive-st | diagrams/out/ch3_adaptive_states.png | Các trạng thái của một đề xuất trọng số | 8.2

Khi một công việc từng đóng góp mẫu học bị mở lại, điểm nghiệm thu cũ không còn hợp lệ. Hệ thống lập tức hủy hiệu lực mọi đề xuất phụ thuộc và quay về trọng số gốc. Quản trị viên cũng có quyền chủ động hoàn tác về trọng số gốc hoặc một đề xuất cũ hơn; mọi lần hoàn tác đều bắt buộc ghi lý do và được lưu vết đầy đủ.

## Thiết kế trang phân tích

Trang phân tích giải đáp ba câu hỏi tiến độ quen thuộc trong Scrum: sprint có kịp tiến độ không, nhóm hoàn thành bao nhiêu mỗi sprint và ai đang quá tải. {bang:chi-so} định nghĩa rõ cách tính nhằm tránh hiểu nhầm khi đọc biểu đồ.

!bang chi-so | Cách tính ba chỉ số trên trang phân tích | 2.4 7.6 5.5
Chỉ số | Cách tính | Nguồn dữ liệu
Burndown | Số công việc trong sprint trừ số công việc đã được nghiệm thu, tính cho từng ngày, tối đa 90 ngày | Lịch sử thay đổi của từng công việc
Velocity | Số công việc hoàn thành trong mỗi sprint đã đóng, mặc định 12 sprint gần nhất | Bản chốt số liệu lúc đóng sprint
Workload | Số công việc đang mở và quá hạn của từng thành viên | Trạng thái hiện tại
!het

Tuân thủ nguyên tắc đã phân tích ở Chương 2, Burndown và Velocity không dựng lại từ trạng thái hiện tại. Mỗi khi công việc đổi trạng thái, chuyển sprint, cập nhật nghiệm thu hoặc bị xóa, hệ thống ghi thêm một dòng vào bảng lịch sử chỉ thêm (append-only) trong cùng giao dịch. Khi đóng sprint, số liệu được chốt thành bản cố định và tách riêng mọi điều chỉnh sau đó.

Với những ngày chưa có dữ liệu lịch sử, biểu đồ để trống kèm cảnh báo thay vì vẽ giá trị 0 dễ gây hiểu nhầm rằng nhóm đã hoàn tất mọi công việc. Hiện tại khối lượng được đo bằng số đầu việc do TaskPilot chưa hỗ trợ trường ước lượng điểm (story point).

## Thiết kế cơ sở dữ liệu

### Tổng quan các nhóm bảng

Lược đồ cơ sở dữ liệu gồm 68 bảng nghiệp vụ chia thành bảy nhóm trong {bang:nhom-bang}. Cấu trúc bảng được quản lý phiên bản bằng Flyway dưới dạng các tệp SQL có thứ tự tự động chạy khi khởi động. Các tệp đã áp dụng là bất biến để mọi môi trường luôn giữ lược đồ đồng nhất.

!bang nhom-bang | Các nhóm bảng trong cơ sở dữ liệu | 3.4 1.7 10.4
Nhóm | Số bảng | Nội dung chính
Người dùng và phiên | 13 | Tài khoản, liên kết Google và GitHub, refresh token, yêu cầu OAuth2, kỹ năng, thông báo, cấu hình hệ thống
Dự án và công việc | 13 | Dự án, thành viên, lời mời, sprint, công việc, nhãn, kỹ năng yêu cầu, bình luận
Nghiệm thu công việc | 8 | Lần nộp, tệp minh chứng, lần nghiệm thu, điểm đánh giá, thay đổi hạn chót, nhật ký quy trình
Cộng tác | 11 | Tin nhắn dự án, phòng và tin nhắn nhóm, tệp, cuộc họp, người tham gia, bản ghi
Trợ lý AI và RAG | 8 | Phiên và tin nhắn AI, bộ nhớ hội thoại, nhật ký gọi mô hình, tài liệu và các đoạn văn bản
Gợi ý thích ứng | 11 | Ảnh chụp bảng điểm, quyết định, kết quả nghiệm thu, đề xuất trọng số, nhật ký duyệt
Phân tích | 4 | Lịch sử công việc, bản chốt sprint và các điều chỉnh
!het

Sáu sơ đồ ERD bên dưới chỉ trích lọc các cột trọng yếu của phần mới trong Đồ án 2, với quy ước PK (khóa chính), FK (khóa ngoại) và UK (duy nhất).

### Tài liệu và vector

{hinh:erd-rag} thể hiện hai bảng đoạn văn bản có cấu trúc tương đồng nhưng khác vai trò. Bảng tạm `document_chunk_staging` cho phép vector rỗng trong khi nạp dần, còn bảng chính `document_chunks` bắt buộc có đủ vector. Cột `project_id` được lặp lại ở bảng chính để truy vấn tìm kiếm lọc trực tiếp theo dự án mà không cần nối bảng.

!hinh erd-rag | diagrams/out/erd_rag.png | Các bảng của phân hệ RAG | 12.6

### Trò chuyện

Trong {hinh:erd-chat}, khung chat dự án chỉ dùng một bảng vì mọi thành viên dự án có chung quyền. Trò chuyện nhóm bổ sung bảng thành viên phòng với cột `last_read_message_id` phục vụ đếm số tin chưa đọc. Tin nhắn xóa chỉ đánh dấu bằng cờ `is_deleted` để giữ trọn ngữ cảnh của các tin trả lời liên quan.

!hinh erd-chat | diagrams/out/erd_chat.png | Các bảng của phần trò chuyện | 11.9

### Cuộc họp

Do người chủ trì có thể dừng rồi tiếp tục ghi hình nhiều lần trong một buổi họp, thông tin bản ghi được tách khỏi bảng cuộc họp tại {hinh:erd-meeting}. Cột `origin` giúp phân biệt bản ghi tạo bởi máy chủ LiveKit với bản ghi dự phòng trên trình duyệt.

!hinh erd-meeting | diagrams/out/erd_meeting.png | Các bảng của phần họp trực tuyến | 11.4

### Tài khoản và phiên

{hinh:erd-auth} trình bày lược đồ xác thực. Trường mật khẩu cho phép rỗng đối với tài khoản chỉ đăng nhập qua Google hoặc GitHub. Mọi token đều chỉ lưu dạng mã băm; riêng bảng `refresh_token_history` giữ dấu các token đã tiêu thụ để phát hiện sớm hành vi tái sử dụng bất thường.

!hinh erd-auth | diagrams/out/erd_auth.png | Các bảng của phần tài khoản và phiên đăng nhập | 9.4

### Quyết định và đề xuất trọng số

{hinh:erd-evidence} liên kết hai chuỗi dữ liệu: chuỗi gợi ý – quyết định của quản lý và chuỗi nộp – nghiệm thu công việc. Hai chuỗi hội tụ tại bảng `adaptive_reviewed_outcomes`, trong đó mỗi dòng đại diện cho một mẫu học hợp lệ.

!hinh erd-evidence | diagrams/out/erd_evidence.png | Các bảng tạo thành mẫu học | 8.6

Tiếp đó, {hinh:erd-proposal} quản lý đề xuất theo từng phạm vi dự án – quản lý (`scope`) với tối đa một đề xuất đang áp dụng. Danh sách mẫu tham gia học và kiểm định đều được lưu vết để có thể tính toán lại độc lập mọi đề xuất cũ.

!hinh erd-proposal | diagrams/out/erd_proposal.png | Các bảng của đề xuất trọng số | 9.4

## Thiết kế triển khai và giám sát

### Triển khai

Trong giới hạn của các gói dịch vụ miễn phí, {hinh:deploy} triển khai hệ thống trên ba nền tảng: frontend tĩnh trên Netlify, backend Docker trên Hugging Face Space và cơ sở dữ liệu PostgreSQL trên Supabase.

Việc chạy một bản backend duy nhất vừa phù hợp tài nguyên vừa là điều kiện bắt buộc cho ba thành phần giữ trạng thái trong bộ nhớ: bộ phân phối tin nhắn STOMP, kho thao tác AI chờ xác nhận và mã trao đổi token sau đăng nhập. Muốn chạy nhiều bản sao trong tương lai, ba thành phần này phải được chuyển sang kho lưu trữ dùng chung bên ngoài.

!hinh deploy | diagrams/out/ch3_deploy.png | Môi trường triển khai của TaskPilot | 13

### Giám sát

Do Grafana Cloud không thể chủ động gọi vào mạng nội bộ container trên Hugging Face Space, {hinh:observe} bố trí Prometheus Agent chạy chung container để thu chỉ số tại chỗ rồi đẩy ra ngoài mỗi 60 giây. Log và trace được ứng dụng gửi thẳng qua giao thức OTLP.

Ngoài bộ chỉ số sẵn có của Spring Boot như thời gian xử lý HTTP và bộ nhớ, nhóm bổ sung chỉ số riêng cho các khâu trọng yếu gồm số lượt và token gọi mô hình AI, số kết nối WebSocket, số tác vụ ghi hình và số webhook nhận được. Nếu thiếu cấu hình Grafana, tầng giám sát tự ngắt mà không cản trở việc chạy cục bộ trên máy cá nhân.

!hinh observe | diagrams/out/ch3_observability.png | Đường đi của chỉ số, log và trace | 11.4
