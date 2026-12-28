# Phân tích và thiết kế hệ thống

Chương này đi từ yêu cầu của người dùng đến thiết kế của từng phân hệ. Phần đầu xác định ai dùng hệ thống và họ cần làm gì. Các phần sau trình bày kiến trúc chung, rồi đến trợ lý AI, RAG, không gian cộng tác, đăng nhập, gợi ý phân công thích ứng, cơ sở dữ liệu và triển khai. Để dễ theo dõi, các ví dụ dùng chung một nhóm: Lan là quản lý dự án, còn An, Bình và Chi là thành viên.

## Phân tích yêu cầu

### Tác nhân

TaskPilot có hai lớp vai trò độc lập với nhau. Vai trò hệ thống gồm người dùng thường và quản trị viên, áp dụng cho toàn bộ ứng dụng. Vai trò dự án gồm quản lý (`MANAGER`) và thành viên (`MEMBER`), áp dụng riêng cho từng dự án. Vì vậy Lan có thể là quản lý ở dự án này nhưng chỉ là thành viên ở dự án khác. Từ hai lớp vai trò đó, nhóm xác định bốn tác nhân:

- **Khách** là người chưa đăng nhập.
- **Thành viên dự án** tham gia công việc, trò chuyện, họp và hỏi trợ lý AI trong các dự án của mình.
- **Quản lý dự án** có mọi quyền của thành viên, đồng thời quản lý tài liệu, phân công và nghiệm thu công việc.
- **Quản trị viên** quản lý tài khoản, cấu hình mô hình AI và duyệt trọng số thích ứng. Vai trò này không tự động cho phép xem nội dung của mọi dự án.

### Yêu cầu chức năng

{bang:cn} liệt kê các chức năng mới của Đồ án 2. Mỗi chức năng gắn với một mục tiêu trong {bang:muc-tieu} để đối chiếu ở Chương 5.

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

{hinh:usecase} tổng hợp các chức năng theo tác nhân. Mũi tên rỗng từ Quản lý dự án đến Thành viên dự án cho biết người quản lý làm được mọi việc của thành viên.

!hinh usecase | diagrams/out/ch3_usecase.png | Sơ đồ use case các chức năng của Đồ án 2 | 15.5

### Đặc tả các use case chính

Phần này đặc tả sáu use case thể hiện rõ nhất phần mới của đồ án. Các use case còn lại là thao tác xem hoặc cập nhật thông thường.

!bang uc1 | Đặc tả use case Hỏi trợ lý AI về tài liệu dự án | 3.2 12.3
Mục | Nội dung
Tác nhân | Thành viên dự án
Điều kiện trước | Dự án có ít nhất một tài liệu ở trạng thái `READY`
Luồng chính | 1. An hỏi: “Tài liệu yêu cầu đăng nhập thế nào?”<br>2. Trợ lý AI gọi hàm tìm kiếm tài liệu với mã dự án và câu truy vấn.<br>3. Hệ thống kiểm tra An còn là thành viên, rồi tìm các đoạn gần nghĩa nhất.<br>4. Trợ lý trả lời dựa trên các đoạn tìm được, kèm tên tài liệu.
Luồng thay thế | 3a. An không còn là thành viên: hệ thống từ chối, không tạo vector cho câu hỏi.<br>3b. Không có đoạn nào đủ gần: trợ lý báo không tìm thấy trong tài liệu.
Kết quả | An có câu trả lời và biết câu trả lời lấy từ tài liệu nào
!het

!bang uc2 | Đặc tả use case Xác nhận thao tác do AI đề xuất | 3.2 12.3
Mục | Nội dung
Tác nhân | Thành viên dự án có quyền thực hiện thao tác
Điều kiện trước | Người dùng đang ở trong một phiên trò chuyện với trợ lý AI
Luồng chính | 1. Lan yêu cầu: “Xóa task Thiết kế CSDL”.<br>2. Trợ lý đề xuất gọi hàm xóa, hệ thống chưa thực hiện mà hiện thẻ xác nhận với nội dung thao tác.<br>3. Lan bấm Xác nhận.<br>4. Hệ thống kiểm tra lại chủ sở hữu, thời hạn, quyền và dữ liệu, rồi thực hiện.
Luồng thay thế | 3a. Lan bấm Hủy: thao tác bị bỏ.<br>4a. Quá 10 phút: thao tác hết hạn, Lan phải yêu cầu lại.<br>4b. Công việc đã bị người khác sửa, hoặc quyền của Lan đã đổi: hệ thống từ chối và yêu cầu xem lại đề xuất mới.
Kết quả | Dữ liệu chỉ thay đổi đúng như nội dung Lan đã xem
!het

!bang uc3 | Đặc tả use case Họp trực tuyến và ghi hình | 3.2 12.3
Mục | Nội dung
Tác nhân | Thành viên dự án; người chủ trì hoặc quản lý khi ghi hình
Điều kiện trước | Dự án đang hoạt động, người dùng cho phép trình duyệt dùng camera và micro
Luồng chính | 1. Lan tạo cuộc họp, họp ngay hoặc đặt lịch.<br>2. An và Bình bấm tham gia, hệ thống cấp token vào phòng có hạn 5 phút.<br>3. Lan bấm ghi hình, máy chủ LiveKit ghi toàn bộ phòng họp.<br>4. Lan kết thúc cuộc họp, bản ghi xuất hiện trong lịch sử khi xử lý xong.
Luồng thay thế | 2a. Người bấm tham gia không thuộc dự án: hệ thống từ chối.<br>3a. Không gọi được dịch vụ ghi hình: trình duyệt của người chủ trì ghi hình thay.<br>4a. Không nhận được thông báo từ LiveKit: hệ thống tự hỏi lại trạng thái sau tối đa 120 giây.
Kết quả | Bản ghi, lời thoại và danh sách người tham gia được lưu cùng cuộc họp
!het

