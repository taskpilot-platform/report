# Cơ sở lý thuyết

Chương này trình bày các kỹ thuật mới được dùng trong Đồ án 2. Mỗi mục trả lời hai câu hỏi: kỹ thuật đó hoạt động ra sao, và vì sao nó phù hợp với TaskPilot. Cách áp dụng cụ thể nằm ở Chương 3 và Chương 4.

## Truy xuất tăng cường sinh văn bản

Truy xuất tăng cường sinh văn bản (Retrieval-Augmented Generation – RAG) giúp mô hình ngôn ngữ trả lời dựa trên tài liệu của chính dự án. {hinh:rag-concept} cho thấy toàn bộ quá trình, và các mục sau giải thích từng bước.

!hinh rag-concept | diagrams/out/ch2_rag.png | Hai giai đoạn của một hệ thống RAG | 15.5

### Ý tưởng

Mô hình ngôn ngữ lớn (Large Language Model – LLM) chỉ biết những gì có trong dữ liệu huấn luyện. Nó không biết nội dung bản đặc tả mà một nhóm dự án vừa viết tuần trước. Nếu được hỏi về bản đặc tả đó, mô hình có thể trả lời rất trôi chảy nhưng sai.

RAG giải quyết vấn đề này bằng cách tìm trước các đoạn tài liệu liên quan đến câu hỏi, rồi đặt chúng vào lời nhắc để mô hình trả lời dựa trên đó [@rag]. So với việc huấn luyện lại mô hình, cách này có hai ưu điểm. Tài liệu mới dùng được ngay sau khi nạp, và câu trả lời có thể chỉ ra nguồn để người đọc kiểm tra lại.

Như {hinh:rag-concept} cho thấy, một hệ thống RAG gồm hai giai đoạn. Giai đoạn nạp chạy một lần cho mỗi tài liệu: trích văn bản, chia thành đoạn, biến mỗi đoạn thành vector và lưu lại. Giai đoạn hỏi đáp chạy cho mỗi câu hỏi: biến câu hỏi thành vector, tìm các đoạn gần nhất và đưa chúng cho mô hình.

### Trích xuất văn bản và chia đoạn

Tài liệu của một dự án có nhiều định dạng khác nhau. Apache Tika là thư viện nhận diện định dạng và trích văn bản từ nhiều loại tệp qua cùng một giao diện lập trình [@tika], nên hệ thống không phải viết riêng phần đọc PDF, Word hay HTML.

Sau khi có văn bản, hệ thống phải chia nhỏ vì hai lý do. Thứ nhất, mô hình tạo vector giới hạn độ dài đầu vào. Thứ hai, một đoạn quá dài thường chứa nhiều chủ đề, do đó vector của nó không đại diện rõ cho chủ đề nào. Ngược lại, đoạn quá ngắn thì thiếu ngữ cảnh. Các đoạn liền kề thường được cho chồng lấn một phần (overlap) để một ý nằm ở ranh giới không bị cắt đôi. Thư viện LangChain4j có sẵn bộ chia đệ quy: nó ưu tiên cắt theo đoạn văn, nếu vẫn quá dài thì mới cắt theo dòng, theo câu rồi theo từ [@lc4j].

### Embedding và độ tương đồng

Embedding là phép biến một đoạn văn bản thành một vector số thực nhiều chiều, sao cho hai đoạn có nghĩa gần nhau thì hai vector cũng gần nhau. Nhờ vậy câu hỏi “hệ thống cho đăng nhập bằng cách nào” vẫn có thể tìm được đoạn “xác thực qua tài khoản Google”, dù hai câu gần như không có từ chung.

Mức độ gần nhau thường được đo bằng độ tương đồng cosine:

!congthuc cosine

Giá trị càng gần 1 thì hai vector càng cùng hướng, tức là hai đoạn văn bản càng gần nghĩa. TaskPilot dùng mô hình `gemini-embedding-2` của Google. Mô hình này cho phép chọn số chiều của vector, trong đó ba mức được khuyến nghị là 768, 1536 và 3072 [@gemini-emb]. Mức 768 chiều chiếm ít dung lượng và tính toán nhanh nhất, phù hợp với quy mô cơ sở dữ liệu của đề tài.

