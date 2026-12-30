# Xây dựng hệ thống

Chương này trình bày quá trình hiện thực hóa các thiết kế ở Chương 3. Phần đầu giới thiệu lựa chọn công nghệ, cách tổ chức mã nguồn và quy trình tích hợp liên tục. Các phần sau đi qua từng phân hệ kèm đoạn mã cốt lõi và giao diện hoàn thiện, trước khi phân tích chuyên sâu bốn sự cố kỹ thuật tiêu biểu.

## Công nghệ và tổ chức mã nguồn

### Công nghệ sử dụng

{bang:cong-nghe} liệt kê các công nghệ chính cùng phiên bản trích xuất từ tệp cấu hình của hai kho mã nguồn tại thời điểm hoàn thành báo cáo. Các công cụ được chọn nhằm tận dụng thư viện ổn định trong giới hạn chi phí gói miễn phí.

!bang cong-nghe | Công nghệ sử dụng trong TaskPilot | 3.0 6.1 6.4
Phần | Công nghệ | Dùng để làm gì
Backend | Java 25, Spring Boot 4.1 | REST, WebSocket, bảo mật, tác vụ nền
AI | LangChain4j 1.0 | Gọi mô hình ngôn ngữ, khai báo hàm, chia đoạn văn bản
Đọc tài liệu | Apache Tika 3.1 | Trích văn bản từ PDF, Word, HTML
Cơ sở dữ liệu | PostgreSQL 17, pgvector, Flyway 11.3 | Lưu dữ liệu, tìm kiếm vector, quản lý thay đổi cấu trúc bảng
Frontend | React 19, TypeScript 5.9, Vite 7, Tailwind CSS 3.4 | Giao diện web
Thời gian thực | STOMP trên WebSocket, LiveKit Cloud | Tin nhắn, họp trực tuyến và ghi hình
Lưu tệp | Supabase Storage, Backblaze B2, Google Drive | Tài liệu, video và bản ghi cuộc họp
Giám sát | Micrometer, OpenTelemetry, Prometheus Agent 3.5, Grafana Cloud | Thu và xem chỉ số, log, trace
Kiểm thử | JUnit, Testcontainers, Vitest, Playwright | Kiểm thử đơn vị, tích hợp và đầu cuối
Triển khai | Docker, GitHub Actions, Hugging Face Space, Netlify | Đóng gói, tích hợp liên tục, chạy ứng dụng
!het

### Tổ chức mã nguồn

Backend gồm sáu module Maven tuân theo chiều phụ thuộc ở {hinh:modules}. Quy mô mã nguồn sản xuất (không bao gồm tệp kiểm thử) của từng module được tổng hợp trong {bang:quy-mo}.

!bang quy-mo | Quy mô mã nguồn backend theo module | 3.4 1.8 2.2 8.1
Module | Số tệp | Số dòng | Nội dung
`ai` | 214 | 29.179 | Copilot, RAG, học trọng số
`projects` | 230 | 24.754 | Dự án, công việc, trò chuyện, tệp, họp, phân tích
`users` | 105 | 7.750 | Tài khoản, phiên, kỹ năng, OAuth2
`infrastructure` | 64 | 7.266 | Bảo mật, kho tệp, email, giám sát
`contracts` | 128 | 2.490 | Giao diện, DTO và sự kiện dùng chung
`app` | 9 | 924 | Khởi động, cấu hình và các tệp migration
!het

Ranh giới kiến trúc được cưỡng chế trực tiếp bởi công cụ biên dịch thay vì chỉ bằng quy ước miệng. Ba module `ai`, `projects` và `users` không khai báo phụ thuộc vào nhau, nên mọi lời gọi tắt vượt biên đều gây lỗi biên dịch ngay lập tức. Phía frontend có khoảng 45.500 dòng TypeScript trong 198 tệp (chưa tính kiểm thử), được phân chia theo trang màn hình, thành phần giao diện, lớp gọi API và trạng thái dùng chung.

### Quy trình phát triển và triển khai

Mọi thay đổi đi từ máy cá nhân lên bản triển khai qua bốn bước chuẩn hóa:

