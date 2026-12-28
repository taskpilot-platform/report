# Xây dựng hệ thống

Chương này mô tả cách nhóm hiện thực các thiết kế ở Chương 3. Phần đầu trình bày công nghệ, cách tổ chức mã nguồn và quy trình phát triển. Các phần tiếp theo đi qua từng phân hệ với đoạn mã quan trọng nhất và giao diện đã hoàn thành. Phần cuối kể lại bốn sự cố khó nhất và cách nhóm xử lý.

## Công nghệ và tổ chức mã nguồn

### Công nghệ sử dụng

{bang:cong-nghe} liệt kê các công nghệ chính. Phiên bản được lấy từ tệp cấu hình của hai kho mã nguồn tại thời điểm viết báo cáo.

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

Backend gồm sáu module Maven như ở {hinh:modules}. {bang:quy-mo} cho biết quy mô từng module, không tính mã kiểm thử.

!bang quy-mo | Quy mô mã nguồn backend theo module | 3.4 1.8 2.2 8.1
Module | Số tệp | Số dòng | Nội dung
`ai` | 214 | 29.179 | Copilot, RAG, học trọng số
`projects` | 230 | 24.754 | Dự án, công việc, trò chuyện, tệp, họp, phân tích
`users` | 105 | 7.750 | Tài khoản, phiên, kỹ năng, OAuth2
`infrastructure` | 64 | 7.266 | Bảo mật, kho tệp, email, giám sát
`contracts` | 128 | 2.490 | Giao diện, DTO và sự kiện dùng chung
`app` | 9 | 924 | Khởi động, cấu hình và các tệp migration
!het

Ranh giới giữa các module được giữ bằng chính công cụ biên dịch. Ba module `ai`, `projects` và `users` không khai báo phụ thuộc vào nhau, nên nếu ai đó gọi tắt sang lớp của module khác thì bước biên dịch sẽ báo lỗi ngay. Frontend có khoảng 45.500 dòng TypeScript trong 198 tệp, chưa tính kiểm thử, và được chia theo trang, thành phần giao diện, lớp gọi API và trạng thái dùng chung.

### Quy trình phát triển và triển khai

Một thay đổi đi từ máy của thành viên đến môi trường chạy thật qua bốn bước:

1. Thành viên tạo nhánh riêng và mở pull request vào nhánh `main`.
2. GitHub Actions kiểm tra các tệp migration, chạy toàn bộ kiểm thử backend và dựng thử ảnh Docker. Ở frontend, hệ thống chạy Vitest và dựng bản phát hành.
3. Khi mọi bước đều đạt, pull request được gộp vào `main`.
4. Backend được đẩy tự động sang Hugging Face Space, còn frontend được Netlify dựng lại.

Bước kiểm tra migration ra đời sau một bài học. Đầu tháng 11/2026, nhóm phát hiện có hai tệp migration khác nhau cùng mang số V34. Một tệp nằm trên nhánh `main`, còn tệp kia nằm trên một nhánh khác nhưng đã được áp dụng vào cơ sở dữ liệu chung. Lịch sử của cơ sở dữ liệu vì thế không còn khớp với mã nguồn, và nhóm phải dựng lại một mốc chuẩn ở phiên bản V41. Từ đó, công cụ kiểm tra từ chối mọi pull request sửa tệp migration đã gộp hoặc dùng trùng số phiên bản.

## Trợ lý AI

### Tái cấu trúc module AI

Nhóm không viết lại module AI từ đầu, vì Copilot đang chạy và gần như chưa có kiểm thử bảo vệ. Thay vào đó, nhóm giữ nguyên các lớp mà nơi khác đang gọi, rồi chuyển dần phần xử lý bên trong sang các lớp mới. Nhờ vậy, bộ điều khiển HTTP và giao diện không phải thay đổi theo. Đoạn mã sau là một hàm mà mô hình được phép gọi, sau khi đã tách sang lớp `TaskAiTools`:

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

