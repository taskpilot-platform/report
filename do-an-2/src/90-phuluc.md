#! Phụ lục

##! A. Phân công công việc

{bang:pl-phan-cong} xác định phần việc chính mà mỗi thành viên phụ trách. Tiến độ thực tế đối chiếu với kế hoạch đề cương đã trình bày tại {bang:ke-hoach}.

!bang pl-phan-cong | Bảng A.1: Phân công công việc | 4.2 11.3
Thành viên | Phần việc chính
Phan Lê Minh<br>(23520952) | Phân hệ RAG; định tuyến và dự phòng mô hình AI; khôi phục lịch sử Flyway; rà soát và sửa lỗi backend tháng 11; gợi ý thích ứng; trang phân tích
Đặng Phú Thiện<br>(23521476) | Tách module AI và trang trò chuyện với AI; trò chuyện và quản lý tệp; họp, ghi hình và phụ đề; đăng nhập bằng Google và GitHub; giám sát vận hành; kiểm thử với backend thật; CI
Cả hai | Phân tích yêu cầu, thiết kế hệ thống, kiểm thử chức năng, viết báo cáo
!het

##! B. Danh sách API

Backend cung cấp tổng cộng 195 API trong 32 lớp điều khiển (controller), tất cả đều có tiền tố `/api/v1`. {bang:pl-api} phân nhóm các API theo chức năng; tham số và kiểu dữ liệu chi tiết xem trực tiếp trong Swagger UI của backend.

!bang pl-api | Bảng B.1: Các nhóm API của hệ thống | 4.4 1.6 9.5
Nhóm | Số API | Đường dẫn chính
Tài khoản và đăng nhập | 30 | `/auth`, `/users/me`, `/skills`
Dự án và thành viên | 22 | `/projects`, lời mời tham gia, nhãn
Công việc và sprint | 37 | `/tasks`, `/projects/{id}/sprints`, bảng Kanban, backlog, dòng thời gian, bình luận
Trợ lý AI và gợi ý | 18 | `/ai/sessions`, `/ai/sessions/{id}/actions`, `/ai/auto-assign`, `/ai/recommendations`
Tài liệu cho RAG | 6 | `/projects/{id}/documents`
Tệp dự án | 6 | `/projects/{id}/files`
Trò chuyện | 12 | `/projects/{id}/chat`, `/team-chat`
Họp và ghi hình | 29 | `/projects/{id}/meetings`, `/meetings/my`, webhook của LiveKit
Phân tích | 3 | `/projects/{id}/analytics`
Thông báo | 6 | `/notifications`
Quản trị | 26 | `/admin`, trong đó 9 API quản lý trọng số thích ứng
!het

Tin nhắn thời gian thực không đi qua các API REST mà dùng kết nối WebSocket tại `/ws/chat`. Câu trả lời của trợ lý AI được đẩy dần về trình duyệt qua giao thức SSE.

##! C. Cài đặt và trình diễn

Phần này hướng dẫn khởi chạy TaskPilot trên máy cá nhân với bộ dữ liệu mẫu, sau đó trình diễn phân hệ gợi ý thích ứng. Nhờ dùng cơ sở dữ liệu tạm và cổng riêng biệt, quy trình này không ảnh hưởng đến bản triển khai chung.

###! C.1. Chạy trên máy cá nhân

Máy cần cài sẵn JDK 25, Node.js 22, Docker, Python 3 và tiện ích `psql` của PostgreSQL. Các lệnh bên dưới được viết cho Bash.

**Bước 1. Tạo cơ sở dữ liệu tạm.** Hai vai trò `anon` và `authenticated` có sẵn trên Supabase nhưng thiếu trong ảnh PostgreSQL thường. Các tệp migration tham chiếu đến chúng nên cần tạo trước.

```
docker run -d --rm --name taskpilot-demo -p 127.0.0.1:55432:5432 \
  -e POSTGRES_DB=taskpilot_uat_adaptive -e POSTGRES_USER=uat \
  -e POSTGRES_PASSWORD=uat_local_only pgvector/pgvector:pg17
docker exec taskpilot-demo psql -U uat -d taskpilot_uat_adaptive \
  -c "CREATE ROLE anon NOLOGIN" -c "CREATE ROLE authenticated NOLOGIN" \
  -c "ALTER DEFAULT PRIVILEGES GRANT ALL ON TABLES TO anon, authenticated"
```

