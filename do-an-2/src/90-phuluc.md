#! Phụ lục

##! A. Phân công công việc

{bang:pl-phan-cong} cho biết mỗi thành viên phụ trách phần nào. Tiến độ thực tế so với kế hoạch đã được trình bày trong {bang:ke-hoach}.

!bang pl-phan-cong | Bảng A.1: Phân công công việc | 4.2 11.3
Thành viên | Phần việc chính
Phan Lê Minh<br>(23520952) | Phân hệ RAG; định tuyến và dự phòng mô hình AI; khôi phục lịch sử Flyway; rà soát và sửa lỗi backend tháng 11; gợi ý thích ứng; trang phân tích
Đặng Phú Thiện<br>(23521476) | Tách module AI và trang trò chuyện với AI; trò chuyện và quản lý tệp; họp, ghi hình và phụ đề; đăng nhập bằng Google và GitHub; giám sát vận hành; kiểm thử với backend thật; CI
Cả hai | Phân tích yêu cầu, thiết kế hệ thống, kiểm thử chức năng, viết báo cáo
!het

##! B. Danh sách API

Backend có 195 API trong 32 lớp điều khiển (controller), và mọi API đều có địa chỉ bắt đầu bằng `/api/v1`. {bang:pl-api} xếp các API theo chức năng. Tham số và kiểu dữ liệu của từng API có trong trang Swagger UI của backend.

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

Tin nhắn thời gian thực không đi qua các API trên mà dùng kết nối WebSocket tại `/ws/chat`. Câu trả lời của trợ lý AI được gửi dần qua SSE.

##! C. Cài đặt và trình diễn

Phần này hướng dẫn chạy TaskPilot trên máy cá nhân với dữ liệu mẫu, sau đó trình diễn phần gợi ý thích ứng. Cơ sở dữ liệu là bản tạm và các cổng được chọn riêng, nên cách này không ảnh hưởng đến bản triển khai.

###! C.1. Chạy trên máy cá nhân

Máy cần có JDK 25, Node.js 22, Docker, Python 3 và lệnh `psql` của PostgreSQL. Các lệnh dưới đây viết cho Bash.

**Bước 1. Tạo cơ sở dữ liệu tạm.** Hai vai trò `anon` và `authenticated` có sẵn trên Supabase nhưng không có trong PostgreSQL thường. Các tệp migration cần đến chúng, nên phải tạo trước.

```
docker run -d --rm --name taskpilot-demo -p 127.0.0.1:55432:5432 \
  -e POSTGRES_DB=taskpilot_uat_adaptive -e POSTGRES_USER=uat \
  -e POSTGRES_PASSWORD=uat_local_only pgvector/pgvector:pg17
docker exec taskpilot-demo psql -U uat -d taskpilot_uat_adaptive \
  -c "CREATE ROLE anon NOLOGIN" -c "CREATE ROLE authenticated NOLOGIN" \
  -c "ALTER DEFAULT PRIVILEGES GRANT ALL ON TABLES TO anon, authenticated"
```

**Bước 2. Chạy backend.** Sau khi đóng gói bằng `./mvnw clean package -DskipTests`, người dùng chép tệp jar sang một thư mục trống rồi chạy từ đó. Lý do là backend tự đọc tệp `.env` ở thư mục hiện tại hoặc thư mục cha, nên chạy ngay trong thư mục mã nguồn có thể dùng nhầm khóa của bản triển khai.

```
export DB_URL=jdbc:postgresql://127.0.0.1:55432/taskpilot_uat_adaptive
export DB_USERNAME=uat DB_PASSWORD=uat_local_only
export GEMINI_API_KEY=demo AI_GROQ_ENABLED=false AI_OPENROUTER_ENABLED=false
export AI_ADAPTIVE_LEARNING_ENABLED=true
java --enable-preview -jar taskpilot-app-0.0.1-SNAPSHOT.jar \
  --spring.profiles.active=dev --server.port=18089 \
  --app.cors.allowed-origins=http://127.0.0.1:5179
```

Backend sẵn sàng khi in ra dòng `Started TaskPilotApplication`. Khi khởi động, Flyway tự tạo toàn bộ bảng. Với khóa Gemini giả như trên, trợ lý AI không trả lời được, nhưng phần gợi ý phân công vẫn chạy vì nó tính bằng công thức.

**Bước 3. Nạp dữ liệu mẫu.** Tập lệnh `seed.py` gọi API thật để tạo công việc, xem gợi ý, giao việc và nghiệm thu. Nó chỉ chấp nhận địa chỉ trên máy cá nhân, và chạy mất khoảng hai phút. Mật khẩu do người chạy tự đặt sẽ dùng chung cho mọi tài khoản mẫu.

```
export ADAPTIVE_UAT_PROFILE=adaptive-uat ADAPTIVE_UAT_LOCAL_PASSWORD='...'
export ADAPTIVE_UAT_BACKEND_URL=http://127.0.0.1:18089
export ADAPTIVE_UAT_DB_URL=\
postgresql://uat:uat_local_only@127.0.0.1:55432/taskpilot_uat_adaptive
python tools/uat/adaptive/seed.py --manifest-out manifest.json
```