### Tìm kiếm gần đúng với HNSW

Cách chính xác nhất để tìm đoạn gần câu hỏi là so sánh câu hỏi với mọi vector đã lưu. Cách này luôn đúng nhưng chậm dần khi số đoạn tăng. HNSW (Hierarchical Navigable Small World) đổi một phần độ chính xác lấy tốc độ. Nó nối các vector thành một đồ thị nhiều tầng: tầng trên thưa để đi nhanh tới vùng gần đúng, tầng dưới dày để tìm kỹ hơn [@hnsw].

Phần mở rộng pgvector đưa kiểu dữ liệu vector và chỉ mục HNSW vào PostgreSQL [@pgvector]. Hai tham số chính khi tạo chỉ mục là `m`, số liên kết tối đa của mỗi nút, và `ef_construction`, số ứng viên được xét khi chèn một nút. Tăng hai giá trị này giúp kết quả chính xác hơn, đổi lại chỉ mục lớn hơn và tạo chậm hơn.

Nhóm chọn pgvector thay vì một cơ sở dữ liệu vector riêng, vì các đoạn tài liệu nằm cùng chỗ với dữ liệu dự án. Nhờ đó, câu lệnh tìm kiếm lọc được theo dự án ngay trong một truy vấn, và hệ thống không phải đồng bộ dữ liệu giữa hai nơi.

## Truyền thông thời gian thực trên trình duyệt

### WebSocket và STOMP

Với HTTP thông thường, trình duyệt hỏi thì máy chủ mới trả lời. Muốn nhận tin nhắn mới, trình duyệt phải hỏi lại liên tục. WebSocket khắc phục điều này: sau một yêu cầu HTTP để nâng cấp kết nối, hai bên giữ một kết nối TCP và gửi dữ liệu cho nhau bất cứ lúc nào [@rfc6455].

WebSocket chỉ truyền dữ liệu, không quy định tin nhắn thuộc về kênh nào. STOMP bổ sung phần này bằng các khung lệnh dạng văn bản: `CONNECT` để mở phiên, `SUBSCRIBE` để đăng ký một kênh, `SEND` để gửi và `MESSAGE` để nhận [@stomp]. Ví dụ, khi An mở khung chat của dự án số 12, trình duyệt của An đăng ký kênh `/topic/projects/12/chat`. Khi Bình gửi tin vào dự án này, máy chủ phát tin tới mọi người đang đăng ký kênh đó.

Spring Framework hỗ trợ STOMP với hai lựa chọn: bộ phân phối đơn giản (simple broker) nằm trong bộ nhớ của ứng dụng, hoặc chuyển tiếp sang một broker bên ngoài như RabbitMQ [@spring-stomp]. Lựa chọn thứ nhất không cần thêm máy chủ, nhưng chỉ hoạt động đúng khi ứng dụng chạy một bản duy nhất, vì mỗi bản chỉ biết các kết nối của chính nó.

TaskPilot còn dùng Server-Sent Events (SSE) cho trợ lý AI. {bang:sse-ws} cho biết vì sao hai kênh cùng tồn tại.

!bang sse-ws | Vai trò của SSE và WebSocket trong TaskPilot | 2.8 6.2 6.5
Tiêu chí | Server-Sent Events | WebSocket và STOMP
Chiều dữ liệu | Một chiều, từ máy chủ về trình duyệt | Hai chiều
Vòng đời | Theo từng câu hỏi, đóng lại khi trả lời xong | Giữ suốt thời gian người dùng mở ứng dụng
Dùng cho | Hiển thị dần câu trả lời của trợ lý AI | Tin nhắn dự án và tin nhắn nhóm
!het

### WebRTC

WebRTC là bộ giao diện lập trình giúp trình duyệt truyền âm thanh, hình ảnh và dữ liệu theo thời gian thực mà không cần cài thêm phần mềm [@webrtc]. Phần khó nhất là tìm đường đi giữa hai máy, vì hầu hết người dùng nằm sau bộ định tuyến NAT và không có địa chỉ công khai.

