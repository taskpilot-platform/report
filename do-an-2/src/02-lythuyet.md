# Cơ sở lý thuyết

Chương này hệ thống hóa bảy nhóm kỹ thuật mới áp dụng trong Đồ án 2. Mỗi mục trình bày theo trình tự từ bài toán cần giải quyết, cơ chế cốt lõi đến lý do lựa chọn và đánh đổi khi đưa vào TaskPilot.

## Truy xuất tăng cường sinh văn bản

Truy xuất tăng cường sinh văn bản (Retrieval-Augmented Generation – RAG) giúp mô hình ngôn ngữ khai thác tài liệu nội bộ mà không cần huấn luyện lại. {hinh:rag-concept} minh họa toàn bộ hai giai đoạn của kiến trúc này.

!hinh rag-concept | diagrams/out/ch2_rag.png | Hai giai đoạn của một hệ thống RAG | 15.5

### Ý tưởng

Mô hình ngôn ngữ lớn (Large Language Model – LLM) chỉ biết tri thức có trong dữ liệu huấn luyện. Nó không nắm được nội dung bản đặc tả hay biên bản họp mới viết. Nếu trả lời trực tiếp câu hỏi về tài liệu nội bộ, mô hình dễ sinh câu trả lời trôi chảy nhưng sai sự thật.

RAG giải quyết vấn đề bằng cách tìm trước các đoạn tài liệu liên quan, rồi đưa vào lời nhắc để ràng buộc mô hình trả lời theo bằng chứng [@rag]. So với tinh chỉnh mô hình, cách này có hai ưu điểm. Tài liệu mới dùng được ngay sau khi nạp, và câu trả lời có thể chỉ ra nguồn để người đọc kiểm chứng. Như {hinh:rag-concept} thể hiện, giai đoạn nạp chạy một lần cho mỗi tài liệu để lưu vector, còn giai đoạn hỏi đáp tìm các đoạn gần nhất rồi tổng hợp phản hồi.

### Trích xuất văn bản và chia đoạn

Tài liệu dự án gồm nhiều định dạng như PDF, Word hay Markdown. Apache Tika tự nhận diện định dạng và trích xuất văn bản qua một giao diện thống nhất [@tika]. Nhờ đó, hệ thống không phải tự viết bộ đọc riêng cho từng loại tệp.

Văn bản thô sau đó cần chia nhỏ vì hai lý do. Thứ nhất, mô hình tạo vector giới hạn độ dài đầu vào. Thứ hai, đoạn quá dài pha trộn nhiều chủ đề làm mờ vector đại diện, còn đoạn quá ngắn lại thiếu ngữ cảnh. Các đoạn liền kề thường chồng lấn một phần (overlap) để tránh cắt đứt ý tại ranh giới. LangChain4j hỗ trợ bộ chia đệ quy ưu tiên ngắt theo đoạn văn, dòng, câu rồi mới tới từ [@lc4j].

### Embedding và độ tương đồng

Phép nhúng (embedding) biến một đoạn văn bản thành vector số thực nhiều chiều sao cho hai đoạn gần nghĩa nằm gần nhau. Nhờ vậy, câu hỏi “hệ thống cho đăng nhập bằng cách nào” vẫn tìm được đoạn “xác thực qua tài khoản Google” dù ít từ trùng lặp.

Mức độ gần nhau giữa hai vector *a* và *b* thường được đo bằng độ tương đồng cosine:

!congthuc cosine

Trong đó *a · b* là tích vô hướng, còn ‖*a*‖ và ‖*b*‖ là độ lớn Euclid của hai vector. Giá trị càng gần 1 thì hai đoạn càng tương đồng về nghĩa. TaskPilot dùng mô hình `gemini-embedding-2` của Google, hỗ trợ các số chiều khuyến nghị 768, 1536 và 3072 [@gemini-emb]. Mức 768 chiều được chọn để cân bằng chất lượng biểu diễn, dung lượng lưu trữ và tốc độ tính toán.

### Tìm kiếm gần đúng với HNSW

So sánh tuần tự với mọi vector đã lưu luôn chính xác nhưng chậm dần khi số đoạn lớn. Thuật toán HNSW (Hierarchical Navigable Small World) đổi một phần độ chính xác lấy tốc độ bằng cách dựng đồ thị nhiều tầng [@hnsw]. Tầng trên thưa giúp tiến nhanh đến vùng ứng viên, còn tầng đáy dày tìm kỹ lân cận gần nhất.