**Bước 2. Chạy backend.** Sau khi đóng gói bằng `./mvnw clean package -DskipTests`, cần chép tệp jar sang một thư mục trống rồi chạy từ đó. Backend tự động đọc tệp `.env` ở thư mục hiện tại hoặc thư mục cha, nên chạy trong thư mục mã nguồn có nguy cơ nạp nhầm khóa của bản triển khai.

```
export DB_URL=jdbc:postgresql://127.0.0.1:55432/taskpilot_uat_adaptive
export DB_USERNAME=uat DB_PASSWORD=uat_local_only
export GEMINI_API_KEY=demo AI_GROQ_ENABLED=false AI_OPENROUTER_ENABLED=false
export AI_ADAPTIVE_LEARNING_ENABLED=true
java --enable-preview -jar taskpilot-app-0.0.1-SNAPSHOT.jar \
  --spring.profiles.active=dev --server.port=18089 \
  --app.cors.allowed-origins=http://127.0.0.1:5179
```

Backend sẵn sàng khi in dòng `Started TaskPilotApplication`, và Flyway tự động khởi tạo toàn bộ bảng. Với khóa Gemini giả lập, trợ lý AI sẽ không phản hồi nhưng tính năng gợi ý phân công vẫn chạy bình thường vì tính toán bằng công thức.

**Bước 3. Nạp dữ liệu mẫu.** Tập lệnh `seed.py` gọi trực tiếp API thật để tạo công việc, xem gợi ý, phân công và nghiệm thu trong khoảng hai phút. Công cụ chỉ chấp nhận địa chỉ cục bộ và áp dụng mật khẩu do người chạy đặt cho toàn bộ tài khoản mẫu.

```
export ADAPTIVE_UAT_PROFILE=adaptive-uat ADAPTIVE_UAT_LOCAL_PASSWORD='...'
export ADAPTIVE_UAT_BACKEND_URL=http://127.0.0.1:18089
export ADAPTIVE_UAT_DB_URL=\
postgresql://uat:uat_local_only@127.0.0.1:55432/taskpilot_uat_adaptive
python tools/uat/adaptive/seed.py --manifest-out manifest.json
```

**Bước 4. Chạy frontend** bên trong thư mục `taskpilot-frontend`, rồi mở địa chỉ `http://127.0.0.1:5179`.

```
npm ci
VITE_API_PROXY_TARGET=http://127.0.0.1:18089 \
  npx vite --port 5179 --host 127.0.0.1 --strictPort
```

###! C.2. Biến môi trường

Các chức năng tích hợp dịch vụ bên ngoài cần khóa tương ứng liệt kê ở {bang:pl-env}. Khi thiếu một nhóm cấu hình, chỉ chức năng đó tạm ngưng hoạt động.

!bang pl-env | Bảng C.1: Các nhóm biến môi trường chính | 4.6 10.9
Chức năng | Biến môi trường
Cơ sở dữ liệu, phiên đăng nhập | `DB_URL`, `DB_USERNAME`, `DB_PASSWORD`, `JWT_SECRET`
Trợ lý AI và RAG | `GEMINI_API_KEYS`, `GROQ_API_KEYS`, `OPENROUTER_API_KEYS`
Tệp và tài liệu | Nhóm `SUPABASE_S3_*`, nhóm `GOOGLE_DRIVE_*`
Họp trực tuyến | `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET`
Ghi hình trên máy chủ | `EGRESS_ENABLED`, nhóm `EGRESS_S3_*`
Đăng nhập Google, GitHub | Nhóm `GOOGLE_OAUTH_CLIENT_*`, nhóm `GITHUB_OAUTH_CLIENT_*`, nhóm `OAUTH2_*`
Email và thông báo đẩy | `MAIL_FROM`, nhóm `ONESIGNAL_*`
Giám sát | `PROM_REMOTE_WRITE_URL`, `PROM_API_TOKEN`
Gợi ý thích ứng | `AI_ADAPTIVE_LEARNING_ENABLED`
Frontend | `VITE_API_BASE_URL`, `VITE_WS_URL`, `VITE_ONESIGNAL_APP_ID`
!het

###! C.3. Kịch bản trình diễn gợi ý thích ứng

Kịch bản cần hai cửa sổ trình duyệt, trong đó một cửa sổ ẩn danh: quản trị viên dùng `admin.uat2248@uat.local`, còn quản lý dự án dùng `pm1.uat2248@uat.local`. Mã dự án, mã quản lý và hai mốc thời gian đều lấy từ tệp `manifest.json`.