Hàm này không xóa công việc ngay. Nó chỉ tạo một thao tác chờ xác nhận, còn lệnh xóa thật nằm ở tham số cuối và chưa được chạy. Mã người dùng được lấy từ phiên đăng nhập chứ không phải từ tham số do mô hình điền, nên mô hình không thể thao tác thay người khác. Tham số `expectedTaskVersion` là phiên bản công việc mà mô hình đã đọc. Nếu Bình sửa công việc trong lúc Lan chưa bấm xác nhận, phiên bản sẽ khác và lệnh xóa bị từ chối.

### Xác nhận thao tác

Khi Lan bấm Xác nhận, lớp `PendingAiActionService` chạy đoạn kiểm tra dưới đây. Các dòng kiểm tra chủ sở hữu và thời hạn đã được lược bớt.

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

Trình duyệt gửi kèm `idempotencyKey`, là mã định danh của lần xác nhận. Giả sử Lan bấm Xác nhận nhưng mất mạng trước khi nhận kết quả, rồi bấm lại. Mã của hai lần giống nhau, nên hệ thống trả lại kết quả đã có thay vì xóa lần nữa. Sau đoạn kiểm tra này, hệ thống đọc lại dữ liệu và quyền hạn. Nếu có thay đổi so với lúc tạo bản xem trước, hệ thống trả lỗi 409 và yêu cầu tạo đề xuất mới.

{hinh:confirm-ui} là thẻ xác nhận trên giao diện. Tin nhắn trong ảnh được dựng sẵn để chụp màn hình, vì môi trường chụp ảnh không kết nối với mô hình thật.

!hinh confirm-ui | img/ch4_confirm.png | Thẻ xác nhận trước khi xóa công việc | 8.6

## Hỏi đáp trên tài liệu dự án

### Nhận tài liệu từ hàng đợi

Tiến trình nền nhận một tài liệu bằng một câu lệnh SQL duy nhất:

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

Câu lệnh chọn được ba loại tài liệu: tài liệu mới, tài liệu đã tới giờ chạy lại, và tài liệu đang xử lý dở nhưng quá hạn giữ chỗ vì ứng dụng đã dừng. Việc chọn và việc cập nhật nằm trong cùng một câu lệnh, nên hai tiến trình không thể cùng nhận một tài liệu. Số `processing_version` trả về được dùng làm điều kiện cho mọi lần ghi sau đó.

Khi tạo vector, mọi lời gọi tới Gemini đều đi qua lớp `EmbeddingGateway`. Lớp này đếm số yêu cầu và số token đã dùng trong 60 giây gần nhất, và chỉ gửi lô mới khi còn chỗ. Việc nạp tài liệu được dùng tối đa 70 yêu cầu và 28.000 token mỗi phút. Phần còn lại, 10 yêu cầu và 2.000 token, được để dành cho câu hỏi của người dùng, nhờ đó việc nạp một tài liệu dài không làm Copilot ngừng trả lời.

### Tìm đoạn văn bản liên quan

Mô hình `gemini-embedding-2` không có tham số để báo loại nhiệm vụ. Vì vậy, nhiệm vụ phải được viết ngay trong văn bản gửi đi. Lớp `EmbeddingPrompt` ghép hai mẫu sau, theo khuyến nghị của Google [@gemini-emb]:

```
title: 04-bien-ban-hop | text: Nhóm đồng ý tăng từ 5 cuốn lên 7 cuốn ...
task: question answering | query: thẻ phổ thông được mượn mấy cuốn?
```

Dòng đầu là một đoạn tài liệu, có tiêu đề lấy từ tên tệp. Dòng sau là câu hỏi của người dùng. Ban đầu nhóm gửi văn bản thô, và chỉ phát hiện thiếu sót này khi đo độ chính xác ở Chương 5.

Khi An đặt câu hỏi, hệ thống tạo vector cho câu hỏi rồi chạy câu truy vấn sau:

```sql
SELECT c.id, c.document_id, c.project_id, c.chunk_index, c.content,
       d.original_filename AS document_name,
       (1 - (c.embedding <=> CAST(? AS vector))) AS similarity_score
FROM document_chunks c LEFT JOIN documents d ON c.document_id = d.id
WHERE c.project_id = ?
ORDER BY c.embedding <=> CAST(? AS vector) ASC
LIMIT ?
```