!bang uc4 | Đặc tả use case Chọn người nhận việc theo gợi ý | 3.2 12.3
Mục | Nội dung
Tác nhân | Quản lý dự án
Điều kiện trước | Công việc chưa hoàn thành; dự án có thành viên đang sẵn sàng nhận việc
Luồng chính | 1. Lan mở công việc và bấm nút gợi ý.<br>2. Hệ thống chấm điểm từng thành viên, lưu lại bảng điểm và hiển thị danh sách xếp hạng.<br>3. Lan chấp nhận người đứng đầu hoặc chọn người khác trong danh sách.<br>4. Hệ thống gán người nhận và lưu quyết định trong cùng một giao dịch.
Luồng thay thế | 3a. Lan từ chối gợi ý: hệ thống ghi lại quyết định nhưng không gán ai.<br>4a. Công việc đã thay đổi từ lúc xem gợi ý: hệ thống báo xung đột và yêu cầu lấy gợi ý mới.
Kết quả | Công việc có người nhận; quyết định trở thành dữ liệu cho việc học trọng số
!het

!bang uc5 | Đặc tả use case Duyệt trọng số thích ứng | 3.2 12.3
Mục | Nội dung
Tác nhân | Quản trị viên
Điều kiện trước | Một quản lý trong một dự án có ít nhất 20 quyết định hợp lệ, và ít nhất 5 quyết định hợp lệ mới hơn
Luồng chính | 1. Quản trị viên chọn dự án, người quản lý và mốc thời gian.<br>2. Hệ thống tìm trọng số tốt nhất trên các quyết định trước mốc.<br>3. Hệ thống so sánh trọng số đó với trọng số gốc trên các quyết định sau mốc.<br>4. Nếu tốt hơn, quản trị viên phê duyệt rồi kích hoạt.
Luồng thay thế | 3a. Không tốt hơn trọng số gốc: đề xuất kết thúc, hệ thống giữ trọng số gốc.<br>4a. Sau khi kích hoạt thấy không phù hợp: quản trị viên hoàn tác và ghi lý do.
Kết quả | Chỉ gợi ý dành cho người quản lý đó, trong dự án đó, thay đổi
!het

!bang uc6 | Đặc tả use case Đăng nhập bằng Google hoặc GitHub | 3.2 12.3
Mục | Nội dung
Tác nhân | Khách
Điều kiện trước | Tài khoản Google hoặc GitHub có email đã xác minh
Luồng chính | 1. An bấm Đăng nhập bằng Google và đồng ý trên trang của Google.<br>2. Hệ thống đối chiếu yêu cầu, lấy danh tính và email đã xác minh.<br>3. Nếu email chưa có tài khoản, hệ thống tạo tài khoản mới; nếu danh tính đã liên kết, hệ thống mở tài khoản đó.<br>4. An vào trang chính.
Luồng thay thế | 2a. Email chưa được xác minh: hệ thống từ chối.<br>3a. Email đã thuộc một tài khoản khác: hệ thống không tự gộp, mà yêu cầu An đăng nhập bằng mật khẩu rồi tự liên kết trong trang Hồ sơ.
Kết quả | An có phiên đăng nhập giống như khi dùng mật khẩu
!het

### Yêu cầu phi chức năng

Ngoài chức năng, nhóm đặt ra năm nhóm yêu cầu về chất lượng trong {bang:pcn}. Cột cuối cho biết yêu cầu đó được giải quyết bằng quyết định thiết kế nào.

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

{hinh:context} cho thấy TaskPilot trong mối quan hệ với người dùng và các dịch vụ bên ngoài. Người dùng chỉ làm việc với ứng dụng React trên trình duyệt. Trình duyệt gọi backend Spring Boot qua ba kênh: REST cho thao tác thông thường, SSE cho câu trả lời của trợ lý AI và WebSocket cho tin nhắn. Riêng âm thanh và hình ảnh cuộc họp đi thẳng từ trình duyệt đến LiveKit Cloud, vì chuyển qua backend sẽ làm tăng độ trễ mà không có lợi ích gì.

Mọi khóa truy cập dịch vụ bên ngoài đều nằm ở backend. Khi trình duyệt cần kết nối trực tiếp với LiveKit, backend chỉ cấp một token ngắn hạn, giới hạn cho đúng một phòng họp và một người.

!hinh context | diagrams/out/ch3_context.png | Bối cảnh hệ thống TaskPilot và các dịch vụ bên ngoài | 13.6

### Các module và ranh giới

Backend giữ kiến trúc Modular Monolith của Đồ án 1: mã nguồn chia thành nhiều module nhưng đóng gói và chạy như một ứng dụng. Với nhóm hai người và một máy chủ nhỏ, cách này đơn giản hơn microservices, trong khi vẫn giữ được ranh giới giữa các phần. {hinh:modules} trình bày sáu module và chiều phụ thuộc.