Quy trình ICE thu thập mọi địa chỉ có thể dùng, rồi thử từng cặp để chọn đường đi được [@rfc8445]. STUN giúp một máy biết địa chỉ công khai của mình [@rfc8489]. Khi không có đường trực tiếp, TURN chuyển tiếp dữ liệu qua một máy chủ trung gian [@rfc8656]. WebRTC không quy định cách hai bên trao đổi thông tin để mở cuộc gọi, nên ứng dụng phải tự xây phần này hoặc dùng một nền tảng có sẵn.

### Ba mô hình họp nhiều người

Khi có nhiều hơn hai người, luồng video có thể đi theo ba mô hình trong {hinh:sfu}:

- **Mesh:** mỗi người gửi video trực tiếp tới tất cả những người còn lại. Với 6 người, mỗi máy phải gửi 5 luồng và nhận 5 luồng, nên đường truyền gửi lên nhanh chóng quá tải.
- **MCU (Multipoint Control Unit):** máy chủ giải mã rồi trộn mọi luồng thành một hình duy nhất. Máy người dùng rất nhẹ, nhưng máy chủ tốn nhiều tài nguyên tính toán.
- **SFU (Selective Forwarding Unit):** mỗi người gửi một luồng lên máy chủ, máy chủ chuyển tiếp cho những người khác mà không mã hóa lại.

!hinh sfu | diagrams/out/ch2_sfu.png | Ba mô hình truyền video trong cuộc họp nhiều người | 15.5

TaskPilot chọn SFU của LiveKit, vì mô hình này giảm tải cho đường truyền của người dùng mà không bắt máy chủ phải xử lý lại video [@lk-sfu]. LiveKit còn có dịch vụ Egress để ghi lại toàn bộ bố cục cuộc họp ngay trên máy chủ và xuất ra tệp MP4 [@lk-egress]. Nhờ vậy, bản ghi không phụ thuộc vào máy của người chủ trì.

LiveKit báo các sự kiện như bắt đầu hay kết thúc cuộc họp về hệ thống qua webhook, nhưng không bảo đảm mọi webhook đều đến nơi [@lk-hook]. Vì vậy, hệ thống cần thêm một bước đối soát định kỳ, được trình bày ở Chương 3.

## Đăng nhập bằng tài khoản bên thứ ba

### OAuth 2.0 và PKCE

OAuth 2.0 là chuẩn cho phép một ứng dụng truy cập tài nguyên của người dùng ở dịch vụ khác mà không cần biết mật khẩu [@rfc6749]. Với ứng dụng web, luồng thường dùng là Authorization Code, gồm bốn bước:

1. TaskPilot chuyển trình duyệt của người dùng sang trang đăng nhập của Google.
2. Người dùng đăng nhập và đồng ý ngay trên trang của Google.
3. Google chuyển trình duyệt trở lại TaskPilot kèm một mã dùng một lần (authorization code).
4. Máy chủ TaskPilot dùng mã này cùng khóa bí mật của ứng dụng để đổi lấy token, rồi lấy thông tin người dùng.

Có hai cơ chế bảo vệ luồng này. Tham số `state` giúp máy chủ nhận ra phản hồi không xuất phát từ yêu cầu của chính trình duyệt đó, nhờ vậy chống được tấn công giả mạo yêu cầu. PKCE yêu cầu ứng dụng gửi trước giá trị băm của một chuỗi bí mật, rồi gửi chính chuỗi đó khi đổi mã. Kẻ đánh cắp được mã cũng không đổi được token vì không có chuỗi bí mật [@rfc7636]. Tài liệu thực hành tốt nhất RFC 9700 khuyến nghị dùng PKCE cho cả ứng dụng có máy chủ riêng [@rfc9700].

### OpenID Connect

OAuth 2.0 chỉ nói về quyền truy cập, không cho biết người dùng là ai. OpenID Connect bổ sung một token định danh có chữ ký, chứa mã người dùng và các thông tin như địa chỉ email [@oidc]. Google hỗ trợ OpenID Connect. Với GitHub, hệ thống dùng OAuth 2.0 và gọi thêm API của GitHub để lấy hồ sơ cùng danh sách email đã xác minh.

