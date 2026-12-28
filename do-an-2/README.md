# Báo cáo Đồ án 2 – TaskPilot

Thư mục này chứa báo cáo Đồ án 2 và mọi thứ cần để dựng lại nó. Nếu bạn làm tiếp phần việc này, hãy đọc [BAN-GIAO.md](BAN-GIAO.md) trước. Tệp đó cho biết việc nào đã xong, việc nào còn lại và nhóm cần xác nhận những gì.

| Đường dẫn | Nội dung |
|---|---|
| `DA2_….docx`, `DA2_….pdf` | Bản báo cáo đã dựng |
| `src/*.md` | Nội dung từng phần của báo cáo |
| `src/tu-viet-tat.txt`, `refs.py`, `formulas.py` | Từ viết tắt, tài liệu tham khảo và công thức |
| `diagrams/` | Mã nguồn sơ đồ (`src/`), tập lệnh vẽ và ảnh đã vẽ (`out/`) |
| `img/` | Ảnh dùng trong báo cáo, ảnh chụp gốc nằm trong `img/raw/` |
| `evidence/` | Tập lệnh và kết quả của các phép đo ở Chương 5 |
| `adaptive-learning/` | Bài phân tích Adaptive Learning ngày 28/12/2026 và ảnh chụp buổi chạy thử |

## Dựng lại bản Word và PDF

Bạn cần Python 3.11 trở lên. Bước cuối cần thêm Microsoft Word trên Windows, vì chỉ Word mới tính được số trang của mục lục.

```bash
pip install python-docx lxml pillow
python -X utf8 build.py
powershell -NoProfile -ExecutionPolicy Bypass -File finish.ps1
```

Lệnh `build.py` tạo tệp .docx từ thư mục `src/`. Sau đó, `finish.ps1` cập nhật mục lục, số hình và số bảng rồi xuất PDF. Lệnh này báo lỗi nếu báo cáo dài quá 120 trang.

> **Lưu ý:** `build.py` ghi đè tệp .docx. Nếu ai đó đã sửa trực tiếp trong Word, hãy chép những chỗ sửa đó vào `src/` trước, nếu không chúng sẽ bị mất.

Khi sửa một sơ đồ trong `diagrams/src/`, bạn chạy `python -X utf8 diagrams/render.py` để vẽ lại. Lệnh này cần Node.js, gói `@mermaid-js/mermaid-cli`, và trình duyệt Edge hoặc Chrome. Những sơ đồ không đổi thì được bỏ qua.

### Cú pháp trong `src/*.md`

Nội dung viết bằng Markdown, có thêm vài ký hiệu riêng:

| Ký hiệu | Ý nghĩa |
|---|---|
| `!bang khóa \| tên bảng \| độ rộng cột` … `!het` | Bảng có đánh số. Dòng đầu là tiêu đề cột, các ô cách nhau bằng dấu `\|` |
| `!hinh khóa \| tệp ảnh \| tên hình \| độ rộng (cm)` | Hình có đánh số |
| `{bang:khóa}`, `{hinh:khóa}` | Nhắc tới bảng hoặc hình, số được điền tự động |
| `[@khóa]` | Trích dẫn một mục trong `refs.py` |

## Đo lại các số liệu ở Chương 5

Mọi phép đo đều chạy trên máy cá nhân với cơ sở dữ liệu tạm, nên không đụng tới dữ liệu chung của nhóm. Bạn cần Docker, JDK 25, Python, Node.js 22 trở lên và mã nguồn backend.

### Chuẩn bị

Mở Git Bash tại thư mục `evidence/do-backend`. Đừng chạy trong kho backend, vì ứng dụng tự đọc tệp `.env` ở thư mục hiện tại và các thư mục cha, mà tệp đó trỏ vào cơ sở dữ liệu chung.

```bash
# 1. Trong kho backend: tạo tệp jar
./mvnw clean package -DskipTests

# 2. Cơ sở dữ liệu tạm. Máy có sẵn lệnh docker thì bỏ "wsl -e" và chạy: export TP_DOCKER=docker
wsl -e docker run -d --name tp-report-db -p 127.0.0.1:55441:5432 \
  -e POSTGRES_DB=tp_report -e POSTGRES_USER=uat -e POSTGRES_PASSWORD=uat_local_only \
  pgvector/pgvector:pg17 -c log_statement=all

# 3. Kho tệp giả lập, để riêng một cửa sổ
python s3_gia.py 19999

# 4. Backend, để riêng một cửa sổ. Chỉ cần --ai và TP_ENV_FILE khi đo RAG
export JAVA_HOME=<thư mục JDK 25> TP_ENV_FILE=<đường dẫn tệp .env của backend>
python -X utf8 chay_be.py <tệp taskpilot-app-0.0.1-SNAPSHOT.jar> 18091 --ai

# 5. Tạo tài khoản dùng để đo và in ra email. Mật khẩu là Mat.khau.thu.2026
export TP_GOC=http://127.0.0.1:18091
python -X utf8 -c "from tp import *; cho_san_sang(); print(nguoi('NguoiDo')['email'])"
```