1. Lập trình viên tạo nhánh riêng và mở pull request hướng vào nhánh `main`.
2. GitHub Actions kiểm tra tính hợp lệ các tệp migration, chạy toàn bộ kiểm thử backend và dựng thử ảnh Docker. Song song đó, frontend chạy Vitest và dựng bản phát hành.
3. Khi toàn bộ kiểm tra bắt buộc đều đạt, pull request mới được phép hợp nhất vào `main`.
4. Backend tự động đồng bộ sang Hugging Face Space, còn frontend được Netlify dựng lại và phát hành.

Chốt kiểm tra migration ra đời từ một bài học thực tế đầu tháng 11/2026. Khi đó có hai tệp migration khác nhau cùng mang số phiên bản V34: một nằm trên `main`, còn tệp kia nằm trên nhánh phụ nhưng đã được áp dụng vào cơ sở dữ liệu dùng chung. Lịch sử cơ sở dữ liệu vì thế lệch khỏi mã nguồn, buộc nhóm dựng lại mốc chuẩn ở V41. Từ đó, CI từ chối mọi pull request chỉnh sửa migration đã hợp nhất hoặc khai báo trùng số phiên bản.

## Trợ lý AI

### Tái cấu trúc module AI

Nhóm không viết lại module AI từ đầu vì Copilot đang vận hành nhưng chưa có đủ kiểm thử bảo vệ. Thay vào đó, nhóm giữ nguyên hợp đồng lớp mà các thành phần khác đang gọi rồi chuyển dần phần xử lý sang các lớp mới. Cách tiếp cận này giúp tầng điều khiển HTTP và giao diện frontend không phải chỉnh sửa theo. Đoạn mã sau minh họa hàm xóa công việc sau khi đã tách sang lớp `TaskAiTools`:

```java
public Object deleteTask(
        @P("The ID of the task to delete") Long taskId,
        @P("The task version observed by caller (required)")
        Long expectedTaskVersion) {
    requireExpectedTaskVersion(expectedTaskVersion);
    Long userId = ToolExecutionContext.requireUserId();
    Long sessionId = ToolExecutionContext.requireSessionId();
    UUID requestId = UUID.randomUUID();
    return pendingAiActionService.create(
            userId, sessionId, "deleteTask", "Delete task " + taskId,
            args("taskId", taskId, "expectedTaskVersion", expectedTaskVersion,
                 "requestId", requestId.toString()),
            null,
            () -> {
                taskCommandPort.deleteTask(
                        taskId, expectedTaskVersion, requestId, userId);
                return "Task deleted successfully";
            });
}
```

Hàm này không xóa công việc ngay mà chỉ khởi tạo một bản ghi chờ xác nhận, giữ lệnh xóa thực ở tham số lambda cuối cùng. Định danh `userId` luôn trích xuất từ phiên đăng nhập chứ không nhận từ tham số do mô hình điền, ngăn nguy cơ thao tác thay người khác. Tham số `expectedTaskVersion` khóa lạc quan phiên bản công việc mà mô hình đã đọc; nếu thành viên khác chỉnh sửa công việc trước lúc người dùng bấm xác nhận, phiên bản lệch và lệnh xóa sẽ bị từ chối.

### Xác nhận thao tác

Khi người dùng bấm Xác nhận, lớp `PendingAiActionService` thực thi chuỗi kiểm tra tính toàn vẹn dưới đây (các dòng kiểm tra chủ sở hữu và thời hạn được lược bớt cho gọn):

```java
if (!Objects.equals(payloadHash, action.dto.payloadHash()))
    throw new BusinessException(409,
            "Action preview changed; request a new preview");
if (action.key != null && !action.key.equals(idempotencyKey))
    throw new BusinessException(409,
            "Action already claimed by another request");
if (action.state == State.SUCCEEDED) return action.result;
if (action.state == State.RUNNING)
    throw new BusinessException(409,
            "Action is already executing; retry with the same key");
action.key = idempotencyKey;
action.state = State.RUNNING;
```