!hinh modules | diagrams/out/ch3_modules.png | Sáu module của backend và chiều phụ thuộc | 13.6

Ba module nghiệp vụ `users`, `projects` và `ai` không phụ thuộc trực tiếp vào nhau. Khi cần dữ liệu của nhau, chúng đi qua các giao diện đặt trong module `contracts`. Ví dụ, để chấm điểm An, module `ai` cần biết An đang có bao nhiêu công việc. Module `ai` gọi giao diện `TaskPerformanceReadPort`, còn lớp hiện thực nằm trong module `projects`, là nơi hiểu rõ bảng công việc. Nhờ vậy, việc thay đổi cấu trúc bảng công việc không ảnh hưởng đến mã nguồn của `ai`. Hệ thống hiện có 35 giao diện như thế.

Với những việc không cần kết quả ngay, các module gửi sự kiện cho nhau. Ví dụ, khi Lan xóa Bình khỏi dự án, module `projects` phát sự kiện thu hồi quyền truy cập, và phần xử lý WebSocket nhận sự kiện đó để đóng các kênh Bình đang mở.

## Thiết kế trợ lý AI

### Tách module AI

Mục tiêu của việc tái cấu trúc là tách trách nhiệm mà không làm thay đổi cách các phần khác gọi vào module AI. {hinh:ai-ba} so sánh cấu trúc trước và sau.

!hinh ai-ba | diagrams/out/ch3_ai_before_after.png | Cấu trúc module AI trước và sau khi tách | 13.2

Trước đây, `AiStreamingService` tự làm mọi việc: nhận câu hỏi, chọn mô hình, chọn hàm, gọi mô hình, chạy hàm, đẩy kết quả và lưu lịch sử. Sau khi tách, lớp này chỉ còn nhận yêu cầu rồi chuyển cho các thành phần phía sau. Tương tự, `TaskPilotAiTools` giữ nguyên tên các hàm mà mô hình được gọi, nhưng phần xử lý nằm trong 12 lớp theo từng miền nghiệp vụ như công việc, sprint, cuộc họp và tài liệu.

{bang:mau} cho biết các mẫu thiết kế ở Chương 2 được áp dụng ở đâu. Hai mẫu cuối chỉ được áp dụng về ý tưởng, vì xây đủ các lớp theo sách sẽ làm mã nguồn dài hơn mà không giải quyết thêm vấn đề nào.

!bang mau | Các mẫu thiết kế trong module AI và mức độ áp dụng | 3.4 7.6 4.5
Mẫu | Áp dụng ở đâu | Mức độ
Facade | `AiStreamingService` che luồng xử lý hội thoại; `TaskPilotAiTools` che 12 lớp hàm theo miền | Đầy đủ
Ports and Adapters | Module `ai` truy cập dữ liệu dự án và người dùng qua giao diện trong `contracts` | Đầy đủ
Command | `PendingAiActionService` lưu thao tác chờ xác nhận gồm tham số, hàm thực thi, hàm hủy và trạng thái | Theo ý tưởng, không có giao diện `Command` riêng
Chain of Responsibility | `CandidateChainBuilder` tạo danh sách mô hình, bộ xử lý thử lần lượt đến khi có mô hình trả lời | Theo ý tưởng, là vòng lặp trên danh sách
!het

### Một lượt hội thoại

{hinh:ai-turn} mô tả những gì xảy ra từ lúc người dùng gửi câu hỏi đến lúc nhận xong câu trả lời. Có ba quyết định thiết kế đáng chú ý.

**Chống xử lý trùng.** Trình duyệt gắn cho mỗi câu hỏi một mã `clientMessageId`. Nếu mạng chập chờn làm trình duyệt gửi lại, hệ thống nhận ra mã đã xử lý và không gọi mô hình lần thứ hai.

**Chỉ đưa cho mô hình các hàm liên quan.** Hệ thống có 85 hàm. Nếu gửi mô tả của tất cả trong mỗi câu hỏi, lời nhắc sẽ rất dài và mô hình dễ chọn nhầm. Vì vậy, hệ thống chấm điểm các hàm theo phạm vi, từ khóa và ý định của câu hỏi, rồi chỉ gửi 12 hàm phù hợp nhất, mở rộng tối đa 15 hàm. Khi câu hỏi không có ý định thay đổi dữ liệu, toàn bộ hàm ghi bị loại khỏi danh sách.

**Có giới hạn rõ ràng.** Một lượt có tối đa 4 vòng gọi hàm và kéo dài tối đa 60 giây. Cùng một hàm không được gọi quá 3 lần liên tiếp. Các giới hạn này ngăn trường hợp mô hình lặp lại một hàm mãi mà không trả lời.

!hinh ai-turn | diagrams/out/ch3_ai_turn.png | Trình tự xử lý một lượt hội thoại với trợ lý AI | 14.2

### Xác nhận trước khi ghi dữ liệu

Mô hình ngôn ngữ có thể hiểu sai yêu cầu, hoặc bị dẫn dắt bởi nội dung độc hại nằm trong tài liệu và bình luận. Do đó, nhóm không để mô hình tự thực hiện thao tác ghi. Mô hình chỉ được đề xuất, còn quyền thực hiện thuộc về người dùng, như trong {hinh:confirm}.

!hinh confirm | diagrams/out/ch3_confirm.png | Trình tự xác nhận một thao tác ghi do AI đề xuất | 15.4

