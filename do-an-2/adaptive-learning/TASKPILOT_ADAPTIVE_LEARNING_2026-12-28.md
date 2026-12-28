# Adaptive Learning trong TaskPilot: thuật toán, cách demo, khó khăn và nguồn dữ liệu

Ngày 28/12/2026. Bản code đã xem là backend `main` 5aa46d0 và frontend `main` 5737f75, cả hai đều là commit mới nhất
trên GitHub (22/12/2026). Mình chỉ đọc code và chạy thử trên một database tạm, không sửa dòng code nào của dự án.

Mục lục: [1. Tóm tắt](#1-tóm-tắt) · [2. Dùng để làm gì](#2-adaptive-learning-dùng-để-làm-gì) ·
[3. Chạy ra sao](#3-thuật-toán-chạy-ra-sao) · [4. Có phải ML không](#4-có-phải-machine-learning-không) ·
[5. Demo](#5-cách-demo) · [6. Khó khăn](#6-các-khó-khăn) · [7. Dữ liệu](#7-thiếu-dữ-liệu-thì-lấy-ở-đâu) ·
[8. Việc nên làm](#8-việc-nên-làm) · [Phụ lục](#phụ-lục)

## 1. Tóm tắt

- **Thuật toán.** Hệ thống chấm điểm ứng viên bằng một công thức tuyến tính có ba trọng số, rồi dùng **grid search**
  (thử lần lượt 22 bộ trọng số) để tìm bộ khớp nhất với các lựa chọn cũ của người quản lý. Đây là cách học theo đợt,
  không phải Online Gradient Descent như đề cương đã đăng ký.
- **Có phải Machine Learning không.** Có, nhưng rất đơn giản: đây là học có giám sát trên một mô hình tuyến tính, và
  chỉ có một con số thật sự được học.
- **Demo.** Nhóm đã có sẵn script nạp dữ liệu mẫu. Mình đã chạy trọn kịch bản trên máy này, cả API lẫn giao diện, và kết
  quả đúng như mong đợi. Tính năng mặc định đang tắt, nên phải bật cờ trước khi demo (xem mục 5).
- **Khó khăn lớn nhất.** Đề cương và code đang nói về hai thuật toán khác nhau, và dữ liệu thật dùng được để học hiện
  bằng 0.
- **Nguồn dữ liệu.** Nên lấy theo thứ tự: khảo sát người thật chọn người giao việc, dùng chính TaskPilot để quản lý đồ
  án, rồi dùng bộ dữ liệu công khai TAWOS để kiểm tra thuật toán ở quy mô lớn.

## 2. Adaptive Learning dùng để làm gì

Phần này kể bối cảnh, vì các con số ở những phần sau đều dựa vào ví dụ dưới đây.

Khi Lan (quản lý dự án) cần giao một task, TaskPilot chấm điểm từng thành viên rồi gợi ý người có điểm cao nhất. Điểm
dựa trên ba yếu tố:

- **Hợp kỹ năng (fit):** người đó có kỹ năng mà task yêu cầu không, và ở mức mấy.
- **Đang bận (load):** người đó đang có bao nhiêu task chưa xong.
- **Chất lượng trước đây (performance):** các task cũ của người đó được đánh giá ra sao.

Công thức là `điểm = w_fit × fit − w_load × load + w_perf × performance`. Ba trọng số `w` cho biết yếu tố nào quan trọng
hơn. Bộ mặc định, gọi là **baseline**, là 0,23 / 0,65 / 0,12, nghĩa là hệ thống rất ưu tiên người đang rảnh.

Vấn đề là mỗi quản lý có cách giao việc riêng. Ví dụ Lan cần giao một task Java. Minh giỏi Java mức 5/5 nhưng đang có 3
task. An chỉ biết Java mức 2/5 nhưng đang rảnh. Giả sử cả hai chưa có task nào được đánh giá, nên performance cùng là 0,5.
Với baseline, An được 0,235 điểm còn Minh chỉ được 0,046 điểm, nên hệ thống gợi ý An. Tuy nhiên lần nào Lan cũng đổi sang
Minh, vì với Lan thì đúng chuyên môn quan trọng hơn. Adaptive Learning đọc lại những lần đổi như vậy để tìm bộ trọng số
hợp với Lan, nhờ đó lần sau hệ thống gợi ý Minh ngay từ đầu.

## 3. Thuật toán chạy ra sao

Phần này đi từ lúc Lan giao việc đến lúc gợi ý thay đổi.

```
Lan xem gợi ý ──► hệ thống lưu lại điểm của mọi ứng viên lúc đó (snapshot)
      │
Lan nhận gợi ý hoặc đổi sang người khác ──► lưu quyết định (decision)
      │
Người được giao làm xong, một quản lý không phải người làm task duyệt ──► thành 1 mẫu học
      │
Admin chọn một mốc thời gian
      ├─ các mẫu trước mốc (ít nhất 20) ──► TRAIN: thử 22 bộ trọng số
      └─ các mẫu sau mốc   (ít nhất 5)  ──► HOLDOUT: kiểm tra trên dữ liệu chưa dùng để học
      │
Đạt ──► Admin phê duyệt ──► Admin kích hoạt ──► chỉ gợi ý cho Lan trong dự án này thay đổi
```

**Bước 1, gom mẫu.** Một task chỉ thành mẫu học khi đủ các điều kiện: task có khai báo kỹ năng yêu cầu, có ít nhất hai
ứng viên, Lan đã chấp nhận hoặc đổi người ngay trên bảng gợi ý, và task đã được duyệt bởi một quản lý không phải người
làm task đó. Lan được tự duyệt, miễn là Lan không phải người làm. Các task gán tay hoặc bị từ chối gợi ý không được tính.

**Bước 2, tìm trọng số.** Thuật toán giữ nguyên `w_perf` = 0,12. Phần còn lại là 0,88 được chia cho fit và load theo một
con số duy nhất gọi là alpha: `w_fit = 0,88 × alpha` và `w_load = 0,88 × (1 − alpha)`. Nó thử alpha = 0; 0,05; 0,10; …; 1
và cả alpha của baseline (khoảng 0,261), tổng cộng 22 giá trị. Với mỗi giá trị, nó xếp hạng lại ứng viên của từng task cũ
rồi đếm xem người đứng đầu có đúng là người Lan đã chọn không. Tỉ lệ đúng này gọi là **Top-1**.

Nếu nhiều giá trị cho Top-1 bằng nhau, thuật toán chọn giá trị có **MRR** cao hơn. MRR là trung bình của 1 chia cho thứ
hạng của người Lan chọn, nên nó cho biết người đó có nằm gần đầu bảng không. Nếu vẫn bằng nhau, thuật toán lấy bộ trọng
số khác baseline ít nhất.

**Bước 3, kiểm định.** Bộ trọng số mới được thử trên các mẫu sau mốc thời gian. Nó phải đoán đúng nhiều hơn baseline ít
nhất một task và MRR không được giảm thì mới được phép duyệt.

**Bước 4, áp dụng.** Phê duyệt và kích hoạt là hai bước riêng, nên phê duyệt xong thì gợi ý vẫn chưa đổi. Admin có thể
hoàn tác về baseline bất cứ lúc nào. Nếu có lỗi, hệ thống tự quay về baseline.

Với ví dụ của Lan, alpha tăng từ 0,261 lên 0,65 và trọng số mới là 0,572 / 0,308 / 0,12. Khi đó Minh được 0,517 điểm và An
được 0,495 điểm, nên Minh đứng đầu.

LLM không tham gia chấm điểm. Nó chỉ viết câu giải thích đi kèm bảng gợi ý. Lúc chạy thử, mình chặn mọi kết nối ra
ngoài nên LLM không trả lời được, và bảng xếp hạng vẫn chạy bình thường.

## 4. Có phải Machine Learning không

Có. Hệ thống có đủ ba dấu hiệu của Machine Learning: dữ liệu có nhãn (người mà Lan chọn), tham số được ước lượng từ dữ
liệu (alpha), và bước kiểm tra trên dữ liệu chưa thấy. Tên gọi chính xác là **học sở thích, dạng học xếp hạng có giám
sát (preference learning / learning to rank), với mô hình tuyến tính**.

Tuy nhiên nên nói đúng mức khi bảo vệ. Mô hình chỉ học một con số, nên không phải deep learning. Nó học theo từng đợt khi
admin bấm nút, nên cũng không phải online learning.

Câu trả lời gợi ý khi hội đồng hỏi:

> "Đây là học có giám sát ở mức đơn giản. Mô hình là hàm tuyến tính ba đặc trưng, nhãn là người mà quản lý đã chọn, tham
> số được tìm bằng grid search và được kiểm định trên các quyết định mới hơn. Nhóm em chọn mô hình ít tham số vì mỗi quản
> lý chỉ có vài chục quyết định, mô hình lớn hơn sẽ dễ học thuộc lòng (overfitting)."

Nhóm chưa ghi lý do này ở đâu. Đây là cách giải thích mình đề xuất (xem mục 6.1).

## 5. Cách demo

Phần này gồm lệnh chuẩn bị, kịch bản bấm trên màn hình và các lỗi dễ gặp. Demo dùng database tạm và cổng riêng, nên không
đụng đến database chung trên Supabase và các server bạn đang mở.

### 5.1 Chuẩn bị

Mở Git Bash làm **cửa sổ 1**. Lệnh dưới đây tạo database tạm rồi chạy backend có bật Adaptive Learning. Hãy chạy trong
thư mục mới này, vì backend tự đọc file `.env` ở thư mục đang đứng hoặc thư mục cha, mà file `.env` của repo đang trỏ vào
database chung.

```bash
mkdir -p /c/DPTN/taskpilot/adaptive-demo && cd /c/DPTN/taskpilot/adaptive-demo

wsl -e docker run -d --rm --name taskpilot-adaptive-uat -e POSTGRES_DB=taskpilot_uat_adaptive -e POSTGRES_USER=uat -e POSTGRES_PASSWORD=uat_local_only -p 127.0.0.1:55432:5432 pgvector/pgvector:pg17
until wsl -e docker exec taskpilot-adaptive-uat pg_isready -h 127.0.0.1 -U uat -q; do sleep 1; done
wsl -e docker exec taskpilot-adaptive-uat psql -U uat -d taskpilot_uat_adaptive -c "CREATE ROLE anon NOLOGIN" -c "CREATE ROLE authenticated NOLOGIN" -c "ALTER DEFAULT PRIVILEGES GRANT ALL ON TABLES TO anon, authenticated"

DB=jdbc:postgresql://127.0.0.1:55432/taskpilot_uat_adaptive
MSYS2_ARG_CONV_EXCL='*' java --enable-preview -Xmx420m -XX:+UseSerialGC -XX:TieredStopAtLevel=1 -jar 'C:\DPTN\taskpilot\taskpilot\taskpilot-app\target\taskpilot-app-0.0.1-SNAPSHOT.jar' \
 --spring.profiles.active=dev --server.port=18089 --server.address=127.0.0.1 \
 --spring.datasource.url=$DB --spring.datasource.username=uat --spring.datasource.password=uat_local_only \
 --spring.flyway.url=$DB --spring.flyway.user=uat --spring.flyway.password=uat_local_only \
 --ai.adaptive.learning-enabled=true --app.cors.allowed-origins=http://127.0.0.1:5179 \
 --ai.gemini.api-key=demo --ai.groq.enabled=false --ai.openrouter.enabled=false \
 --spring.mail.host=localhost --spring.mail.port=1025 \
 --supabase.s3.endpoint=http://127.0.0.1:19999 --supabase.s3.access-key=x --supabase.s3.secret-key=x --supabase.s3.bucket=x \
 --supabase.s3.public-url=http://127.0.0.1:19999/public --google.drive.folder-id=x
```

Đợi dòng `Started TaskPilotApplication` (khoảng 1 phút trên máy này). File jar đã được build sẵn từ code mới nhất, nếu sau
này code thay đổi thì cần build lại backend trước. Muốn có câu giải thích của AI thì thay `demo` bằng Gemini key thật.

Mở Git Bash khác làm **cửa sổ 2** để nạp dữ liệu mẫu. Script này đi qua đúng luồng API thật: tạo task, xem gợi ý, chọn
người, nộp bài, duyệt. Nó chạy khoảng 2 đến 3 phút.

```bash
cd /c/DPTN/taskpilot/adaptive-demo
printf '@echo off\r\nwsl -e docker exec -i taskpilot-adaptive-uat psql -U uat -d taskpilot_uat_adaptive -tA -v ON_ERROR_STOP=1 -c %%7\r\n' > psql.cmd
PATH="$PWD:$PATH" ADAPTIVE_UAT_PROFILE=adaptive-uat ADAPTIVE_UAT_BACKEND_URL=http://127.0.0.1:18089 ADAPTIVE_UAT_DB_URL=postgresql://uat:uat_local_only@127.0.0.1:55432/taskpilot_uat_adaptive python -B /c/DPTN/taskpilot/taskpilot/tools/uat/adaptive/seed.py --manifest-out manifest.json
```

Mở PowerShell làm **cửa sổ 3** để chạy frontend, sau đó mở http://127.0.0.1:5179.

```powershell
cd C:\DPTN\taskpilot\taskpilot-frontend
$env:VITE_API_BASE_URL='/api'; $env:VITE_API_PROXY_TARGET='http://127.0.0.1:18089'
npx vite build --mode adaptive-uat --outDir node_modules/.cache/taskpilot-adaptive-uat --emptyOutDir
npx vite preview --mode adaptive-uat --outDir node_modules/.cache/taskpilot-adaptive-uat --port 5179 --host 127.0.0.1 --strictPort
```

Tài khoản admin là `admin.uat2248@uat.local`, tài khoản quản lý là `pm1.uat2248@uat.local`, mật khẩu chung là
`LocalUatOnly!2026`. Demo xong thì bấm Ctrl+C ở cửa sổ 1 và 3, rồi chạy `wsl -e docker stop taskpilot-adaptive-uat`.
Container và dữ liệu mẫu sẽ tự xoá.

### 5.2 Kịch bản

Trong dữ liệu mẫu, Lan có tên hiển thị là "PM Improvement Scope", Minh là "Minh Specialist (Fit 5)" và An là "An
Generalist (Low Load)". Nên mở hai cửa sổ trình duyệt, trong đó một cửa sổ ẩn danh, để admin và quản lý cùng đăng nhập.

Trên trang admin, bạn nhập mã dự án và mã quản lý để chọn phạm vi. Với database mới tạo, cả hai lần mình chạy đều ra
các mã sau (nếu khác thì xem trong `manifest.json`):

| Phạm vi | Mã dự án | Mã quản lý |
|---|---|---|
| Chưa đủ dữ liệu | 1 | 2 |
| Học có cải thiện (dự án của Lan) | 2 | 2 |
| Không cần đổi trọng số | 3 | 7 |

1. **Chưa đủ dữ liệu.** Admin mở menu "Chất lượng dữ liệu Adaptive" (Adaptive Quality, địa chỉ `/admin/adaptive`), nhập
   dự án 1 và quản lý 2. Trang báo mới có 4/20 mẫu. Bước này cho thấy hệ thống không học khi thiếu dữ liệu.
2. **Không cần đổi.** Admin nhập dự án 3 và quản lý 7, rồi mở đề xuất có sẵn trong danh sách. Quản lý ở đây luôn nhận gợi
   ý, nên trạng thái là "Không cải thiện" (No Improvement) và trọng số được giữ nguyên.
3. **Trước khi học.** Quản lý mở http://127.0.0.1:5179/projects/2/tasks/65 và bấm "Recommend Assignee". An đứng đầu,
   nguồn trọng số là "Mặc định" (Baseline).

   ![Trước khi học: An đứng đầu, nguồn trọng số là Baseline](adaptive-demo-2026-12-28/03-recommendation-before-activation.png)

4. **Học.** Admin nhập dự án 2 và quản lý 2, điền giá trị `cutoffAt` trong `manifest.json` vào ô mốc cắt rồi bấm "Tạo đề
   xuất" (Generate Proposal). Trọng số đổi từ 0,23/0,65/0,12 sang 0,572/0,308/0,12, và Top-1 trên tập học tăng từ 0/20
   lên 20/20.
5. **Kiểm định.** Admin điền giá trị `evalAsOf` rồi bấm "Đánh giá Holdout" (Evaluate Holdout). Top-1 trên 5 mẫu mới tăng từ
   0/5 lên 5/5, trạng thái chuyển thành "Có thể duyệt" (Reviewable).

   ![Trọng số trước và sau khi học, kèm kết quả kiểm định](adaptive-demo-2026-12-28/02-proposal-weights-metrics.png)

6. **Duyệt rồi kích hoạt.** Admin nhập lý do và bấm "Phê duyệt đề xuất" (Approve Proposal). Lúc này gợi ý vẫn chưa đổi.
   Sau đó admin bấm "Kích hoạt cho phạm vi" (Activate for Scope).
7. **Sau khi học.** Quản lý bấm "Recommend Assignee" lại trên đúng task ở bước 3. Minh đứng đầu, nguồn trọng số là "Thích
   nghi" (Adaptive). Đây là khoảnh khắc chính của buổi demo.

   ![Sau khi học: Minh đứng đầu, nguồn trọng số là Adaptive](adaptive-demo-2026-12-28/05-recommendation-after-activation.png)

8. **Hoàn tác.** Admin nhập lý do và bấm "Hoàn tác phạm vi" (Rollback Scope). Gợi ý quay về An.

Nên nói rõ với người xem rằng đây là dữ liệu mẫu, dùng để chứng minh cơ chế chạy đúng. Dữ liệu này được dựng để Lan luôn
chọn Minh, nên con số 5/5 không chứng minh rằng hệ thống giao việc tốt hơn ngoài thực tế. Thư mục
`adaptive-demo-2026-12-28` có đủ 8 ảnh của kịch bản, có thể dùng dự phòng nếu demo trực tiếp bị lỗi.

### 5.3 Các lỗi dễ gặp trên máy này

- **Nút học bị khoá, trang báo "đang tắt".** Cờ `ai.adaptive.learning-enabled` mặc định là `false`. Backend đang chạy ở
  cổng 8081 của bạn cũng chưa bật cờ này.
- **Đăng nhập ở cổng 5179 bị lỗi 403.** Profile `dev` chỉ cho phép cổng 5173, nên cần tham số
  `--app.cors.allowed-origins` như lệnh ở trên.
- **Script nạp dữ liệu báo không tìm thấy `psql`.** Windows trên máy này chưa cài `psql`, còn `docker exec` gọi từ Windows
  thì không trả về kết quả. File `psql.cmd` một dòng ở trên thay cho cả hai.
- **Gọi nhầm sang backend khác.** File `.env.local` của frontend đang trỏ vào `localhost:8081`, nên phải đặt cả hai biến
  `VITE_...` trước khi build.
- **Người không biết Java lại đứng trên Minh.** Trước khi học, bảng gợi ý xếp cả các quản lý không có kỹ năng Java lên trên
  Minh, vì baseline trừ điểm người bận rất nặng. Hội đồng có thể hỏi điểm này. Câu trả lời là baseline chưa hợp với cách
  giao việc của Lan, và đó chính là lý do cần học.

## 6. Các khó khăn

Phần này xếp theo mức ảnh hưởng đến đồ án, việc cần xử lý trước nằm ở trên.

### 6.1 Đề cương ghi Online Gradient Descent, còn code dùng grid search

Đề cương hứa cập nhật trọng số "theo thời gian thực" sau mỗi lần quản lý chấp nhận hoặc từ chối, bằng Online Gradient
Descent (OGD), với thư viện Apache Commons Math hoặc Smile. Code thì gom đủ 20 mẫu rồi mới học một lần, không dùng OGD và
cũng không dùng hai thư viện đó. Bảng theo dõi tiến độ trong báo cáo của nhóm cũng vẫn ghi là OGD
(xem `report/progress-tracker/PROGRESS_INDEX.md:19`).

Grid search không phải mới đổi gần đây. Bản đầu tiên đã có trong code từ 11/10/2026, và báo cáo Phase 2 ngày 12/10 ghi rõ
là không làm online learning, nhưng không ghi vì sao. Ngày 23/11, nhóm ghi rằng đang chờ giảng viên phản hồi về việc này.
Đến ngày 16/12, nhóm làm xong bản hiện tại, và mô tả PR #68 ngày 20/12 gọi đây là hướng "đã thống nhất" (agreed) mà không
nói thống nhất với ai. Nếu giảng viên chưa đồng ý, hội đồng có thể coi đây là làm sai đề cương (xem
`report/docs/heuristic/PHASE_2_ADAPTIVE_MVP_REPORT.md:41` và `docs/development/remediation/STATUS.md:53`, `75`).

Vì nhóm không ghi lý do, ba lý do dưới đây là do mình suy ra từ code:

- **Chỉ học một con số.** Thử hết 22 giá trị mất rất ít công và tìm được ngay giá trị khớp nhất trong số đó. Nếu dùng OGD
  thì phải chọn thêm learning rate.
- **Không để trọng số tự đổi.** Theo đề cương, OGD đổi trọng số ngay sau mỗi lần Lan bấm, nên một lựa chọn bất thường cũng
  ảnh hưởng đến gợi ý kế tiếp. Khi học theo đợt, hệ thống giữ lại các quyết định mới nhất để kiểm tra, admin duyệt rồi mới
  áp dụng, và hoàn tác được.
- **Ít dữ liệu.** Khi chỉ có vài chục mẫu, mỗi lựa chọn bất thường kéo lệch trọng số nhiều hơn, nên bước kiểm tra càng cần
  thiết. Tuy nhiên đây không phải lý do duy nhất, vì OGD vẫn chạy được từ phản hồi đầu tiên, còn grid search phải chờ đủ
  25 mẫu.

Mình đã mô phỏng 1.000 quản lý giả, mỗi người có 20 quyết định và chọn ngẫu nhiên trong 20% số lần. Với những quản lý có gu
khác baseline, grid search đoán đúng khoảng 96% lựa chọn, còn OGD tốt nhất chỉ được 90 đến 92%. Khi tăng lên 100 quyết
định, grid search vẫn đoán đúng hơn, nên khoảng cách này không chỉ do ít dữ liệu. Đây là phiên bản OGD mình tự viết để so
sánh, nên chỉ dùng làm gợi ý chứ chưa phải kết luận (số liệu ở phụ lục A).

### 6.2 Dữ liệu thật dùng được hiện bằng 0

Database chung có 186 task ở 65 dự án, nhưng chỉ 14 task có khai báo kỹ năng yêu cầu. Task không khai báo kỹ năng thì
không thể thành mẫu học, nên phần lớn task thật bị loại ngay từ đầu.

Database chung cũng có 24 quyết định đã được duyệt ở dự án 405, nhưng không nên dùng chúng, vì hai lý do. Thứ nhất, chúng
được ghi với bộ trọng số cũ 0,45/0,30/0,25. Baseline hiện tại đã khác, nên thuật toán sẽ loại cả 24 dòng, dù trang
Adaptive có thể vẫn đếm chúng là mẫu hợp lệ. Thứ hai, chúng
giống dữ liệu do script tạo ra: thời điểm của mọi dòng đều có cùng phần lẻ `.051337` giây và điểm của các ứng viên lặp lại
theo chu kỳ. Tuy vậy các dòng này lại được đánh dấu là không phải dữ liệu giả (`synthetic = false`). Nếu đưa vào báo cáo
như dữ liệu người dùng thật thì sẽ sai sự thật.

### 6.3 Mỗi mẫu học tốn công và phải đủ 25 mẫu cho từng quản lý trong từng dự án

Mỗi mẫu cần một task đi hết vòng đời từ giao việc đến duyệt. Hệ thống học riêng cho từng cặp quản lý và dự án, nên mẫu của
Lan không dùng được cho quản lý khác, và mẫu của Lan ở dự án A không dùng được cho dự án B.

Mức 20 + 5 mẫu cũng chỉ là tối thiểu. Theo mô phỏng, khi gu của quản lý chỉ hơi khác baseline, bộ trọng số mới chỉ vượt
qua bước kiểm định trong 46% trường hợp. Với 40 mẫu học và 20 mẫu kiểm định, tỉ lệ này tăng lên 90%. Điểm tốt là bước kiểm
định ít khi cho qua nhầm: nếu gu của quản lý giống hệt baseline, chỉ 0,4% trường hợp bị đổi trọng số oan.

### 6.4 Sau khi kích hoạt thì không học tiếp được

Kịch bản: Lan đang dùng bộ trọng số mới và hoàn thành thêm hai task. Admin tạo đề xuất mới để học tiếp.

Kết quả chạy thử: hai task đó bị loại với lý do `NON_BASELINE_WEIGHT_VERSION`, vì thuật toán chỉ nhận các quyết định được
đưa ra khi hệ thống còn dùng baseline. Do đó tên gọi "adaptive" đúng cho lần học đầu tiên, nhưng hệ thống chưa thích nghi
liên tục. Muốn có thêm mẫu mới thì phải hoàn tác về baseline trước.

### 6.5 Mở lại một task là cả bộ trọng số bị huỷ

Kịch bản: bộ trọng số của Lan đang được áp dụng, rồi một task từng dùng để kiểm định bị mở lại.

Kết quả chạy thử: đề xuất chuyển ngay sang "Bị vô hiệu hóa" và gợi ý quay về baseline. Theo code, mở lại một task trong tập
học cũng có kết quả tương tự. Nhóm chủ ý làm vậy để không học từ bằng chứng đã sai. Tuy nhiên trong dự án thật, việc mở lại
task khá bình thường, nên bộ trọng số có thể bị huỷ thường xuyên.

### 6.6 Hệ thống bắt chước quản lý, không tối ưu chất lượng

Nhãn để học là người mà Lan chọn, không phải kết quả công việc. Nếu Lan thiên vị Minh, hệ thống sẽ học luôn sự thiên vị
đó. Điểm chất lượng của task sau khi duyệt chỉ được ghi lại để tham khảo.

Ngoài ra, trọng số của chất lượng trước đây bị giữ cố định, nên quản lý coi trọng chất lượng sẽ không được học đúng. Trong
mô phỏng với một quản lý như vậy, kết quả tốt nhất chỉ đạt 73%, dù đã có 200 mẫu.

## 7. Thiếu dữ liệu thì lấy ở đâu

Phần này xếp theo thứ tự nên làm. Mục tiêu khoảng 60 quyết định cho mỗi quản lý (40 để học, 20 để kiểm định) thay vì 25,
vì lý do ở mục 6.3.

### 7.1 Khảo sát người thật (nhanh nhất)

Chuẩn bị 60 tình huống. Mỗi tình huống mô tả một task và 3 đến 5 ứng viên, kèm mức kỹ năng, số task đang làm và điểm chất
lượng. Người tham gia chỉ cần chọn "bạn giao cho ai". Nên hỏi 10 đến 20 người từng quản lý nhóm, ví dụ trưởng nhóm đồ án
hoặc anh chị đi làm.

Cách này không cần chờ task làm xong, mà vẫn là lựa chọn của người thật. Đổi lại, dữ liệu này không đi qua luồng của ứng
dụng, nên chỉ dùng để đánh giá thuật toán bên ngoài và phải ghi rõ là dữ liệu khảo sát.

### 7.2 Dùng chính TaskPilot để quản lý đồ án (thật nhất)

Từ nay nhóm tạo mọi task của đồ án trên TaskPilot. Mỗi task cần khai báo kỹ năng yêu cầu, người quản lý phải bấm nút gợi ý
rồi mới chọn người, và làm xong thì quản lý vào duyệt. Nên giữ một người làm quản lý trong một dự án để gom đủ mẫu, và giữ
hệ thống ở baseline trong suốt thời gian gom.

### 7.3 Bộ dữ liệu công khai (nhiều nhất)

| | TAWOS | The Public Jira Dataset |
|---|---|---|
| Quy mô | 458.232 issue, 39 dự án | 2,7 triệu issue, 1.822 dự án |
| Dung lượng tải | 0,64 GB (SQL cho MySQL) | 5,81 GB (MongoDB dump) |
| Giấy phép | Apache 2.0, chỉ dùng cho nghiên cứu | CC BY 4.0 |
| Có người được giao và lịch sử thay đổi | Có | Có, tên đã thay bằng mã ẩn danh |
| Tải ở | https://doi.org/10.5522/04/21308124 | https://doi.org/10.5281/zenodo.5882881 |

Nên bắt đầu với TAWOS vì nhỏ hơn và truy vấn được bằng SQL. Các bộ này không có sẵn ba điểm fit, load, performance, nên
phải tự dựng lại từ lịch sử:

- **Người quyết định** là người thực hiện thay đổi assignee trong bảng `Change_Log`. Nên bỏ các lần tự nhận việc, vì đó
  không phải quyết định của quản lý.
- **Người được chọn** là `Assignee_ID` của issue. Nên chỉ lấy các issue được giao đúng một lần, vì TAWOS đã che tên người
  trong lịch sử thay đổi.
- **Load** là số issue đang mở của từng người tại thời điểm giao.
- **Fit** là tỉ lệ issue cũ của người đó thuộc cùng component.
- **Performance** thì không có, nên đặt 0,5 cho mọi người. Thuật toán hiện chỉ học sự đánh đổi giữa fit và load, nên việc
  này không làm sai kết quả xếp hạng.

Mình mới đọc tài liệu mô tả của hai bộ dữ liệu, chưa tải về kiểm tra. Kết quả trên dữ liệu này chỉ cho biết thuật toán học
được sở thích phân công nói chung, không thay được dữ liệu người dùng TaskPilot.

### 7.4 Dữ liệu giả lập (chỉ để demo)

Script `tools/uat/adaptive/seed.py` là đủ cho demo và kiểm thử. Không nên nhờ LLM đóng vai quản lý rồi báo cáo như dữ liệu
thật, vì khi đó hệ thống chỉ học lại thói quen của LLM.

## 8. Việc nên làm

1. **Hỏi lại giảng viên về việc đổi thuật toán**, vì đây là rủi ro lớn nhất khi bảo vệ. Nếu trong nhóm đã có người nhận
   được câu trả lời thì chỉ cần ghi lại.

   Trước khi gửi, hãy hỏi Leminionn, người viết phần này, hai điều: vì sao chọn grid search, và chữ "đã thống nhất" trong
   PR #68 là thống nhất với ai. Lý do trong tin nhắn dưới đây là do mình suy ra, nên cần sửa lại nếu nhóm có lý do khác:

   > Thưa thầy/cô, nhóm em xin xác nhận lại về phần Adaptive Weight Learning. Trong đề cương, nhóm em ghi là dùng Online
   > Gradient Descent và cập nhật ngay sau mỗi phản hồi. Khi làm, nhóm em chuyển sang học theo đợt: gom ít nhất 20 quyết
   > định giao việc đã được duyệt của một quản lý, thử 22 bộ trọng số để tìm bộ khớp nhất với các quyết định đó, kiểm tra
   > lại trên ít nhất 5 quyết định mới hơn, rồi quản trị viên mới kích hoạt. Lý do là mỗi quản lý chỉ có vài chục quyết
   > định, nên cập nhật sau từng phản hồi dễ bị một lựa chọn bất thường kéo lệch, còn cách học theo đợt thì kiểm tra và
   > hoàn tác được. Nhóm em xin phép cập nhật đề cương theo hướng này. Nếu thầy/cô vẫn muốn có Online Gradient Descent,
   > nhóm em sẽ cài thêm để so sánh hai cách ạ.

   Khi giảng viên đồng ý, nhóm sửa đề cương và dòng Đợt 07 trong `PROGRESS_INDEX.md` cho khớp với code.
2. **Làm khảo sát ở mục 7.1**, đồng thời bắt đầu dùng TaskPilot cho task của đồ án theo mục 7.2.
3. **Hỏi trong nhóm ai đã nạp 24 dòng ở dự án 405**, rồi đánh dấu chúng là dữ liệu giả hoặc xoá đi.
4. **Chạy thử TAWOS** nếu báo cáo cần một thí nghiệm có nhiều dữ liệu.

## Phụ lục

### A. Số liệu mô phỏng

Mình gọi trực tiếp các class thật của dự án (`AdaptiveGridSearch`, `AdaptiveEvaluationService`, `ProjectCandidateScorer`),
chỉ có quản lý và ứng viên là giả lập. Mỗi task có 5 ứng viên với điểm ngẫu nhiên. Mỗi quản lý chọn theo một bộ trọng số
riêng, nhưng 20% số lần chọn ngẫu nhiên.

Tỉ lệ bộ trọng số mới vượt qua bước kiểm định (2.000 quản lý mỗi ô):

| Gu của quản lý | 20 học + 5 kiểm định | 40 + 20 | 100 + 20 |
|---|---|---|---|
| Giống baseline (cho qua là nhầm) | 0,4% | 0,2% | 0,1% |
| Hơi khác (alpha 0,40) | 46,0% | 90,3% | 93,1% |
| Rất khác (alpha 0,65) | 82,9% | 99,8% | 99,9% |

Tỉ lệ đoán đúng lựa chọn trên 400 task mới (1.000 quản lý mỗi ô). Cột OGD lấy kết quả tốt nhất trong bốn learning rate
0,003; 0,01; 0,03; 0,1:

| Gu của quản lý | Số mẫu | Baseline | Grid search | OGD tốt nhất |
|---|---|---|---|---|
| Giống baseline | 20 | 100% | 97,9% | 98,8% |
| Hơi khác | 20 | 82,9% | 96,2% | 92,1% |
| Rất khác | 20 | 57,6% | 96,1% | 89,8% |
| Giống baseline | 100 | 100% | 99,8% | 98,6% |
| Hơi khác | 100 | 82,8% | 99,9% | 95,5% |
| Rất khác | 100 | 57,5% | 99,8% | 93,4% |

### B. Vị trí trong code

| Nội dung | File |
|---|---|
| Grid search và cách xử lý khi bằng điểm | `taskpilot-ai/.../adaptive/training/AdaptiveGridSearch.java:144-154`, `189-207` |
| Công thức chấm điểm | `taskpilot-ai/.../adaptive/scoring/ProjectCandidateScorer.java:20`, `45-47` |
| Cách tính fit và load | `taskpilot-ai/.../service/AutoAssignmentService.java:344`, `370-389`; `heuristic/NormalizedScores.java:11` |
| Số mẫu tối thiểu | `taskpilot-ai/.../adaptive/training/AdaptiveTrainingDataset.java:36-38` |
| Điều kiện vượt kiểm định | `taskpilot-ai/.../adaptive/training/AdaptiveEvaluationService.java:118-147` |
| Loại quyết định không dùng baseline hiện tại | `taskpilot-ai/.../adaptive/training/AdaptiveTrainingDatasetBuilder.java:291-305` |
| Ai được duyệt task | `taskpilot-projects/.../tasks/service/TaskWorkflowService.java:735-743` |
| Trọng số baseline | `taskpilot-app/src/main/resources/db/reconciled/V41__reviewed_schema_baseline.sql:1129` |
| Cờ bật tính năng | `taskpilot-app/src/main/resources/application.yml`, mục `ai.adaptive` |
| Danh sách cổng được phép gọi | `taskpilot-app/src/main/resources/application-dev.yml:44` |

### C. Đã kiểm chứng tới đâu

- **Đã chạy thật trên máy này:** toàn bộ kịch bản ở mục 5 qua API, bài test giao diện có sẵn của nhóm trên backend thật
  (đạt 1/1, có 8 ảnh chụp), và hai tình huống ở mục 6.4 và 6.5. Các lệnh ở mục 5.1 đã chạy với cùng tham số. Sau đó mình đã
  tắt backend tạm, xoá database tạm và bản build tạm.
- **Đã truy vấn thật, chỉ đọc:** các con số về database chung ở mục 6.2. Riêng kết luận 24 dòng sẽ bị loại là do mình chạy
  đoạn code so khớp baseline của dự án trên bộ trọng số của chúng, chưa bấm thử trên database chung.
- **Chỉ mô phỏng:** các tỉ lệ ở mục 6.1, 6.3, 6.6 và phụ lục A.
- **Chưa làm:** chưa chạy lại toàn bộ test của dự án (con số 891 test backend và 256 test frontend là do nhóm ghi trong
  `STATUS.md`), chưa tải hai bộ dữ liệu công khai.

### D. Phát hiện ngoài lề: 12 bảng trên Supabase đang tắt Row Level Security

Khi đọc database chung, mình thấy 12 bảng trong schema `public` đang tắt Row Level Security, trong khi role `anon` và
`authenticated` có toàn quyền đọc, sửa, xoá. Trong số đó có `project_chat_messages`, `user_identities`, `project_files` và
`project_meeting_recordings`. Nếu Data API của Supabase đang bật, người có anon key của dự án có thể đọc và sửa các bảng
này mà không cần qua backend.

Frontend không gọi thẳng Supabase, nên anon key không bị lộ qua giao diện web. Mình chưa kiểm tra Data API có đang bật hay
không. Vì backend kết nối thẳng vào Postgres, cách xử lý gọn nhất có thể là tắt Data API trong phần cài đặt của Supabase,
hoặc bật Row Level Security cho 12 bảng này.