**Bước 4. Chạy frontend** trong thư mục `taskpilot-frontend`, rồi mở địa chỉ `http://127.0.0.1:5179`.

```
npm ci
VITE_API_PROXY_TARGET=http://127.0.0.1:18089 \
  npx vite --port 5179 --host 127.0.0.1 --strictPort
```

###! C.2. Biến môi trường

Các chức năng khác cần khóa của dịch vụ bên ngoài. {bang:pl-env} liệt kê các biến cần đặt. Khi thiếu một nhóm, chỉ chức năng tương ứng không hoạt động.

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

Kịch bản cần hai cửa sổ trình duyệt, trong đó một cửa sổ ẩn danh. Quản trị viên dùng tài khoản `admin.uat2248@uat.local`, còn người quản lý dùng `pm1.uat2248@uat.local`. Mã dự án, mã quản lý và hai mốc thời gian đều có trong tệp `manifest.json`.

1. **Chưa đủ dữ liệu.** Quản trị viên mở trang `/admin/adaptive`, nhập dự án 1 và quản lý 2. Trang báo mới có 4 trên 20 mẫu.
2. **Không cần thay đổi.** Quản trị viên nhập dự án 3 và quản lý 7, rồi mở đề xuất có sẵn. Người quản lý này luôn nhận gợi ý, nên hệ thống giữ nguyên trọng số.
3. **Trước khi học.** Người quản lý mở `/projects/2/tasks/65` và yêu cầu gợi ý. Người ít việc đứng đầu, vì trọng số mặc định ưu tiên người rảnh.
4. **Học.** Quản trị viên nhập dự án 2 và quản lý 2, điền mốc `cutoffAt` rồi tạo đề xuất. Trên tập học, tỉ lệ đoán đúng người được chọn tăng từ 0/20 lên 20/20.
5. **Kiểm định.** Quản trị viên điền mốc `evalAsOf` rồi đánh giá trên năm mẫu mới. Tỉ lệ này tăng từ 0/5 lên 5/5, và đề xuất được phép phê duyệt.
6. **Phê duyệt và kích hoạt.** Sau khi phê duyệt, gợi ý vẫn chưa đổi. Gợi ý chỉ đổi sau khi quản trị viên kích hoạt.
7. **Sau khi học.** Người quản lý yêu cầu gợi ý lại trên đúng công việc ở bước 3. Lần này người có kỹ năng cao đứng đầu.
8. **Hoàn tác.** Quản trị viên hoàn tác, và gợi ý trở về như ban đầu.

Người trình diễn cần nói rõ đây là dữ liệu mẫu, được dựng để người quản lý luôn chọn người có kỹ năng cao. Kịch bản chứng minh cơ chế chạy đúng, chứ không chứng minh hệ thống giao việc tốt hơn trong thực tế.

###! C.4. Lưu ý khi trình diễn bản triển khai

- Cần mở hệ thống trước vài phút. Nếu Space đang ngủ, backend mất khoảng một phút rưỡi để khởi động.
- Mỗi người nên dùng một tài khoản riêng. Hệ thống chỉ giữ một phiên cho mỗi tài khoản, nên khi đăng nhập ở máy thứ hai, máy thứ nhất sẽ bị đăng xuất.

##! D. Khai báo sử dụng công cụ AI

Phần này nêu rõ nhóm đã dùng công cụ AI vào việc gì, để người đọc phân biệt với phần trợ lý AI là tính năng của TaskPilot.

- **Viết mã.** Nhóm dùng các trợ lý lập trình AI, trong đó có Claude và GitHub Copilot, để hỗ trợ tái cấu trúc, làm RAG, OAuth 2.0, migration, sửa lỗi và viết kiểm thử. Kho mã nguồn có tệp `AGENTS.md` và các bộ hướng dẫn trong thư mục `.agents` để những công cụ này tuân theo quy ước của nhóm.
- **Viết báo cáo.** Nhóm dùng Claude để soạn bản nháp từ mã nguồn và tài liệu của nhóm, vẽ sơ đồ và thực hiện các phép đo ở Chương 5, gồm mô phỏng so sánh hai thuật toán, thí nghiệm về độ trễ mạng, thử tải trò chuyện và đo độ chính xác của RAG. Riêng với phép đo RAG, Claude soạn tài liệu giả định, câu hỏi và đáp án của bộ 60 câu, đồng thời chấm mọi câu trả lời.
- **Sửa lỗi trong ngày 28/12/2026.** Claude viết mã và kiểm thử cho bốn lỗi trả sai mã HTTP, việc gộp bước kiểm tra đăng nhập, thời gian nghỉ của khóa Groq, cách tạo vector của RAG và số đoạn tài liệu mà trợ lý xin.

Mã do công cụ AI viết đi qua cùng quy trình kiểm tra tự động ở Chương 4 như mọi thay đổi khác. Nhóm chịu trách nhiệm về toàn bộ nội dung của báo cáo và mã nguồn.