Khi mô hình đề xuất xóa công việc, hệ thống đóng băng toàn bộ tham số và tính một mã băm SHA-256 từ tên hàm, tham số, người dùng, phiên và phiên bản dữ liệu. Thẻ xác nhận trên màn hình mang theo mã băm này. Khi Lan bấm Xác nhận, trình duyệt gửi một yêu cầu HTTP riêng, không đi qua mô hình. Hệ thống kiểm tra lại bốn điều kiện: người bấm đúng là người đã yêu cầu, thao tác chưa quá 10 phút, nội dung không đổi so với bản đã xem, và dữ liệu cùng quyền hạn vẫn như lúc đề xuất. Chỉ khi cả bốn điều kiện đều đúng thì thao tác mới chạy với các tham số đã đóng băng.

Nếu mô hình tự gọi hàm xác nhận, hệ thống từ chối với mã lỗi 403. Danh sách thao tác chờ nằm trong bộ nhớ của ứng dụng, nên các thao tác chưa xác nhận sẽ mất khi ứng dụng khởi động lại. Nhóm chấp nhận điều này vì hậu quả chỉ là người dùng phải yêu cầu lại, còn dữ liệu không bị ảnh hưởng.

### Chuyển sang mô hình dự phòng

TaskPilot dùng các mô hình có gói miễn phí, nên việc hết hạn ngạch xảy ra thường xuyên. Hệ thống giải quyết bằng một chuỗi mô hình theo thứ tự ưu tiên: đầu tiên là `gpt-oss-120b` trên Groq, tiếp theo là các mô hình Gemini của Google, cuối cùng là một mô hình miễn phí trên OpenRouter. Quản trị viên đổi được thứ tự này trong trang cấu hình.

Khi một mô hình lỗi, hệ thống phân loại nguyên nhân rồi mới quyết định. Nếu lỗi chỉ là tạm thời, hoặc sau 20 giây vẫn chưa có phản hồi đầu tiên, hệ thống thử lại chính mô hình đó bằng một khóa API khác. Nếu hết hạn ngạch hoặc mô hình từ chối yêu cầu, hệ thống chuyển sang mô hình kế tiếp. Có nhà cung cấp tính hạn ngạch chung cho nhiều mô hình; khi đó các mô hình cùng nhóm được bỏ qua luôn để không mất thời gian thử. Khi đã hết 60 giây hoặc hết mô hình để thử, người dùng nhận được thông báo lỗi rõ ràng. Nếu người dùng đóng trang, hệ thống dừng lượt đó để không tốn thêm hạn ngạch.

## Thiết kế phân hệ RAG

### Nạp tài liệu

Yêu cầu khó nhất của phần nạp tài liệu là không được mất công sức đã làm khi hạn ngạch hết giữa chừng. Một tài liệu dài có thể tạo ra hàng nghìn đoạn, trong khi nhà cung cấp chỉ cho tạo một số vector nhất định mỗi phút. {hinh:rag-ingest} trình bày luồng nạp đáp ứng yêu cầu này.

Lan tải tài liệu lên, hệ thống lưu tệp gốc, ghi một dòng trạng thái `QUEUED` rồi trả lời ngay để Lan không phải chờ. Một tiến trình nền cứ 3 giây lại nhận một tài liệu, trích văn bản bằng Apache Tika và chia thành các đoạn 700 ký tự, chồng lấn 100 ký tự. Tất cả các đoạn được ghi vào bảng tạm `document_chunk_staging` với vector để trống. Sau đó, tiến trình tạo vector theo từng lô tối đa 20 đoạn và điền dần vào bảng tạm.

Trước khi tạo vector, hệ thống ghép tên tài liệu vào đầu mỗi đoạn. Nhờ vậy, hai đoạn có nội dung gần giống nhau nhưng thuộc hai tài liệu khác nhau vẫn phân biệt được, chẳng hạn một quy định trong đặc tả và quy định thay thế nó trong biên bản họp. Phần được ghép thêm chỉ dùng để tạo vector, còn nội dung lưu trong cơ sở dữ liệu vẫn giữ nguyên.

!hinh rag-ingest | diagrams/out/ch3_rag_ingest.png | Luồng nạp tài liệu vào phân hệ RAG | 13

Nếu ứng dụng khởi động lại hoặc hạn ngạch hết, lần chạy sau chỉ xử lý các đoạn còn trống. Khi mọi đoạn đã có vector, hệ thống chuyển toàn bộ sang bảng chính trong một giao dịch duy nhất. Vì vậy, trợ lý AI không bao giờ nhìn thấy một tài liệu mới nạp được một nửa.

### Hàng đợi trên PostgreSQL

Nhóm dùng chính bảng `documents` làm hàng đợi thay vì thêm một hệ thống như RabbitMQ. {hinh:rag-states} cho thấy vòng đời của một tài liệu trong hàng đợi này.

!hinh rag-states | diagrams/out/ch3_rag_states.png | Vòng đời của một tài liệu trong hàng đợi nạp | 15.5

Hai cơ chế giúp hàng đợi an toàn. Thứ nhất, tiến trình nhận việc bằng câu lệnh `FOR UPDATE SKIP LOCKED`, nghĩa là dòng đã bị tiến trình khác khóa sẽ được bỏ qua chứ không phải chờ [@pg-lock]. Thứ hai, mỗi lần nhận việc chỉ có hiệu lực 10 phút (gọi là lease) và làm tăng số `processing_version`. Nếu ứng dụng dừng đột ngột, sau 10 phút tài liệu được nhận lại. Nếu tiến trình cũ bất ngờ chạy tiếp, nó mang số phiên bản cũ nên không ghi đè được lên kết quả mới.