Toán tử `<=>` của pgvector tính khoảng cách cosine, nên độ tương đồng bằng 1 trừ đi khoảng cách. Câu lệnh sắp xếp trực tiếp theo khoảng cách thay vì theo cột `similarity_score`, vì PostgreSQL chỉ dùng được chỉ mục HNSW với cách viết này [@pgvector]. Điều kiện `project_id` nằm ngay trong truy vấn, nên đoạn văn bản của dự án khác không bao giờ được trả về ứng dụng.

{hinh:rag-ui} là trang tài liệu của dự án. Với câu tìm kiếm “Kiến trúc hệ thống Spring Boot React”, đoạn đứng đầu có độ tương đồng 0,7611 và được ghi rõ lấy từ đoạn số 21 của tài liệu số 2. Nội dung trong ảnh là đề cương ban đầu của nhóm, nên còn nhắc tới Recharts và `@livekit/components-react`. Chương 5 giải thích vì sao sản phẩm cuối không dùng hai thư viện này.

!hinh rag-ui | img/ch4_rag_search.png | Trang tài liệu dự án với kết quả tìm kiếm theo ngữ nghĩa | 13

## Không gian cộng tác

### Trò chuyện

{hinh:chat-ui} là màn hình trò chuyện. Cột trái liệt kê các phòng nhóm và kênh dự án mà Lan tham gia. Từ một cuộc trò chuyện, Lan mở được tài liệu, bản ghi cuộc họp hoặc bắt đầu họp ngay.

!hinh chat-ui | img/ch4_chat.png | Màn hình trò chuyện nhóm | 12.4

Việc kiểm tra quyền trước khi từng tin được gửi ra nằm trong một bộ chặn (interceptor) của Spring:

```java
RealtimeAccessDecision decision = realtimeAccessPort
        .evaluateProjectAccess(projectId, subscription.context());
if (!decision.allowed()) {
    subscriptionRegistry.closeAndRemove(simpSessionId, decision.denyReason());
    return emptyClosedSessionHeartbeat(simpSessionId);
}
return message;
```

Đoạn mã này có một chi tiết dễ sai. Cách tự nhiên nhất để chặn một tin là trả về `null`. Tuy nhiên, Spring coi đó là gửi thất bại và ném ngoại lệ, khiến vòng phát tin dừng giữa chừng. Khi đó, nếu Bình vừa bị xóa khỏi dự án thì Chi, người đứng sau Bình trong danh sách nhận, cũng mất tin. Vì vậy, nhóm thay tin nhắn bằng một tín hiệu rỗng gửi tới phiên đã đóng của Bình, và vòng phát tin tiếp tục bình thường.

### Họp trực tuyến

{hinh:meeting-ui} là phòng họp với hai người, trong đó một người đang chia sẻ màn hình và cuộc họp đang được ghi. Khi vào phòng, trình duyệt xin backend một token có hạn 5 phút, rồi kết nối thẳng tới LiveKit bằng thư viện `livekit-client`.

!hinh meeting-ui | img/ch4_meeting.png | Phòng họp trực tuyến khi đang chia sẻ màn hình và ghi hình | 12.4

Hai chức năng sau được xử lý ngay trên trình duyệt. Với chức năng làm mờ nền, thư viện MediaPipe tạo một mặt nạ cho biết điểm ảnh nào thuộc về người [@mediapipe]. Trình duyệt làm mờ phần còn lại rồi mới gửi video đi, nên hình ảnh gốc của căn phòng không rời khỏi máy người dùng. Để giảm tải cho máy, mặt nạ chỉ được tính 15 lần mỗi giây và dùng lại cho các khung hình ở giữa. Với phụ đề trực tiếp, trình duyệt của mỗi người nhận dạng giọng nói của chính người đó và gửi phần chữ cho cả phòng qua kênh dữ liệu của LiveKit. Nhờ vậy, phụ đề có tên người nói mà không cần bước tách giọng. Đổi lại, chức năng này chỉ chạy trên những trình duyệt hỗ trợ nhận dạng giọng nói.