Trình duyệt luôn gửi kèm `idempotencyKey`, là mã định danh duy nhất cho từng lần xác nhận. Nếu mạng gián đoạn khiến người dùng bấm lại sau khi yêu cầu trước đã thành công, hai mã trùng nhau giúp hệ thống trả lại kết quả cũ thay vì xóa lặp lần hai. Sau đoạn kiểm tra trên, backend đọc lại dữ liệu và quyền hạn hiện hành; nếu phát sinh sai khác so với bản xem trước, lỗi 409 được trả về kèm yêu cầu đề xuất mới. Trên giao diện, cơ chế này hiển thị bằng thẻ xác nhận như ở {hinh:confirm-ui}; tin nhắn trong ảnh được dựng sẵn do môi trường chụp không nối với mô hình thật.

!hinh confirm-ui | img/ch4_confirm.png | Thẻ xác nhận trước khi xóa công việc | 8.6

## Hỏi đáp trên tài liệu dự án

### Nhận tài liệu từ hàng đợi

Tiến trình nền nhận tài liệu tiếp theo bằng một câu lệnh SQL nguyên tử duy nhất nhằm tránh tranh chấp giữa các luồng:

```sql
WITH candidate AS (
    SELECT id FROM documents
    WHERE status = 'QUEUED'
       OR (status = 'RETRY_WAIT' AND next_attempt_at <= NOW())
       OR (status = 'PROCESSING' AND lease_until < NOW())
    ORDER BY created_at ASC
    FOR UPDATE SKIP LOCKED
    LIMIT 1)
UPDATE documents d
SET status = 'PROCESSING', processing_version = d.processing_version + 1,
    lease_until = NOW() + (? * INTERVAL '1 minute'),
    next_attempt_at = NULL, updated_at = NOW()
FROM candidate c WHERE d.id = c.id
RETURNING d.id, d.processing_version;
```

Câu truy vấn bao phủ ba nhóm bản ghi: tài liệu mới tải lên, tài liệu đã tới hạn thử lại và tài liệu quá thời hạn giữ chỗ do ứng dụng dừng đột ngột. Việc gộp chọn dòng và cập nhật vào một mệnh đề bảo đảm hai tiến trình không thể cùng nhận một tài liệu. Giá trị `processing_version` trả về trở thành điều kiện kiểm tra cho mọi lệnh ghi kết quả sau đó.

Khi sinh vector, toàn bộ lời gọi tới Gemini đều đi qua lớp điều tiết `EmbeddingGateway`. Lớp này theo dõi số yêu cầu và token trong cửa sổ trượt 60 giây rồi chỉ phát lô mới khi còn dư ngân sách. Nhiệm vụ nạp tài liệu được cấp tối đa 70 yêu cầu và 28.000 token mỗi phút. Phần còn lại (10 yêu cầu và 2.000 token) được bảo lưu cho câu hỏi người dùng để việc nạp tài liệu lớn không làm gián đoạn Copilot.

### Tìm đoạn văn bản liên quan

Do `gemini-embedding-2` không có tham số riêng khai báo loại nhiệm vụ, yêu cầu phải viết ngay trong chuỗi văn bản gửi đi. Lớp `EmbeddingPrompt` ghép hai tiền tố tương ứng theo khuyến nghị của Google [@gemini-emb]:

```
title: 04-bien-ban-hop | text: Nhóm đồng ý tăng từ 5 cuốn lên 7 cuốn ...
task: question answering | query: thẻ phổ thông được mượn mấy cuốn?
```

Dòng đầu áp dụng cho đoạn tài liệu kèm tiêu đề tệp gốc, dòng sau áp dụng cho câu hỏi người dùng. Ban đầu nhóm gửi văn bản thô không kèm tiền tố và chỉ phát hiện điểm thiếu sót này khi đo độ chính xác ở Chương 5.

Sau khi tạo vector câu hỏi, hệ thống thực thi câu truy vấn tương đồng trực tiếp trong PostgreSQL:

```sql
SELECT c.id, c.document_id, c.project_id, c.chunk_index, c.content,
       d.original_filename AS document_name,
       (1 - (c.embedding <=> CAST(? AS vector))) AS similarity_score
FROM document_chunks c LEFT JOIN documents d ON c.document_id = d.id
WHERE c.project_id = ?
ORDER BY c.embedding <=> CAST(? AS vector) ASC
LIMIT ?
```