Hết hạn ngạch không được tính là một lần thất bại. Hệ thống chỉ hẹn thời điểm chạy lại và giữ nguyên số lần thử. Nếu không tách riêng hai trường hợp này, một tài liệu dài sẽ bị đánh dấu hỏng chỉ vì phải chờ nhiều lần. Nhóm từng gặp đúng lỗi này và kể lại ở Chương 4.

### Truy xuất

{hinh:rag-query} trình bày cách trợ lý AI tìm tài liệu để trả lời một câu hỏi.

!hinh rag-query | diagrams/out/ch3_rag_query.png | Trình tự truy xuất tài liệu khi trợ lý AI trả lời | 15.4

Quyền được kiểm tra trước khi tạo vector, nên người ngoài dự án không thể làm tốn hạn ngạch của hệ thống. Câu hỏi cũng được ghép thêm phần mô tả nhiệm vụ trước khi tạo vector, vì Google khuyến nghị như vậy cho mô hình này [@gemini-emb]. Câu truy vấn chỉ tìm trong các đoạn thuộc đúng dự án. Từ 20 đoạn gần nhất, hệ thống bỏ các đoạn có độ tương đồng dưới 0,40, rồi chọn tối đa 2 đoạn mỗi tài liệu để câu trả lời không chỉ dựa vào một nguồn. Nếu chưa đủ 6 đoạn, hệ thống lấy bù từ những đoạn còn lại. Việc tạo vector cho câu hỏi được ưu tiên hơn việc nạp tài liệu, vì người dùng đang chờ câu trả lời.

## Thiết kế không gian cộng tác

### Trò chuyện thời gian thực

Hệ thống có hai loại trò chuyện: khung chat chung của mỗi dự án, và các phòng trò chuyện nhóm do người dùng tự tạo. Cả hai dùng chung một kết nối WebSocket và cách phân quyền trong {hinh:chat}.

!hinh chat | diagrams/out/ch3_chat_seq.png | Trình tự gửi và nhận tin nhắn, kèm các bước kiểm tra quyền | 15.4

Điểm quan trọng nhất là quyền được kiểm tra ba lần: khi mở kết nối, khi đăng ký kênh, và khi từng tin nhắn sắp được gửi ra. Lần thứ ba giải quyết một tình huống dễ bị bỏ sót. Giả sử Bình đang mở khung chat thì bị Lan xóa khỏi dự án. Kết nối của Bình đã được chấp nhận từ trước, nên nếu chỉ kiểm tra lúc đăng ký thì Bình vẫn tiếp tục nhận tin. Nhờ kiểm tra lại ở chiều gửi ra, hệ thống đóng kết nối của Bình trước khi tin mới tới nơi, còn An và Chi vẫn nhận tin bình thường.

Tin nhắn chỉ được phát sau khi giao dịch lưu vào cơ sở dữ liệu thành công. Nếu trình duyệt mất mạng rồi kết nối lại, nó gửi mã của tin cuối cùng đã nhận để lấy các tin bị lỡ qua REST. Vì vậy người dùng không phải tải lại toàn bộ lịch sử.

### Lưu trữ tệp

Tệp và cơ sở dữ liệu là hai hệ thống riêng, nên không thể gộp vào cùng một giao dịch. Ví dụ, tệp đã lên kho lưu trữ nhưng việc ghi cơ sở dữ liệu bị lỗi thì tệp sẽ nằm lại mãi mà không ai biết. Để tránh điều này, hệ thống ghi trước một dòng “dự định tải lên”, rồi mới gửi tệp, cuối cùng mới xác nhận. Nếu bước nào lỗi, một công việc nền dựa vào dòng ghi trước đó để dọn tệp thừa.

Tệp thông thường được lưu ở Supabase Storage, còn video và bản ghi cuộc họp ưu tiên Google Drive vì đây là những tệp lớn. Nếu nơi lưu chính bị lỗi, hệ thống chuyển sang nơi còn lại. Người dùng không cần biết tệp nằm ở đâu vì mọi lượt tải đều đi qua backend, nơi quyền thành viên được kiểm tra trước. Khi xem video, trình duyệt chỉ yêu cầu từng khoảng byte theo cơ chế Range của HTTP [@rfc9110], nên người dùng tua được video mà không phải tải cả tệp.

### Họp trực tuyến và ghi hình

{hinh:meeting} trình bày luồng tham gia, ghi hình và xem lại.

Khi Lan bấm ghi hình, hệ thống “giành quyền ghi” trong một giao dịch ngắn trước khi gọi LiveKit. Nhờ vậy, nếu Lan và Bình cùng bấm một lúc thì chỉ một yêu cầu được gửi đi. LiveKit ghi toàn bộ bố cục phòng họp trên máy chủ của họ và lưu tệp MP4 1080p vào Backblaze B2, sau đó báo kết quả qua webhook. Webhook có chữ ký, và hệ thống kiểm tra cả chữ ký lẫn mã băm của nội dung trước khi tin.

