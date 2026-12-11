# Xuất báo cáo Đồ án 1 sang Word (.docx)

Thư mục này tạo ra một bản Word chỉnh sửa được từ chính mã nguồn Typst của báo cáo, theo đúng mẫu và quy định trình bày của UIT. Nhờ vậy nội dung chỉ cần viết một lần ở `src/`, còn bản Word được sinh lại bằng một lệnh.

## Cấu trúc

| Đường dẫn | Vai trò |
| --- | --- |
| `build_report_docx.py` | Đọc `src/*.typ`, đổi sang Markdown, gọi Pandoc, rồi gọi hậu xử lý. |
| `report_docx_postprocess.py` | Áp quy định UIT: trang bìa, lề, font, heading tự đánh số, số trang, bảng có viền. |
| `output/` | Bản Word mới nhất đã build sẵn (`DA1_BaoCao_TaskPilot.docx`), để chia sẻ và xem ngay mà không cần cài công cụ. Build lại bằng lệnh bên dưới rồi commit đè lên file này. |
| `template/` | Hai file mẫu của UIT. Phụ lục 2 (mẫu báo cáo) là reference-doc cho Pandoc; Phụ lục 1 (quy định trình bày) chỉ để tham khảo. |
| `diagrams/` | Sơ đồ vẽ lại bằng Mermaid (`src/*.mmd`) và script `render.py` xuất ra PNG. |

Tên file `.mmd` trùng với tên file ảnh gốc trong `src/assets` (ví dụ `ch3_03_system_context`), nên script tự thay ảnh khi có sơ đồ Mermaid tương ứng. Logo và ảnh chụp giao diện được giữ nguyên.

## Cài công cụ (một lần)

```powershell
winget install JohnMacFarlane.Pandoc
winget install Typst.Typst
npm i -g @mermaid-js/mermaid-cli     # cần có Edge hoặc Chrome (hoặc đặt PUPPETEER_EXECUTABLE_PATH)
pip install python-docx pillow
```

Sau khi cài bằng winget, hãy mở terminal mới để PATH có `pandoc` và `typst`. Nếu máy dùng `mise`, script tự gọi `mise` khi không tìm thấy công cụ trên PATH.

## Build

```powershell
python word/diagrams/render.py                      # vẽ lại sơ đồ đã đổi (thêm --force để vẽ lại tất cả)
python word/build_report_docx.py -o build/DA1.docx  # sinh file Word
```

Các tùy chọn của `build_report_docx.py`:

| Tùy chọn | Ý nghĩa |
| --- | --- |
| `-o <file>` | File Word đầu ra (mặc định `build/report.docx`). |
| `--pdf <file>` | Xuất thêm PDF xem thử. Chỉ chạy được khi có Word (Windows) và không dùng `--no-update-fields`. |
| `--no-update-fields` | Không mở Word để điền mục lục. Khi đó nhấn Ctrl+A rồi F9 trong Word để cập nhật. |
| `--no-postprocess` | Bỏ bước áp định dạng UIT, chỉ lấy kết quả thô của Pandoc. |
| `--keep-markdown`, `--markdown <file>` | Giữ file Markdown trung gian (mặc định ở `word/tmp/`). |
| `--reference-doc <file>` | Dùng file mẫu khác thay cho `template/uit_phu_luc_2_mau_bao_cao_do_an.docx`. |

`render.py` luôn vẽ ở độ phân giải gấp 3 (script build dựa vào con số này để tính kích thước ảnh). Đặt biến môi trường `MMDC` nếu `mmdc` không nằm trên PATH. Chạy `render.py taskpilot_erd` sẽ vẽ cả bốn phần `taskpilot_erd__1..4`.

Ghi chú:

- Bước mở Word chỉ có trên Windows và tự dừng sau 15 phút nếu Word bị treo.
- Một hình có nhiều phần (`name__1.mmd`, `name__2.mmd`, ...) được chèn thành nhiều ảnh dưới cùng một chú thích. Ảnh ghép `out/name.png` chỉ để xem nhanh.
- Sửa một sơ đồ: sửa file `.mmd`, chạy lại `render.py`, rồi build lại Word.
- Phần Phụ lục (`src/appendix/`) hiện chưa được đưa vào bản Word.
- `*.docx` bị bỏ qua bởi `.gitignore` (trừ `word/template/`), vì bản Word là sản phẩm sinh ra, không phải nguồn.
- File `template/uit_phu_luc_1_...docx` (quy định trình bày) chỉ để tham khảo, code không đọc nó.

## Độ dài và bố cục bảng

Bản Word dài khoảng 137 trang, trong đó phần nội dung chính (từ Tóm tắt đến hết Chương 5) khoảng 117 trang. Để giữ độ dài này mà vẫn đúng quy định (Times New Roman 13, dãn dòng 1.5 cho văn bản):

- Độ rộng từng cột bảng được tính từ nội dung (`column_widths` trong `report_docx_postprocess.py`): mỗi cột đủ rộng để không cắt đôi từ, phần còn lại chia theo lượng chữ. Bảng lớn (hơn 12 dòng hoặc từ 5 cột) dùng cỡ chữ 11, bảng còn lại dùng 12.
- Khoảng cách trong sequence diagram được nén trong `diagrams/config.json` để sơ đồ thấp hơn mà chữ vẫn đọc được.

## Lưu ý về file mẫu UIT

File mẫu Phụ lục 2 khai báo hai lần các style Heading 1–4, và bản thứ hai trỏ tới một danh sách đánh số không tồn tại, nên Word bỏ đánh số heading. `report_docx_postprocess.py` loại bản trùng và tạo danh sách đa cấp "Chương 1. / 1.1. / 1.1.1." gắn vào Heading 1–4.