Đo xong thì tắt hai cửa sổ trên rồi xóa cơ sở dữ liệu tạm bằng lệnh `wsl -e docker rm -f tp-report-db`.

### Từng phép đo

| Mục trong báo cáo | Lệnh, chạy trong thư mục `evidence/` | Kết quả đã lưu |
|---|---|---|
| 5.1.3 Bốn lỗi trả sai mã | `do-backend/`: `python -X utf8 thu_loi.py thu` | `do-backend/ket-qua/yeu-cau-sai-*.txt` |
| 5.3 Độ chính xác của RAG | Xem phần bên dưới | `danh-gia-rag/ket-qua/` |
| 5.4 Mô phỏng học trọng số | `bash chay-mo-phong.sh <tệp jar> <thư mục JDK 25>` | `ket-qua-mo-phong.txt` |
| 5.5.3 Số lượt truy vấn | `do-backend/`: `python -X utf8 dem_sql.py -v` | `do-backend/ket-qua/luot-sql-*.txt` |
| 5.5.3 Thời gian phản hồi | `python -X utf8 do_do_tre.py http://127.0.0.1:18091 6` | `do-backend/ket-qua/do-tre-*.txt` |
| 5.5.4 Tải trò chuyện | `tai-websocket/`: `python -X utf8 chuan_bi.py http://127.0.0.1:18091 100 token.json`, rồi `node do_tai.mjs ws://127.0.0.1:18091 token.json 100 20 1000` | `tai-websocket/ket-qua/` |

Lệnh `do_do_tre.py` cần hai biến `TP_EMAIL` và `TP_MAT_KHAU` của tài khoản vừa tạo.

Muốn giả lập khoảng cách giữa backend và cơ sở dữ liệu, bạn chạy `python tre_mang.py 55442 55441 0.112` trong một cửa sổ riêng. Lệnh này chuyển tiếp kết nối và thêm 112 ms cho mỗi chiều. Sau đó, bạn khởi động lại backend với `--db-cong=55442` rồi đo như trên.

### Độ chính xác của RAG

Thư mục `danh-gia-rag/` có mười tài liệu giả định, 60 câu hỏi kèm đáp án và nhãn chấm của từng lần đo. Nội dung là bịa hoàn toàn, vì vậy bạn có thể gửi chúng cho nhà cung cấp AI mà không lộ thông tin thật. Một lần đo tốn khoảng 100 lượt tạo vector và 60 lượt hỏi mô hình.

```bash
cd danh-gia-rag
sha256sum -c ma-bam.txt        # tài liệu và câu hỏi còn nguyên như lúc đo lần đầu
export TP_URL=http://127.0.0.1:18091 TP_EMAIL=<email vừa tạo> TP_MAT_KHAU=Mat.khau.thu.2026
export TP_LAN=4                # ghi ra tệp riêng, không đè lên kết quả cũ
python -X utf8 chay_danh_gia.py du-an tai-len
python -X utf8 chay_danh_gia.py du-an tim
python -X utf8 chay_danh_gia.py du-an hoi 100 1
python -X utf8 -B cham_diem.py
```

Lệnh `tai-len` tải tài liệu lên và chờ hệ thống lập chỉ mục. Lệnh `tim` chỉ tìm kiếm, còn lệnh `hoi` đặt câu hỏi cho trợ lý và mất khoảng 15 phút. Nếu bị ngắt giữa chừng, bạn chạy lại lệnh `hoi` để tiếp tục từ câu còn thiếu.

Muốn biết trợ lý đã tự viết truy vấn nào và xin bao nhiêu đoạn, bạn chạy `python -X utf8 truy_van_mo_hinh.py lay`. Lệnh này đọc nhật ký của trợ lý trong cơ sở dữ liệu tạm, nên phải chạy trước khi xóa nó.

Máy không tự chấm câu trả lời. Sau khi đo, bạn đọc từng câu rồi ghi nhãn vào tệp `cham-tay-lan<n>.csv` theo mẫu của các lần trước, sau đó chạy `cham_diem.py` để tính tỉ lệ.

### 40 câu của UIT-ViQuAD 2.0

Phép thử này dùng câu hỏi do người khác viết, nên kho không chứa tài liệu và câu hỏi gốc. Kho chỉ có nhãn chấm (`cham-tay-viquad.csv`) và câu trả lời của trợ lý (`ket-qua/viquad-hoi.json`), kèm mã câu hỏi trong bộ dữ liệu.

Muốn đo lại, bạn tải tệp `validation` dạng Parquet của bộ dữ liệu `taidng/UIT-ViQuAD2.0` trên Hugging Face, rồi chạy các lệnh sau trong thư mục `danh-gia-rag/`. Tập lệnh `lay_viquad.py` dùng hạt giống cố định nên luôn rút ra đúng 40 câu cũ. Lệnh này cần thêm gói `pyarrow`.

```bash
python -X utf8 lay_viquad.py <tệp validation.parquet> <thư mục mẫu>
export VIQUAD_DIR=<thư mục mẫu> TP_LAN=4
python -X utf8 chay_danh_gia.py viquad tai-len
python -X utf8 chay_danh_gia.py viquad hoi 100 1
```