Vì webhook có thể thất lạc, hệ thống chủ động hỏi LiveKit về các bản ghi chưa có kết quả, một lần khi khởi động và sau đó mỗi 120 giây. {hinh:storage} cho thấy vòng đời của tệp ghi hình. Bản mới nằm ở Backblaze B2. Sau 3 ngày, tệp được chuyển sang Google Drive riêng của hệ thống để tiết kiệm dung lượng, và bản gốc chỉ bị xóa sau khi dung lượng cùng mã MD5 khớp nhau.

!hinh meeting | diagrams/out/ch3_meeting_seq.png | Trình tự tham gia cuộc họp, ghi hình và xem lại | 12.6

!hinh storage | diagrams/out/ch3_recording_storage.png | Vòng đời của tệp ghi hình cuộc họp | 15.5

## Thiết kế đăng nhập và quản lý phiên

{hinh:oauth} trình bày luồng đăng nhập bằng Google. Luồng GitHub tương tự, chỉ khác ở bước lấy danh tính.

!hinh oauth | diagrams/out/ch3_oauth_seq.png | Trình tự đăng nhập bằng tài khoản Google | 12.4

Thiết kế này có ba điểm bảo vệ. Thứ nhất, hệ thống chỉ lưu mã băm của `state` và `nonce`, có hạn 300 giây và chỉ dùng được một lần. Kẻ đọc được cơ sở dữ liệu cũng không thể giả một phản hồi hợp lệ. Thứ hai, PKCE được bật theo mặc định của Spring Security 7 [@spring-oauth] và được giữ nguyên khi yêu cầu đi qua nơi lưu trữ của hệ thống. Thứ ba, sau khi đăng nhập xong, token không xuất hiện trên thanh địa chỉ. Trình duyệt chỉ nhận một mã dùng một lần, hạn 60 giây, rồi đổi mã này lấy token qua một yêu cầu riêng.

Hệ thống không tự gộp tài khoản khi trùng email. Nếu tự gộp, người kiểm soát được một địa chỉ email ở bên thứ ba có thể chiếm tài khoản đã có trên TaskPilot. Vì vậy, chủ tài khoản phải đăng nhập bằng mật khẩu trước rồi mới liên kết thêm Google hoặc GitHub.

Sau bước đăng nhập, mọi cách đăng nhập dùng chung một cơ chế phiên. Access token có hạn 15 phút, refresh token có hạn 7 ngày và được thay mới sau mỗi lần dùng. Mỗi tài khoản có một số `token_version`. Khi người dùng đổi mật khẩu, bị đổi vai trò hoặc bị khóa, số này tăng lên và mọi token cũ mất hiệu lực ngay.

## Thiết kế gợi ý phân công thích ứng

### Chấm điểm ứng viên

Điểm của mỗi ứng viên được tính theo {ct:score}, với ba thành phần trong khoảng từ 0 đến 1:

- **Phù hợp kỹ năng:** bằng 0,6 lần tỉ lệ kỹ năng đáp ứng được, cộng 0,4 lần mức thành thạo trung bình trên thang 5. Nếu công việc không khai báo kỹ năng thì mọi người cùng nhận 0,5.
- **Tải công việc:** bằng *n* / (*n* + 5), trong đó *n* là số công việc chưa xong của người đó trong dự án. Cách tính này giúp chênh lệch giữa 0 và 3 công việc có ý nghĩa hơn chênh lệch giữa 20 và 23.
- **Kết quả trước đây:** trung bình điểm nghiệm thu của tối đa 20 công việc gần nhất, được kéo về mức trung tính 0,5 khi có ít dữ liệu. Nhờ vậy, một người mới có một công việc được chấm 5 sao không lập tức vượt qua người đã làm tốt 15 công việc.

Đồ án 1 chọn trọng số gốc của chế độ cân bằng bằng phương pháp AHP là 0,23 cho kỹ năng, 0,65 cho tải công việc và 0,12 cho kết quả trước đây.

Mỗi khi Lan xin gợi ý, hệ thống lưu nguyên bảng điểm lúc đó, gọi là ảnh chụp (snapshot). Cần lưu như vậy vì số công việc và điểm nghiệm thu thay đổi hằng ngày. Nếu sau này tính lại từ dữ liệu hiện tại, hệ thống sẽ học từ một bức tranh khác với bức tranh Lan đã nhìn thấy khi quyết định.

### Đưa bài toán về một tham số

Ba trọng số có tổng bằng 1, nên về lý thuyết có hai tham số tự do. Nhóm giữ cố định trọng số của kết quả trước đây ở mức 0,12, vì phần lớn thành viên chưa có đủ công việc được nghiệm thu để thành phần này phân biệt được họ. Phần 0,88 còn lại được chia cho kỹ năng và tải công việc theo một tham số *α* duy nhất:

!congthuc alpha

Khi *α* bằng 0, hệ thống chỉ quan tâm ai đang rảnh. Khi *α* bằng 1, hệ thống chỉ quan tâm ai giỏi nhất. Trọng số gốc tương ứng với *α* khoảng 0,261. Hệ thống thử 21 giá trị cách đều nhau từ 0 đến 1, cộng thêm giá trị gốc, tổng cộng 22 giá trị. Việc luôn có giá trị gốc trong danh sách bảo đảm kết quả học không tệ hơn trọng số gốc trên dữ liệu đã dùng để học.