Phần mở rộng pgvector bổ sung kiểu dữ liệu vector và chỉ mục HNSW ngay trong PostgreSQL [@pgvector]. Hai tham số chính là `m` (số liên kết tối đa mỗi nút) và `ef_construction` (số ứng viên xét khi chèn nút). Tăng hai giá trị này nâng độ chính xác nhưng làm chỉ mục lớn và dựng chậm hơn. Nhóm chọn pgvector thay cho cơ sở dữ liệu vector riêng để lọc theo dự án ngay trong một truy vấn, tránh phải đồng bộ giữa hai hệ quản trị.

## Truyền thông thời gian thực trên trình duyệt

### WebSocket và STOMP

Với HTTP thông thường, trình duyệt phải thăm dò liên tục nếu muốn cập nhật tin nhắn mới. WebSocket khắc phục điều này bằng cách nâng cấp yêu cầu HTTP thành kết nối TCP hai chiều duy trì liên tục [@rfc6455].

Vì WebSocket không quy định định tuyến kênh, giao thức STOMP bổ sung các khung lệnh văn bản gồm `CONNECT` (mở phiên), `SUBSCRIBE` (đăng ký kênh), `SEND` (gửi) và `MESSAGE` (nhận) [@stomp]. Ví dụ, khi thành viên A đăng ký kênh `/topic/projects/12/chat`, tin nhắn do thành viên B gửi sẽ được máy chủ chuyển ngay tới mọi người đang theo dõi kênh đó.

Spring Framework cung cấp hai lựa chọn: bộ phân phối nội bộ trong bộ nhớ (simple broker) hoặc broker ngoài như RabbitMQ [@spring-stomp]. Cách đầu gọn nhẹ nhưng chỉ chạy đúng với một bản backend duy nhất. TaskPilot còn dùng Server-Sent Events (SSE) cho luồng phản hồi AI. {bang:sse-ws} phân biệt phạm vi sử dụng của hai kênh.

!bang sse-ws | Vai trò của SSE và WebSocket trong TaskPilot | 2.8 6.2 6.5
Tiêu chí | Server-Sent Events | WebSocket và STOMP
Chiều dữ liệu | Một chiều, từ máy chủ về trình duyệt | Hai chiều
Vòng đời | Theo từng câu hỏi, đóng lại khi trả lời xong | Giữ suốt thời gian người dùng mở ứng dụng
Dùng cho | Hiển thị dần câu trả lời của trợ lý AI | Tin nhắn dự án và tin nhắn nhóm
!het

Việc tách bạch hai kênh giữ thiết kế đơn giản: phản hồi AI chỉ cần truyền một chiều theo vòng đời ngắn, còn trò chuyện cần kết nối hai chiều bền vững.

### WebRTC

WebRTC cho phép trình duyệt truyền âm thanh, hình ảnh và dữ liệu thời gian thực mà không cần cài thêm phần mềm [@webrtc]. Khó khăn chính nằm ở việc kết nối các máy nằm sau bộ định tuyến NAT không có địa chỉ công khai.

Quy trình ICE thu thập mọi địa chỉ ứng viên và thử từng cặp để chọn đường truyền tối ưu [@rfc8445]. Trong đó, STUN giúp máy trạm biết địa chỉ công khai [@rfc8489], còn TURN chuyển tiếp lưu lượng qua máy chủ trung gian khi kết nối trực tiếp bị chặn [@rfc8656]. Vì WebRTC không quy định cơ chế báo hiệu (signaling), ứng dụng phải tự xây phần này hoặc dùng nền tảng có sẵn.

### Ba mô hình họp nhiều người

Khi phòng họp có nhiều hơn hai người, luồng video thường đi theo một trong ba mô hình ở {hinh:sfu}:

- **Mesh:** mỗi máy gửi trực tiếp tới tất cả máy còn lại. Với 6 người, mỗi thiết bị phải gửi 5 và nhận 5 luồng nên đường truyền tải lên nhanh chóng quá tải.
- **MCU (Multipoint Control Unit):** máy chủ giải mã rồi trộn mọi luồng thành một hình duy nhất. Máy người dùng nhẹ nhưng máy chủ chịu chi phí tính toán rất lớn.
- **SFU (Selective Forwarding Unit):** mỗi người chỉ gửi một luồng lên máy chủ, và máy chủ chuyển tiếp chọn lọc mà không mã hóa lại.

!hinh sfu | diagrams/out/ch2_sfu.png | Ba mô hình truyền video trong cuộc họp nhiều người | 15.5

TaskPilot chọn SFU của LiveKit vì cân bằng tốt giữa băng thông đầu cuối và tài nguyên máy chủ [@lk-sfu]. LiveKit còn có dịch vụ Egress ghi hình trực tiếp phía máy chủ ra tệp MP4 [@lk-egress], không phụ thuộc vào máy người chủ trì. Tuy nhiên, webhook của LiveKit không bảo đảm phân phối tuyệt đối mọi sự kiện [@lk-hook]. Vì vậy, hệ thống phải bổ sung bước đối soát định kỳ ở Chương 3.