Toán tử `<=>` của pgvector tính khoảng cách cosine, nên độ tương đồng được quy đổi bằng 1 trừ đi khoảng cách. Một chi tiết tối ưu quan trọng là mệnh đề `ORDER BY` sắp xếp trực tiếp theo toán tử khoảng cách thay vì bí danh `similarity_score`, bởi PostgreSQL chỉ tận dụng được chỉ mục HNSW theo cách viết này [@pgvector]. Bộ lọc `project_id` đặt ngay trong điều kiện `WHERE` giúp cô lập hoàn toàn dữ liệu giữa các dự án.

Trên trang tài liệu dự án ({hinh:rag-ui}), với câu tìm kiếm “Kiến trúc hệ thống Spring Boot React”, đoạn đứng đầu đạt độ tương đồng 0,7611 và dẫn rõ nguồn tại đoạn số 21 của tài liệu số 2. Nội dung tài liệu trong ảnh trích từ đề cương ban đầu nên còn nhắc tới Recharts và `@livekit/components-react`; Chương 5 sẽ giải thích lý do sản phẩm cuối chuyển sang giải pháp khác.

!hinh rag-ui | img/ch4_rag_search.png | Trang tài liệu dự án với kết quả tìm kiếm theo ngữ nghĩa | 13

## Không gian cộng tác

### Trò chuyện

Giao diện trò chuyện ({hinh:chat-ui}) liệt kê các kênh dự án và phòng nhóm ở cột bên trái. Ngay từ một cuộc trao đổi, thành viên có thể mở nhanh tài liệu, xem bản ghi hoặc bắt đầu cuộc họp trực tuyến.

!hinh chat-ui | img/ch4_chat.png | Màn hình trò chuyện nhóm | 12.4

Chốt kiểm tra quyền trước khi từng tin nhắn được phát ra nằm trong một bộ chặn (interceptor) của Spring:

```java
RealtimeAccessDecision decision = realtimeAccessPort
        .evaluateProjectAccess(projectId, subscription.context());
if (!decision.allowed()) {
    subscriptionRegistry.closeAndRemove(simpSessionId, decision.denyReason());
    return emptyClosedSessionHeartbeat(simpSessionId);
}
return message;
```

Đoạn mã trên xử lý một chi tiết dễ gây lỗi của Spring Messaging. Thông thường, lập trình viên trả về `null` để chặn tin nhắn, nhưng Spring lại hiểu đó là lỗi gửi và ném ngoại lệ khiến vòng phát tin dừng giữa chừng. Khi đó, nếu một thành viên vừa bị thu hồi quyền đứng trước những người khác, toàn bộ người phía sau cũng mất tin. Vì vậy, nhóm chủ động đóng phiên đã thu hồi và thay tin nhắn bằng tín hiệu rỗng gửi tới phiên đóng đó để vòng phát tin tiếp diễn bình thường.

### Họp trực tuyến

Khi tham gia phòng họp, trình duyệt xin backend token hạn 5 phút rồi kết nối thẳng tới LiveKit bằng `livekit-client`. {hinh:meeting-ui} ghi nhận phiên họp hai thành viên đang chia sẻ màn hình đồng thời ghi hình phía máy chủ.

!hinh meeting-ui | img/ch4_meeting.png | Phòng họp trực tuyến khi đang chia sẻ màn hình và ghi hình | 12.4

Hai tính năng hỗ trợ cộng tác được xử lý ngay trên trình duyệt để giảm tải máy chủ. Với làm mờ nền, thư viện MediaPipe tạo mặt nạ phân tách vùng người [@mediapipe], sau đó trình duyệt làm mờ hậu cảnh trước khi phát đi nên hình ảnh gốc căn phòng không rời khỏi thiết bị. Để tiết kiệm tài nguyên, mặt nạ chỉ tính 15 lần mỗi giây và dùng lại cho các khung hình xen kẽ. Với phụ đề trực tiếp, mỗi máy tự nhận dạng giọng nói người nói rồi gửi chữ qua kênh dữ liệu LiveKit. Cách này tự gắn tên người nói mà không cần tách giọng phía máy chủ, đổi lại chỉ chạy trên các trình duyệt có hỗ trợ.