Ví dụ sau cho thấy tác dụng của *α*. Lan cần người làm một công việc Java. An thạo Java ở mức 5/5 nhưng đang có 3 công việc. Bình biết Java ở mức 2/5 và đang rảnh. Cả hai chưa có điểm nghiệm thu. Với trọng số gốc, Bình được 0,235 điểm còn An chỉ được 0,046, nên hệ thống gợi ý Bình. Tuy nhiên, Lan thường ưu tiên đúng chuyên môn và đã nhiều lần đổi sang người giỏi hơn. Sau khi học từ các lần đổi đó, *α* tăng lên 0,65. An được 0,517 điểm, Bình được 0,495, nên hệ thống gợi ý An.

### Quy trình học và kiểm định

{hinh:adaptive} tóm tắt ba giai đoạn của quy trình.

Một quyết định chỉ được dùng để học khi hội đủ bốn điều kiện: công việc có khai báo kỹ năng, có ít nhất hai ứng viên, Lan đã chấp nhận hoặc đổi người ngay trên bảng gợi ý, và công việc đã được một quản lý không phải người thực hiện nghiệm thu. Dữ liệu được tách riêng theo từng người quản lý trong từng dự án, vì cách làm việc của Lan không đại diện cho người khác.

!hinh adaptive | diagrams/out/ch3_adaptive_flow.png | Quy trình học trọng số từ quyết định của người quản lý | 14.6

Khi chọn *α*, hệ thống so sánh lần lượt theo bốn tiêu chí. Tiêu chí đầu tiên là số lần người đứng đầu trùng với người Lan chọn (Top-1). Nếu bằng nhau thì xét MRR, tiếp theo là khoảng cách tới trọng số gốc, cuối cùng là *α* nhỏ hơn. Hai tiêu chí cuối giúp thuật toán luôn cho cùng một kết quả với cùng dữ liệu, và không rời xa trọng số gốc khi không có lý do.

Trọng số tìm được phải qua kiểm định trên những quyết định mới hơn. Để đạt, nó phải đoán đúng nhiều hơn trọng số gốc ít nhất một công việc, đồng thời MRR không được giảm. Các quyết định này không tham gia vào bước tìm kiếm, nên kết quả kiểm định cho biết trọng số có dùng được cho tương lai hay chỉ khớp với quá khứ.

### Vòng đời của một đề xuất

{hinh:adaptive-st} cho thấy các trạng thái của một đề xuất trọng số. Phê duyệt và kích hoạt là hai bước riêng, nhờ vậy quản trị viên có thể xem xét kết quả mà chưa ảnh hưởng đến người dùng.

!hinh adaptive-st | diagrams/out/ch3_adaptive_states.png | Các trạng thái của một đề xuất trọng số | 8.2

Khi một công việc đã dùng để học bị mở lại, kết quả nghiệm thu của nó không còn đúng. Lúc đó hệ thống hủy hiệu lực mọi đề xuất có dùng công việc này và quay về trọng số gốc. Quản trị viên cũng có thể chủ động hoàn tác về trọng số gốc hoặc về một đề xuất trước đó; lần hoàn tác nào cũng phải ghi lý do và được lưu vết.

## Thiết kế trang phân tích

Trang phân tích trả lời ba câu hỏi: sprint có kịp tiến độ không, nhóm làm được bao nhiêu mỗi sprint, và ai đang quá tải. {bang:chi-so} định nghĩa cách tính để tránh hiểu nhầm khi đọc biểu đồ.

!bang chi-so | Cách tính ba chỉ số trên trang phân tích | 2.4 7.6 5.5
Chỉ số | Cách tính | Nguồn dữ liệu
Burndown | Số công việc trong sprint trừ số công việc đã được nghiệm thu, tính cho từng ngày, tối đa 90 ngày | Lịch sử thay đổi của từng công việc
Velocity | Số công việc hoàn thành trong mỗi sprint đã đóng, mặc định 12 sprint gần nhất | Bản chốt số liệu lúc đóng sprint
Workload | Số công việc đang mở và quá hạn của từng thành viên | Trạng thái hiện tại
!het

Burndown và Velocity không được tính lại từ trạng thái hiện tại, vì như đã phân tích ở Chương 2, cách đó cho ra lịch sử sai. Mỗi khi công việc đổi trạng thái, chuyển sprint, thay đổi kết quả nghiệm thu hoặc bị xóa, hệ thống ghi thêm một dòng vào bảng lịch sử trong cùng giao dịch. Bảng này chỉ thêm chứ không sửa. Khi đóng sprint, hệ thống chốt số liệu thành một bản không đổi; mọi điều chỉnh sau đó được ghi riêng.

Với những ngày trước khi bảng lịch sử được đưa vào sử dụng, biểu đồ để trống và ghi rõ là thiếu dữ liệu, thay vì vẽ số 0. Nhóm chọn cách này vì một đường biểu đồ chạm số 0 sẽ khiến người xem tưởng nhóm đã làm xong mọi việc. Khối lượng được đo bằng số công việc, vì TaskPilot chưa có trường ước lượng điểm (story point).

## Thiết kế cơ sở dữ liệu

### Tổng quan các nhóm bảng

Cơ sở dữ liệu có 68 bảng nghiệp vụ, được chia thành bảy nhóm trong {bang:nhom-bang}. Cấu trúc bảng được quản lý bằng Flyway: mỗi thay đổi là một tệp SQL có số thứ tự, và ứng dụng tự áp dụng các tệp còn thiếu khi khởi động. Tệp đã áp dụng thì không được sửa, nên mọi môi trường luôn có cùng cấu trúc.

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