## Đăng nhập bằng tài khoản bên thứ ba

### OAuth 2.0 và PKCE

OAuth 2.0 cho phép ứng dụng truy cập tài nguyên ở dịch vụ khác mà không biết mật khẩu người dùng [@rfc6749]. Với ứng dụng web, luồng Authorization Code gồm bốn bước. Đầu tiên, ứng dụng chuyển trình duyệt sang trang đăng nhập của nhà cung cấp. Sau khi người dùng đồng ý, nhà cung cấp trả về mã ủy quyền dùng một lần. Cuối cùng, máy chủ đổi mã này cùng khóa bí mật để lấy token và thông tin tài khoản.

Hai cơ chế bảo vệ luồng chuyển hướng là `state` và PKCE. Tham số `state` đối chiếu phản hồi với đúng yêu cầu của trình duyệt để chống giả mạo. PKCE buộc ứng dụng gửi trước giá trị băm của một chuỗi bí mật và chỉ gửi chuỗi gốc khi đổi mã, ngăn kẻ đánh chặn mã sử dụng lại [@rfc7636]. Tài liệu RFC 9700 khuyến nghị bật PKCE cho cả ứng dụng có máy chủ riêng [@rfc9700].

### OpenID Connect

OAuth 2.0 chỉ xử lý quyền truy cập, không chuẩn hóa thông tin định danh. OpenID Connect bổ sung token định danh có chữ ký chứa mã người dùng và email [@oidc]. Google hỗ trợ trực tiếp OpenID Connect. Với GitHub, hệ thống dùng OAuth 2.0 rồi gọi thêm API lấy hồ sơ và danh sách email đã xác minh.

### JWT và xoay vòng refresh token

JSON Web Token (JWT) chứa thông tin xác thực như mã người dùng và hạn dùng kèm chữ ký số [@rfc7519]. Máy chủ chỉ cần kiểm tra chữ ký thay vì luôn tra cứu kho phiên. Vì token khó thu hồi ngay, access token luôn có thời hạn ngắn.

Khi access token hết hạn, trình duyệt dùng refresh token xin cặp mới. Với kỹ thuật xoay vòng (rotation), mỗi refresh token chỉ dùng một lần. Nếu token cũ xuất hiện lại, hệ thống xem đó là dấu hiệu rò rỉ để xử lý an ninh [@rfc9700].

## Học trọng số từ lựa chọn của con người

### Bài toán

TaskPilot chấm điểm mỗi ứng viên theo ba tiêu chí chuẩn hóa trên đoạn [0, 1]: phù hợp kỹ năng (*fit*), khối lượng công việc (*load*) và kết quả trước đây (*perf*). Điểm tổng hợp càng cao thì thứ hạng càng ưu tiên:

!congthuc score

Trong đó *S* là điểm tổng hợp, còn *w*₍fit₎, *w*₍load₎ và *w*₍perf₎ là ba trọng số không âm có tổng bằng 1. Dấu trừ trước *load* cho biết người càng bận càng bị giảm điểm ưu tiên.

Ở Đồ án 1, bộ trọng số *w* được chọn tĩnh bằng phương pháp AHP [@saaty, @da1]. Sang Đồ án 2, trọng số cần thích ứng với từng quản lý dự án. Mỗi lần quản lý chọn một ứng viên từ danh sách gợi ý là một phản hồi so sánh theo cặp. Nếu người được chọn không đứng đầu, trọng số hiện tại chưa phản ánh đúng ưu tiên. Cách học này là dạng đơn giản của bài toán học xếp hạng (learning to rank) theo cặp [@ltr].

### Online Gradient Descent

Online Gradient Descent (OGD) cập nhật tham số ngay sau từng mẫu dữ liệu [@ogd]. Gọi *x*⁺ và *x*⁻ là vector điểm của người được chọn và người xếp cao hơn. Khi dự đoán sai, trọng số được cập nhật như sau:

!congthuc ogd

Trong {ct:ogd}, *w*ₜ là trọng số tại bước *t*, *η*ₜ là tốc độ học, còn *Π* là phép chiếu giữ trọng số không âm và có tổng bằng 1. OGD phản ứng tức thời và không cần lưu dữ liệu cũ. Tuy nhiên, kết quả phụ thuộc mạnh vào tốc độ học lẫn thứ tự mẫu, khiến quyết định ngoại lệ dễ kéo lệch trọng số.

### Tìm kiếm lưới