Sau khi kết thúc, bản ghi xuất hiện trong lịch sử cuộc họp. Hệ thống có thể chuyển âm thanh thành lời thoại bằng mô hình Whisper, rồi dùng mô hình ngôn ngữ tạo bản tóm tắt và danh sách đầu việc. Lịch họp cũng được gộp cùng hạn chót công việc trên cùng một màn hình lịch như tại {hinh:calendar-ui}.

!hinh calendar-ui | img/ch4_calendar.png | Lịch họp và hạn chót công việc trong một ngày | 11.6

## Đăng nhập và liên kết tài khoản

Giao diện đăng nhập và liên kết tài khoản ({hinh:login-ui}) tuân thủ nguyên tắc chỉ hiển thị tùy chọn khả dụng. Các nút Google và GitHub chỉ xuất hiện khi backend đã nạp khóa cấu hình tương ứng, tránh hiển thị tùy chọn không khả dụng dẫn đến lỗi khi thao tác trên môi trường cục bộ.

!hinh login-ui | img/ch4_login.png | Đăng nhập và liên kết tài khoản Google, GitHub | 12.6

Khi liên kết tài khoản Google vào một tài khoản đang đăng nhập, người dùng phải nhập lại mật khẩu hiện tại. Chốt kiểm tra này ngăn người mượn thiết bị đang mở sẵn gắn tài khoản Google của họ vào để chiếm quyền đăng nhập dài hạn. Ngoài ra, hệ thống duy trì chính sách một phiên hoạt động duy nhất cho mỗi tài khoản: đăng nhập ở máy thứ hai sẽ tự động thu hồi phiên cũ. Cách này ưu tiên quyền kiểm soát khi quên đăng xuất ở thiết bị khác, đổi lại không dùng song song được trên hai máy.

## Nghiệm thu và gợi ý thích ứng

### Nghiệm thu công việc

Dữ liệu học trọng số chỉ đáng tin khi chất lượng công việc đã được người khác kiểm chứng độc lập. Do đó, nhóm thay thao tác kéo thẻ tự do sang cột Hoàn thành bằng quy trình nộp và nghiệm thu. Thành viên nộp tóm tắt kết quả kèm tệp minh chứng, rồi quản lý đánh giá qua cửa sổ nghiệm thu ({hinh:accept-ui}) theo thang điểm từ 1 đến 5 gắn mô tả tiêu chí, ghi rõ minh chứng đã xem và lý do chấp nhận.

!hinh accept-ui | img/ch4_accept.png | Cửa sổ nghiệm thu một công việc | 8.2

Người thực hiện không được tự nghiệm thu công việc của chính mình. Ngoại lệ duy nhất chỉ xảy ra khi dự án không còn quản lý nào khác; lúc đó hệ thống gắn nhãn “tự xác nhận” và loại trừ khỏi tập học trọng số.

### Tìm trọng số

Bước tìm kiếm chấm lại toàn bộ mẫu học theo từng giá trị *α*, sau đó so sánh từng cặp ứng viên theo thứ tự ưu tiên sau:

```java
if (candidate.top1Count != incumbent.top1Count)
    return candidate.top1Count > incumbent.top1Count;
if (Math.abs(candidate.mrr - incumbent.mrr) > TIE_EPSILON)
    return candidate.mrr > incumbent.mrr;
if (Math.abs(candidate.l1Distance - incumbent.l1Distance) > TIE_EPSILON)
    return candidate.l1Distance < incumbent.l1Distance;
return candidate.point.alpha < incumbent.point.alpha;
```