Khi cuộc họp kết thúc, bản ghi xuất hiện trong lịch sử cuộc họp. Hệ thống có thể chuyển âm thanh thành lời thoại bằng mô hình Whisper, sau đó dùng mô hình ngôn ngữ để viết bản tóm tắt và danh sách việc cần làm. Lịch họp và hạn chót công việc được gộp vào một màn hình lịch như {hinh:calendar-ui}.

!hinh calendar-ui | img/ch4_calendar.png | Lịch họp và hạn chót công việc trong một ngày | 11.6

## Đăng nhập và liên kết tài khoản

{hinh:login-ui} cho thấy hai cách dùng tài khoản bên thứ ba. Ở trang đăng nhập, nút Google và GitHub chỉ xuất hiện khi máy chủ đã có khóa của nhà cung cấp tương ứng. Nhờ vậy, khi chạy trên máy cá nhân, thành viên không gặp nút bấm vào là lỗi.

!hinh login-ui | img/ch4_login.png | Đăng nhập và liên kết tài khoản Google, GitHub | 12.6

Khi liên kết một tài khoản Google vào tài khoản đang có, An phải nhập lại mật khẩu hiện tại. Bước này ngăn một tình huống cụ thể: người mượn máy đang mở sẵn của An có thể gắn tài khoản Google của họ vào, rồi quay lại đăng nhập bất cứ lúc nào.

Mỗi tài khoản chỉ có một phiên đang hoạt động. Khi An đăng nhập trên máy thứ hai, phiên trên máy thứ nhất bị thu hồi, và yêu cầu tiếp theo từ máy đó sẽ bị từ chối. Cách này giúp An lấy lại quyền kiểm soát nếu quên đăng xuất ở nơi khác, nhưng An không thể dùng hai thiết bị cùng lúc.

## Nghiệm thu và gợi ý thích ứng

### Nghiệm thu công việc

Dữ liệu học chỉ đáng tin khi kết quả công việc đã được người khác kiểm tra. Vì vậy, nhóm thay cách kéo thẻ sang cột Hoàn thành bằng quy trình nộp và nghiệm thu. An nộp kết quả kèm tóm tắt và tệp minh chứng. Lan mở cửa sổ ở {hinh:accept-ui}, chọn mức chất lượng từ 1 đến 5 theo mô tả của từng mức, rồi ghi minh chứng đã xem và lý do chấp nhận.

!hinh accept-ui | img/ch4_accept.png | Cửa sổ nghiệm thu một công việc | 8.2

Người thực hiện không được nghiệm thu công việc của chính mình. Ngoại lệ duy nhất là khi dự án không còn quản lý nào khác. Khi đó hệ thống ghi nhận là “tự xác nhận”, và công việc này không được dùng để học trọng số.

### Tìm trọng số

Bước tìm kiếm tính điểm lại toàn bộ dữ liệu học với từng giá trị *α*, sau đó so sánh từng cặp kết quả bằng đoạn mã sau:

```java
if (candidate.top1Count != incumbent.top1Count)
    return candidate.top1Count > incumbent.top1Count;
if (Math.abs(candidate.mrr - incumbent.mrr) > TIE_EPSILON)
    return candidate.mrr > incumbent.mrr;
if (Math.abs(candidate.l1Distance - incumbent.l1Distance) > TIE_EPSILON)
    return candidate.l1Distance < incumbent.l1Distance;
return candidate.point.alpha < incumbent.point.alpha;
```

Hai số thực được coi là bằng nhau khi chênh lệch nhỏ hơn `TIE_EPSILON`. Nếu so sánh trực tiếp, sai số làm tròn ở chữ số cuối có thể làm kết quả thay đổi dù dữ liệu không đổi. Nhờ thứ tự so sánh cố định, quản trị viên chạy lại cùng dữ liệu sẽ luôn nhận được cùng một trọng số.

{hinh:proposal-ui} là phần chính của trang duyệt đề xuất, chụp trên dữ liệu dựng sẵn. Quản trị viên thấy trọng số cũ và mới cạnh nhau, cùng kết quả trên 20 mẫu học và 5 mẫu kiểm định. Chương 5 phân tích ý nghĩa của các con số này.