Tìm kiếm lưới (grid search) tính điểm trước cho các giá trị ứng viên rời rạc rồi chọn cấu hình tốt nhất trên tập dữ liệu. Cách này trực quan và luôn cho kết quả lặp lại giống nhau. Nhược điểm là số tổ hợp tăng theo cấp số nhân khi nhiều tham số [@bergstra]. Do bài toán của TaskPilot quy về một tham số duy nhất, hệ thống chỉ cần thử 22 giá trị. Thiết kế chi tiết nằm ở Chương 3 và so sánh với OGD nằm ở Chương 5.

### Đo chất lượng gợi ý

Nhóm đánh giá gợi ý bằng hai chỉ số. **Top-1** đo tỉ lệ người đứng đầu bảng trùng với lựa chọn thực tế. **Mean Reciprocal Rank (MRR)** là trung bình nghịch đảo thứ hạng *rᵢ* của người được chọn trên *N* quyết định [@mrr]:

!congthuc mrr

Ví dụ, với *N* = 3 công việc mà người được chọn đứng hạng 1, 2 và 4, Top-1 đạt 1/3 (khoảng 0,33). Trong khi đó, MRR đạt (1 + 1/2 + 1/4)/3 (khoảng 0,58), vẫn ghi nhận được trường hợp ứng viên nằm sát đầu.

Nhằm tránh đánh giá quá lạc quan trên tập huấn luyện, dữ liệu được chia theo thời gian (temporal holdout). Các quyết định cũ dùng để học, còn quyết định mới hơn dùng để kiểm định, phản ánh đúng bối cảnh thực tế.

## Khả năng quan sát hệ thống

Khi ứng dụng chạy trên máy chủ từ xa, nhóm không thể gỡ lỗi trực tiếp như ở máy cục bộ. Khả năng quan sát (observability) giúp hiểu trạng thái bên trong qua ba loại dữ liệu phát ra lúc chạy [@otel]:

- **Metric (chỉ số):** số liệu tổng hợp theo thời gian như số yêu cầu mỗi phút, dung lượng nhỏ nên phù hợp vẽ biểu đồ và cảnh báo.
- **Log (nhật ký):** bản ghi từng sự kiện cụ thể, dùng truy vết nguyên nhân lỗi.
- **Trace (vết thực thi):** đường đi của một yêu cầu qua các bước xử lý để định vị khâu chậm.

Thông thường, Prometheus gọi đến ứng dụng theo chu kỳ và lưu chỉ số tại chỗ. Ở chế độ Agent, Prometheus chỉ thu thập rồi đẩy tiếp sang kho từ xa, tiết kiệm bộ nhớ đáng kể [@prom-agent]. Cách này phù hợp với container nhỏ của TaskPilot.

## Chỉ số theo dõi tiến độ dự án

TaskPilot cung cấp ba chỉ số tiến độ quen thuộc trong Scrum:

- **Burndown:** lượng công việc còn lại qua từng ngày trong sprint. Scrum Guide xem đây là công cụ hỗ trợ dự báo, nhưng lưu ý nó không thay thế việc kiểm chứng thực tế [@scrum].
- **Velocity:** số công việc hoàn thành ở mỗi sprint đã đóng, hỗ trợ ước lượng cho sprint kế tiếp.
- **Workload:** số công việc đang mở và quá hạn theo từng thành viên, giúp nhận diện sớm người quá tải.

Sai sót thường gặp là dựng lại quá khứ từ trạng thái hiện tại. Chẳng hạn, một công việc xong ngày 10 rồi mở lại ngày 12 sẽ mất dấu hoàn thành ở ngày 10 nếu chỉ xem trạng thái mới nhất. Do đó, Burndown và Velocity phải dựa trên bảng lịch sử thay đổi bất biến.

## Mẫu thiết kế dùng khi tái cấu trúc

Quá trình tách module AI áp dụng bốn mẫu thiết kế quen thuộc:

- **Facade:** cung cấp giao diện đơn giản che nhiều lớp con phía sau [@gof], tránh làm thay đổi nơi gọi.
- **Ports and Adapters:** tách nghiệp vụ khỏi công nghệ bên ngoài qua giao diện trừu tượng (port) và lớp hiện thực ở rìa hệ thống (adapter) [@cockburn].
- **Command:** đóng gói yêu cầu thành đối tượng để lưu tạm, chờ xác nhận, thực thi hoặc hủy bỏ [@gof].
- **Chain of Responsibility:** chuyển yêu cầu qua chuỗi xử lý cho tới khi có thành phần đáp ứng được [@gof].

Mức độ áp dụng thực tế của từng mẫu được trình bày cụ thể trong Mục 3.2.1.