Hai số thực được xem là bằng nhau khi sai khác nhỏ hơn hằng số dung sai `TIE_EPSILON`. Nếu so sánh trực tiếp, sai số làm tròn dấu phẩy động ở chữ số cuối có thể làm đảo kết quả dù dữ liệu không đổi. Thứ tự cố định này bảo đảm quản trị viên chạy lại cùng dữ liệu sẽ luôn thu về duy nhất một bộ trọng số. Trên trang duyệt đề xuất ({hinh:proposal-ui}, chụp từ dữ liệu dựng sẵn), trọng số cũ và mới đặt song song cùng kết quả trên 20 mẫu học và 5 mẫu kiểm định để hỗ trợ phê duyệt; Chương 5 sẽ phân tích sâu các con số này.

!hinh proposal-ui | img/ch4_proposal.png | Trang duyệt đề xuất trọng số, phần so sánh và kiểm định | 12

## Trang phân tích

Biểu đồ Burndown ({hinh:burndown-ui}, chụp trên dữ liệu mẫu) tô xám và để trống hai ngày đầu chưa có lịch sử thay đổi, kèm nhãn `PARTIAL` để nhắc người đọc rằng dữ liệu chưa đầy đủ. Đường phạm vi đóng vai trò quan trọng khi đọc biểu đồ. Ngày 27/12, số việc còn lại giảm từ 5 xuống 4 nhờ hoàn tất một đầu việc, rồi tăng lại thành 5 ngày 28/12. Nếu chỉ nhìn riêng đường xanh dương, người xem rất dễ hiểu nhầm rằng tiến độ nhóm bị suy giảm; thực tế đường phạm vi tăng từ 6 lên 7 cho thấy một công việc mới vừa được bổ sung vào sprint.

!hinh burndown-ui | img/ch4_burndown.png | Biểu đồ Burndown với hai ngày chưa có lịch sử | 12.6

Biểu đồ Velocity ({hinh:velocity-ui}) thể hiện sprint 1 (đóng trước khi có chức năng chốt số liệu) bằng khung nét đứt thay vì cột giá trị 0. Ở các sprint sau, màu sắc tách rõ công việc do người khác nghiệm thu, công việc hoàn thành từ trước khi có quy trình nghiệm thu và công việc tự xác nhận. Cách phân tách này giúp quản lý nhận diện chính xác tỉ trọng kết quả đáng tin cậy.

!hinh velocity-ui | img/ch4_velocity.png | Biểu đồ Velocity tách theo mức độ tin cậy của kết quả | 11.4

Toàn bộ biểu đồ được tự vẽ trực tiếp bằng SVG thay vì sử dụng thư viện Recharts như dự kiến. Ngay dưới mỗi biểu đồ có bảng số liệu tương ứng nhằm hỗ trợ người dùng trình đọc màn hình tiếp cận đầy đủ thông tin.

## Khó khăn và cách giải quyết

Trong quá trình hiện thực, nhóm gặp bốn sự cố kỹ thuật tốn nhiều thời gian điều tra nhất. Mỗi sự cố được trình bày nối tiếp từ biểu hiện thực tế, nguyên nhân gốc rễ đến giải pháp khắc phục và kết quả kiểm chứng.

### Tài liệu dài bị mất phần sau

Ngày 13/09/2026, nhóm tải lên một giáo trình PDF khoảng 800 trang. Hệ thống báo xử lý xong chỉ sau vài giây nhưng mọi câu hỏi về các chương sau đều không trả về kết quả. Kiểm tra dữ liệu trong bảng đoạn văn bản cho thấy nội dung dừng ở khoảng trang 46, nghĩa là khoảng 94% giáo trình bị bỏ sót âm thầm. Nguyên nhân gốc là Apache Tika mặc định chỉ đọc 100.000 ký tự đầu tiên rồi tự dừng và trả kết quả cắt cụt mà không phát sinh ngoại lệ. Nhóm gỡ bỏ giới hạn này qua cấu hình `setMaxStringLength(-1)`. Một ca kiểm thử tự động đã được bổ sung nhằm tạo tệp PDF 120 trang với 251.840 ký tự, đặt bốn từ khóa tại đầu, giữa, trang 46 và cuối tài liệu; kết quả trích xuất thu được đầy đủ cả bốn từ khóa.

### Tài liệu bị đánh dấu hỏng dù chỉ cần chờ