Các sơ đồ sau chỉ vẽ những cột quan trọng của phần mới. Ký hiệu PK là khóa chính, FK là khóa ngoại, UK là giá trị duy nhất.

### Tài liệu và vector

{hinh:erd-rag} cho thấy hai bảng đoạn văn bản có cấu trúc gần giống nhau nhưng vai trò khác nhau. Bảng tạm `document_chunk_staging` cho phép vector rỗng, còn bảng chính `document_chunks` thì không. Cột `project_id` được lặp lại ở bảng chính để câu truy vấn tìm kiếm lọc theo dự án mà không phải nối bảng.

!hinh erd-rag | diagrams/out/erd_rag.png | Các bảng của phân hệ RAG | 12.6

### Trò chuyện

Khung chat dự án dùng một bảng, vì mọi thành viên của dự án đều có quyền như nhau. Trò chuyện nhóm cần thêm bảng thành viên phòng, trong đó cột `last_read_message_id` dùng để tính số tin chưa đọc ({hinh:erd-chat}). Tin đã xóa chỉ được đánh dấu bằng `is_deleted`, nhờ vậy các tin trả lời nó vẫn còn ngữ cảnh.

!hinh erd-chat | diagrams/out/erd_chat.png | Các bảng của phần trò chuyện | 11.9

### Cuộc họp

Một cuộc họp có thể có nhiều bản ghi, vì người chủ trì có thể dừng rồi ghi tiếp ({hinh:erd-meeting}). Do đó thông tin bản ghi được tách khỏi bảng cuộc họp. Cột `origin` cho biết bản ghi do máy chủ LiveKit hay trình duyệt tạo ra.

!hinh erd-meeting | diagrams/out/erd_meeting.png | Các bảng của phần họp trực tuyến | 11.4

### Tài khoản và phiên

{hinh:erd-auth} trình bày các bảng phục vụ đăng nhập. Mật khẩu có thể rỗng nếu người dùng chỉ đăng nhập bằng Google hoặc GitHub. Token không bao giờ được lưu ở dạng gốc, chỉ lưu mã băm. Bảng `refresh_token_history` giữ mã băm của các token đã dùng, nhờ đó hệ thống phát hiện được khi một token cũ xuất hiện lại.

!hinh erd-auth | diagrams/out/erd_auth.png | Các bảng của phần tài khoản và phiên đăng nhập | 9.4

### Quyết định và đề xuất trọng số

{hinh:erd-evidence} nối hai chuỗi dữ liệu. Chuỗi thứ nhất là gợi ý và quyết định của người quản lý. Chuỗi thứ hai là lần nộp, lần nghiệm thu và điểm đánh giá. Bảng `adaptive_reviewed_outcomes` là nơi hai chuỗi gặp nhau, mỗi dòng của bảng là một mẫu có thể dùng để học.

!hinh erd-evidence | diagrams/out/erd_evidence.png | Các bảng tạo thành mẫu học | 8.6

{hinh:erd-proposal} là các bảng của đề xuất. Mỗi cặp dự án và người quản lý là một phạm vi (`scope`), có tối đa một đề xuất đang áp dụng. Mẫu nào được dùng cho việc học hay kiểm định đều được ghi lại, nên có thể tính lại kết quả của một đề xuất cũ.

!hinh erd-proposal | diagrams/out/erd_proposal.png | Các bảng của đề xuất trọng số | 9.4

## Thiết kế triển khai và giám sát

### Triển khai

{hinh:deploy} trình bày môi trường triển khai. Frontend là các tệp tĩnh trên Netlify. Backend chạy trong một container Docker trên Hugging Face Space. Dữ liệu nằm ở PostgreSQL của Supabase.

Backend chỉ chạy một bản duy nhất. Đây là giới hạn của gói miễn phí, đồng thời là điều kiện của ba thành phần đang giữ trạng thái trong bộ nhớ: bộ phân phối tin nhắn STOMP, danh sách thao tác AI chờ xác nhận và mã đổi token sau đăng nhập. Muốn chạy nhiều bản, nhóm phải chuyển ba phần này ra một nơi lưu trữ dùng chung.

!hinh deploy | diagrams/out/ch3_deploy.png | Môi trường triển khai của TaskPilot | 13

### Giám sát

{hinh:observe} cho thấy đường đi của ba loại dữ liệu giám sát. Prometheus Agent chạy cùng container với ứng dụng, thu chỉ số tại chỗ rồi đẩy lên Grafana Cloud mỗi 60 giây. Nhóm chọn cách đẩy ra ngoài vì Grafana Cloud không gọi được vào địa chỉ nội bộ của container. Log và trace được ứng dụng gửi thẳng qua giao thức OTLP.

Ngoài các chỉ số có sẵn của Spring Boot như thời gian xử lý yêu cầu và bộ nhớ, nhóm bổ sung chỉ số riêng cho các phần dễ gặp sự cố: số yêu cầu và số token gọi mô hình AI, số kết nối WebSocket, số lần ghi hình và số webhook nhận được. Nếu thiếu cấu hình Grafana, phần giám sát tự tắt mà ứng dụng vẫn chạy bình thường. Nhờ vậy, thành viên phát triển trên máy cá nhân không cần tài khoản Grafana.


!hinh observe | diagrams/out/ch3_observability.png | Đường đi của chỉ số, log và trace | 11.4