### JWT và xoay vòng refresh token

JSON Web Token (JWT) là chuỗi có chữ ký, chứa thông tin như mã người dùng và thời điểm hết hạn [@rfc7519]. Máy chủ chỉ cần kiểm tra chữ ký là biết token do mình phát ra. Nhược điểm là token đã phát thì khó thu hồi, nên access token thường có thời hạn ngắn.

Khi access token hết hạn, trình duyệt dùng refresh token để xin cặp token mới. Với kỹ thuật xoay vòng (rotation), mỗi refresh token chỉ dùng được một lần. Nếu một token đã dùng lại xuất hiện, có khả năng nó đã bị đánh cắp, nên hệ thống phải xử lý như một dấu hiệu tấn công [@rfc9700].

## Học trọng số từ lựa chọn của con người

### Bài toán

Khi gợi ý người nhận việc, TaskPilot chấm điểm mỗi ứng viên theo ba tiêu chí đã đưa về khoảng từ 0 đến 1: mức phù hợp kỹ năng (*fit*), khối lượng công việc đang có (*load*) và kết quả công việc trước đây (*perf*). Điểm càng cao thì ứng viên càng được xếp trên:

!congthuc score

Ở Đồ án 1, ba trọng số *w* là hằng số, được chọn theo phương pháp phân tích thứ bậc AHP [@saaty, @da1]. Trong Đồ án 2, nhóm muốn trọng số thay đổi theo người quản lý. Dữ liệu có được là các lần chọn: khi Lan chọn An từ danh sách năm ứng viên, Lan cho biết với công việc này An tốt hơn bốn người còn lại. Nếu An không đứng đầu danh sách, trọng số hiện tại chưa phản ánh đúng ưu tiên của Lan. Học trọng số từ những so sánh như vậy là một dạng đơn giản của bài toán học xếp hạng (learning to rank) theo từng cặp [@ltr].

### Online Gradient Descent

Online Gradient Descent (OGD) cập nhật tham số ngay sau mỗi mẫu dữ liệu [@ogd]. Gọi *x*⁺ là ba điểm thành phần của người được quản lý chọn và *x*⁻ là của người mà hệ thống xếp cao hơn. Mỗi lần có sai lệch, trọng số được dịch một bước về phía làm tăng điểm của người được chọn:

!congthuc ogd

Trong {ct:ogd}, *η* là độ dài bước (tốc độ học), còn *Π* là phép đưa trọng số về miền hợp lệ, tức là không âm và có tổng bằng 1. Ưu điểm của OGD là phản ứng ngay sau từng quyết định và không cần giữ dữ liệu cũ. Nhược điểm là kết quả phụ thuộc vào tốc độ học và thứ tự của mẫu, nên một vài quyết định bất thường có thể kéo trọng số đi xa.

### Tìm kiếm lưới

Tìm kiếm lưới (grid search) liệt kê trước các giá trị của tham số, tính kết quả của từng giá trị trên cùng một tập dữ liệu, rồi chọn giá trị tốt nhất. Cách này dễ hiểu, và với cùng dữ liệu thì luôn cho cùng kết quả. Nhược điểm là số tổ hợp tăng theo cấp số nhân khi có nhiều tham số [@bergstra], do đó nó chỉ phù hợp khi số tham số rất ít. Bài toán của TaskPilot được đưa về đúng một tham số, nên nhóm chỉ cần thử 22 giá trị. Chi tiết nằm ở Chương 3, còn kết quả so sánh với OGD nằm ở Chương 5.

### Đo chất lượng gợi ý

Nhóm dùng hai chỉ số. **Top-1** là tỉ lệ số lần người mà hệ thống xếp đầu trùng với người được quản lý chọn. **Mean Reciprocal Rank (MRR)** là trung bình của nghịch đảo thứ hạng *r* mà hệ thống dành cho người được chọn [@mrr]:

!congthuc mrr