Sau khi khắc phục giới hạn độ dài, giáo trình trên được tách thành 3.397 đoạn. Khi tạo vector tới đoạn thứ 300, hệ thống chạm giới hạn token mỗi phút của Gemini; bộ điều tiết đợi 10 giây vẫn chưa thấy chỗ nên báo lỗi. Luồng nạp hiểu nhầm đây là thất bại thật nên hẹn thử lại, nhưng các lượt đầu cách nhau quá ngắn so với cửa sổ 60 giây nên tiếp tục bị từ chối. Sau 7 phút 41 giây, cả năm lượt thử lại đều cạn và tài liệu bị đánh dấu hỏng dù mới đạt 8,83%. Nhóm tách bạch rõ hai trường hợp: lỗi thật mới tăng số lần thử, còn hết hạn ngạch chỉ dời thời điểm chạy tiếp và bảo toàn các đoạn đã có vector trong bảng tạm. Kiểm chứng trên tài liệu 212 đoạn chạm hạn ngạch giữa chừng xác nhận hệ thống tự chạy tiếp và hoàn tất mà không mất đoạn nào.

### Một yêu cầu bị tính thành hai mươi

Để tiết kiệm hạn ngạch theo ngày, nhóm đóng gói 20 đoạn văn bản trong một yêu cầu HTTP và để bộ điều tiết đếm là một yêu cầu. Tuy nhiên, Google báo hết hạn ngạch ngày ngay sau khi xong 2.680 đoạn thay vì con số ước tính 20.000 đoạn tương ứng mức 1.000 yêu cầu mỗi ngày. Nhóm chạy một thí nghiệm đối chứng: gửi đúng một lô 20 đoạn rồi theo dõi bảng đếm của Google AI Studio, thấy số yêu cầu tăng từ 3 lên 23. Thực nghiệm ngày 13/09/2026 xác nhận nhà cung cấp tính theo từng đoạn chứ không theo số lượt gọi HTTP. Nhóm sửa bộ điều tiết sang đếm theo số đoạn và hỗ trợ xoay vòng nhiều khóa API. Do bảng theo dõi khi đó chỉ cấp 1.000 yêu cầu mỗi ngày cho gói miễn phí, giáo trình vài nghìn đoạn vẫn cần nạp qua nhiều ngày hoặc dùng nhiều khóa.

### Copilot trả lời bằng một tin nhắn trống

Ngày 04/12/2026, khi hỏi Copilot về đề cương chi tiết vốn đã nạp xong ở trạng thái sẵn sàng (31 đoạn), giao diện chỉ hiển thị một khung phản hồi trống. Truy vết thực thi cho thấy ba lỗi nối tiếp nhau: trước hết mô hình hiểu nhầm câu hỏi là yêu cầu *viết* đề cương mới nên trả tín hiệu `MISSING_TOOL` báo thiếu hàm; tiếp theo backend có gọi lại mô hình nhưng khi lưu lại giữ nội dung của lần gọi đầu; cuối cùng frontend xóa các dòng chứa tín hiệu nội bộ `MISSING_TOOL` khiến tin nhắn rỗng hoàn toàn.

Nhóm sửa đồng bộ cả ba nơi: bổ sung hướng dẫn tra cứu tài liệu vào lời nhắc và bộ phân loại ý định, thay nội dung lưu bằng phản hồi của lần gọi lại, và hiển thị câu giải thích rõ ràng khi còn tín hiệu lỗi. Các ca kiểm thử tự động tái hiện đúng lỗi trước bản sửa và vượt qua sau bản sửa. Khi thử gọi mô hình thật một lần, Copilot chọn đúng hàm tìm tài liệu và trích đúng mã kiểm tra, song câu trả lời vẫn thêm vài mục ngoài tài liệu. Kết quả này cho thấy nhu cầu cấp thiết phải có bộ câu hỏi đánh giá độ bám sát tài liệu ở Chương 5.

Các lỗi nhỏ hơn khi vận hành trên gói miễn phí được nhóm hệ thống hóa thành danh mục riêng để tra cứu khi bảo trì.