1. **Chưa đủ dữ liệu.** Quản trị viên mở trang `/admin/adaptive`, nhập dự án 1 và quản lý 2. Hệ thống thông báo mới có 4 trên 20 mẫu tối thiểu.
2. **Không cần thay đổi.** Quản trị viên nhập dự án 3 và quản lý 7, rồi mở đề xuất có sẵn. Vì quản lý này luôn chấp nhận gợi ý gốc nên trọng số được giữ nguyên.
3. **Trước khi học.** Quản lý mở `/projects/2/tasks/65` và lấy bảng gợi ý. Thành viên ít việc đứng đầu vì trọng số gốc ưu tiên tải công việc.
4. **Học trọng số.** Quản trị viên chọn dự án 2 và quản lý 2, điền mốc `cutoffAt` rồi tạo đề xuất. Trên tập học, tỉ lệ Top-1 tăng từ 0/20 lên 20/20.
5. **Kiểm định.** Quản trị viên điền mốc `evalAsOf` để đánh giá năm mẫu mới hơn. Tỉ lệ Top-1 tăng từ 0/5 lên 5/5, đủ điều kiện mở bước phê duyệt.
6. **Phê duyệt và kích hoạt.** Sau khi phê duyệt, bảng gợi ý thực tế vẫn giữ nguyên. Kết quả chỉ đổi sau thao tác kích hoạt riêng biệt.
7. **Sau khi kích hoạt.** Quản lý lấy lại gợi ý trên đúng công việc ở bước 3. Lần này ứng viên có kỹ năng cao nhất đứng vị trí đầu.
8. **Hoàn tác.** Quản trị viên hoàn tác, đưa bảng gợi ý trở về cấu hình ban đầu.

Người trình diễn cần nêu rõ đây là dữ liệu mẫu dựng sẵn nhằm minh họa người quản lý luôn ưu tiên chuyên môn. Kịch bản xác minh cơ chế kỹ thuật hoạt động đúng, không chứng minh hiệu quả giao việc trong dự án thực tế.

###! C.4. Lưu ý khi trình diễn bản triển khai

- Nên mở hệ thống trước vài phút vì Space đang ngủ sẽ mất khoảng một phút rưỡi để khởi động lại.
- Mỗi người trình diễn nên dùng một tài khoản riêng vì hệ thống chỉ giữ một phiên hoạt động mỗi tài khoản; đăng nhập ở máy thứ hai sẽ đăng xuất phiên cũ.

##! D. Khai báo sử dụng công cụ AI

Nhằm bảo đảm minh bạch học thuật và giúp người đọc phân biệt công cụ hỗ trợ phát triển với trợ lý AI bên trong sản phẩm TaskPilot, nhóm khai báo phạm vi sử dụng công cụ AI như sau:

- **Hỗ trợ viết mã.** Nhóm sử dụng các trợ lý lập trình AI như Claude và GitHub Copilot trong quá trình tái cấu trúc, phát triển RAG, OAuth 2.0, migration, sửa lỗi và viết kiểm thử. Kho mã nguồn cung cấp tệp `AGENTS.md` và thư mục `.agents` để công cụ tuân thủ đúng quy ước kiến trúc.
- **Hỗ trợ viết báo cáo và đo đạc.** Nhóm dùng Claude soạn bản nháp từ mã nguồn và tài liệu nội bộ, dựng sơ đồ và viết tập lệnh cho các phép đo ở Chương 5 (mô phỏng thuật toán, thí nghiệm độ trễ mạng, thử tải WebSocket và đánh giá RAG). Riêng với phép đo RAG, Claude soạn tài liệu giả định, bộ 60 câu hỏi kèm đáp án và ghi nhãn chấm ban đầu.
- **Hỗ trợ sửa lỗi ngày 28/12/2026.** Claude hỗ trợ viết mã và kiểm thử cho bốn lỗi trả sai mã HTTP, gộp bước kiểm tra đăng nhập, điều chỉnh thời gian tạm loại khóa Groq, định dạng tiền tố tạo vector RAG và đồng bộ số đoạn tài liệu mặc định mà trợ lý xin.

Toàn bộ mã nguồn có sự hỗ trợ của công cụ AI đều đi qua cùng quy trình kiểm tra tự động ở Chương 4. Nhóm chịu hoàn toàn trách nhiệm về tính chính xác và toàn bộ nội dung của báo cáo lẫn mã nguồn.