Ví dụ, với ba công việc, người được Lan chọn lần lượt đứng thứ 1, thứ 2 và thứ 4 trong danh sách. Khi đó Top-1 bằng 1/3, khoảng 0,33. MRR bằng (1 + 1/2 + 1/4) / 3, khoảng 0,58. Như vậy MRR vẫn ghi nhận trường hợp người được chọn đứng gần đầu, còn Top-1 thì không.

Nếu đo trên chính dữ liệu đã dùng để học thì kết quả thường quá lạc quan. Vì vậy, dữ liệu được chia theo thời gian: các quyết định cũ dùng để học, các quyết định mới hơn dùng để kiểm định (temporal holdout). Cách chia này giống tình huống sử dụng thật, vì hệ thống luôn học từ quá khứ để gợi ý cho tương lai.

## Khả năng quan sát hệ thống

Khi ứng dụng chạy trên máy chủ từ xa, nhóm không thể gỡ lỗi trực tiếp như trên máy cá nhân. Khả năng quan sát (observability) là khả năng hiểu trạng thái bên trong của hệ thống từ dữ liệu mà nó phát ra [@otel]. Có ba loại dữ liệu chính:

- **Metric** là số liệu tổng hợp theo thời gian, ví dụ số yêu cầu mỗi phút. Metric chiếm ít dung lượng nên phù hợp để vẽ biểu đồ và cảnh báo.
- **Log** là bản ghi của từng sự kiện, dùng để tìm nguyên nhân cụ thể.
- **Trace** là đường đi của một yêu cầu qua các bước xử lý, cho biết bước nào chậm.

Prometheus thường thu metric bằng cách gọi đến ứng dụng theo chu kỳ rồi lưu tại chỗ. Ở chế độ Agent, nó chỉ thu rồi chuyển tiếp ngay tới một máy chủ từ xa nên tốn ít tài nguyên hơn [@prom-agent]. TaskPilot chạy trong một container nhỏ, vì vậy chế độ này phù hợp.

## Chỉ số theo dõi tiến độ dự án

TaskPilot dùng ba chỉ số quen thuộc trong Scrum:

- **Burndown** cho biết khối lượng công việc còn lại theo từng ngày của sprint. Scrum Guide xem đây là một cách dự báo tiến độ, nhưng lưu ý rằng biểu đồ không thay thế được việc kiểm chứng thực tế [@scrum].
- **Velocity** là khối lượng công việc nhóm hoàn thành trong mỗi sprint, dùng để ước lượng cho sprint sau.
- **Workload** là số công việc đang mở và quá hạn của từng thành viên, giúp phát hiện người đang quá tải.

Điểm dễ sai khi hiện thực là dựng lại quá khứ từ trạng thái hiện tại. Ví dụ, một công việc hoàn thành ngày 10 và bị mở lại ngày 12. Nếu chỉ nhìn trạng thái hôm nay, hệ thống không biết rằng ngày 10 công việc đã từng được tính là xong. Vì vậy, muốn vẽ đúng thì phải lưu lịch sử thay đổi của từng công việc.

## Mẫu thiết kế dùng khi tái cấu trúc

Bốn mẫu thiết kế sau liên quan trực tiếp đến việc tái cấu trúc module AI:

- **Facade** cung cấp một giao diện đơn giản che đi nhiều lớp phía sau [@gof]. Nhờ đó, nơi gọi không phải sửa khi phần bên trong được tách nhỏ.
- **Ports and Adapters** tách nghiệp vụ khỏi công nghệ bên ngoài: nghiệp vụ chỉ biết một giao diện (port), còn lớp gọi thư viện cụ thể (adapter) nằm ở rìa hệ thống [@cockburn].
- **Command** đóng gói một yêu cầu thành đối tượng, nên yêu cầu có thể được lưu lại, chờ xác nhận, thực thi hoặc hủy sau đó [@gof].
- **Chain of Responsibility** chuyển một yêu cầu qua chuỗi các bên xử lý cho đến khi có bên xử lý được [@gof].

Chương 3 cho biết từng mẫu được áp dụng ở đâu và đến mức nào.