!hinh proposal-ui | img/ch4_proposal.png | Trang duyệt đề xuất trọng số, phần so sánh và kiểm định | 12

## Trang phân tích

{hinh:burndown-ui} là biểu đồ Burndown trên dữ liệu mẫu. Hai ngày đầu được tô xám và để trống, vì hệ thống chưa ghi lịch sử vào lúc đó. Nhãn `PARTIAL` nhắc người xem rằng dữ liệu chưa đủ.

!hinh burndown-ui | img/ch4_burndown.png | Biểu đồ Burndown với hai ngày chưa có lịch sử | 12.6

Đường phạm vi giúp đọc đúng biểu đồ. Ngày 27/12, số việc còn lại giảm từ 5 xuống 4 vì thêm một công việc được nghiệm thu. Sang ngày 28/12, con số này tăng lại thành 5. Nếu chỉ nhìn đường màu xanh dương, Lan sẽ tưởng nhóm đi lùi. Đường phạm vi cho thấy lý do thật: một công việc mới vừa được thêm vào sprint, làm tổng số tăng từ 6 lên 7.

{hinh:velocity-ui} là biểu đồ Velocity. Sprint 1 đóng trước khi có chức năng chốt số liệu nên được vẽ bằng khung nét đứt thay vì cột có giá trị 0. Ở các sprint sau, công việc được người khác nghiệm thu, công việc hoàn thành từ trước khi có quy trình nghiệm thu và công việc tự xác nhận có màu khác nhau. Cách tách này giúp người quản lý biết bao nhiêu phần của con số là đáng tin.

!hinh velocity-ui | img/ch4_velocity.png | Biểu đồ Velocity tách theo mức độ tin cậy của kết quả | 11.4

Các biểu đồ được nhóm vẽ trực tiếp bằng SVG thay vì dùng thư viện Recharts như dự kiến. Dưới mỗi biểu đồ có bảng số liệu tương ứng, để người dùng trình đọc màn hình cũng tiếp cận được nội dung.

## Khó khăn và cách giải quyết

Phần này chọn bốn sự cố tốn nhiều thời gian nhất. Mỗi sự cố được trình bày theo cùng một khung: tình huống xảy ra, kết quả mong đợi, nguyên nhân thật cùng cách sửa, và mức độ đã kiểm chứng.

### Tài liệu dài bị mất phần sau

**Kịch bản.** Ngày 13/09/2026, nhóm tải lên một giáo trình PDF khoảng 800 trang. Hệ thống báo xử lý xong chỉ sau vài giây.

**Đúng ra.** Toàn bộ nội dung phải được đưa vào kho tài liệu. Nếu tài liệu quá dài, hệ thống phải báo lỗi.

**Thực tế.** Mọi câu hỏi về các chương sau đều không có kết quả, vì kho chỉ chứa nội dung đến khoảng trang 46. Apache Tika mặc định chỉ đọc 100.000 ký tự đầu tiên. Khi chạm giới hạn, thư viện tự dừng và trả về phần đã đọc mà không báo gì. Khoảng 94% nội dung bị bỏ qua mà không ai biết. Nhóm bỏ giới hạn này bằng cấu hình `setMaxStringLength(-1)`.

**Đã kiểm chứng.** Một ca kiểm thử tự động tạo PDF 120 trang với 251.840 ký tự, đặt từ khóa ở đầu, giữa, trang 46 và cuối tài liệu. Cả bốn từ khóa đều được trích ra.

### Tài liệu bị đánh dấu hỏng dù chỉ cần chờ

**Kịch bản.** Sau khi sửa lỗi trên, giáo trình được trích thành 3.397 đoạn. Hệ thống tạo vector được 300 đoạn thì chạm giới hạn số token mỗi phút.

**Đúng ra.** Hệ thống đợi đến khi có hạn ngạch rồi làm tiếp từ đoạn 301.

**Thực tế.** Bộ điều tiết đợi 10 giây, thấy vẫn chưa có chỗ nên báo lỗi. Phần nạp tài liệu coi đó là một lần thất bại và hẹn thử lại. Các lần thử đầu cách nhau quá ngắn so với cửa sổ 60 giây, nên tiếp tục bị từ chối. Sau 7 phút 41 giây, cả năm lần thử lại đều hết và tài liệu bị đánh dấu hỏng, dù mới xong 8,83%. Nhóm tách hai trường hợp: lỗi thật thì tăng số lần thử, còn thiếu hạn ngạch thì chỉ hẹn giờ chạy tiếp. Các đoạn đã có vector được giữ trong bảng tạm để không phải làm lại.

**Đã kiểm chứng.** Một tài liệu 212 đoạn hết hạn ngạch giữa chừng, sau đó tự chạy tiếp và hoàn tất mà không mất đoạn nào.

### Một yêu cầu bị tính thành hai mươi

**Kịch bản.** Để tiết kiệm hạn ngạch, nhóm gửi 20 đoạn văn bản trong một yêu cầu HTTP, và bộ điều tiết đếm đó là một yêu cầu.

**Đúng ra.** Nếu giả định này đúng, hạn ngạch 1.000 yêu cầu mỗi ngày đủ cho khoảng 20.000 đoạn.

**Thực tế.** Khi nạp tiếp giáo trình, Google báo hết hạn ngạch ngày sau khi hoàn thành 2.680 đoạn. Nhóm làm một thí nghiệm riêng: gửi đúng một lô 20 đoạn rồi xem bảng theo dõi của Google AI Studio. Số yêu cầu trong ngày tăng từ 3 lên 23, nghĩa là nhà cung cấp tính theo từng đoạn chứ không theo số lần gọi. Nhóm sửa bộ điều tiết để đếm theo số đoạn, đồng thời cho phép dùng luân phiên nhiều khóa API.

**Đã kiểm chứng.** Kết luận dựa trên số liệu của nhà cung cấp trong thí nghiệm ngày 13/09/2026. Bảng theo dõi khi đó hiển thị giới hạn 1.000 yêu cầu mỗi ngày cho gói miễn phí. Vì vậy, một giáo trình vài nghìn đoạn vẫn phải nạp trong nhiều ngày hoặc dùng nhiều khóa.

### Copilot trả lời bằng một tin nhắn trống

**Kịch bản.** Ngày 04/12/2026, nhóm hỏi Copilot về đề cương chi tiết của đồ án. Tệp đề cương đã nằm trong dự án và ở trạng thái sẵn sàng với 31 đoạn.

**Đúng ra.** Copilot tìm trong tài liệu rồi trả lời kèm nguồn.

**Thực tế.** Người dùng chỉ thấy một bong bóng trống. Có ba lỗi nối tiếp nhau tạo ra hiện tượng này:

1. Mô hình hiểu câu hỏi là yêu cầu *viết* một đề cương mới, nên trả về tín hiệu `MISSING_TOOL` với ý nghĩa không có hàm phù hợp.
2. Backend có gọi lại mô hình, nhưng khi lưu lại dùng nội dung của lần gọi đầu tiên.
3. Frontend xóa các dòng chứa `MISSING_TOOL` vì coi đó là tín hiệu nội bộ, nên không còn gì để hiển thị.

Nhóm sửa cả ba chỗ. Lời nhắc và phần phân loại câu hỏi được bổ sung hướng dẫn tìm trong tài liệu dự án. Nội dung của lần gọi lại thay thế nội dung cũ. Nếu vẫn còn tín hiệu lỗi, giao diện hiển thị một câu giải thích thay vì tin nhắn trống.

**Đã kiểm chứng.** Các ca kiểm thử tái hiện được lỗi trước khi sửa và đạt sau khi sửa. Nhóm cũng gọi mô hình thật một lần: mô hình chọn đúng hàm tìm tài liệu và trích đúng mã kiểm tra đặt trong tài liệu mẫu. Tuy nhiên, câu trả lời vẫn thêm vài mục không có trong tài liệu. Kết quả này cho thấy cần một bộ câu hỏi để đo mức độ bám sát tài liệu. Bộ câu hỏi đó và kết quả đo nằm ở Chương 5.

Các lỗi nhỏ hơn khi triển khai trên gói miễn phí được nhóm ghi thành một danh mục để tra cứu về sau.
