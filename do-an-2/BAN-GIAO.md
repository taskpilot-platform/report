# Bàn giao Đồ án 2 (cập nhật ngày 28/12/2026)

Tệp này giúp bạn, hoặc một trợ lý AI ở máy khác, làm tiếp Đồ án 2 mà không cần đọc lại các cuộc trò chuyện cũ. Muốn biết cách dựng lại báo cáo và chạy lại phép đo thì đọc [README.md](README.md).

**Câu mở đầu gợi ý khi dùng trợ lý AI ở chỗ khác:**

> Đọc `do-an-2/BAN-GIAO.md` và `do-an-2/README.md` trong kho `taskpilot-platform/report`, sau đó giúp mình: …

## 1. Tình trạng hiện tại

Báo cáo đã viết xong cả sáu chương, phần tóm tắt và phụ lục. Bản Word và PDF nằm ngay trong thư mục này.

Backend trên nhánh `main` đã có mọi bản sửa ở mục 2 và đã được triển khai lên hệ thống thật. Frontend không thay đổi.

## 2. Những gì đã sửa ngày 28/12/2026

| Pull request của kho `taskpilot` | Vấn đề | Kết quả |
|---|---|---|
| [#70](https://github.com/taskpilot-platform/taskpilot/pull/70) | Yêu cầu không hợp lệ bị trả mã 500. Thành viên thường xem được bảng gợi ý phân công | Đúng mã ở 16/16 yêu cầu thử, trước đó là 3/16 |
| [#71](https://github.com/taskpilot-platform/taskpilot/pull/71) | Mỗi yêu cầu phải hỏi cơ sở dữ liệu nhiều lượt chỉ để kiểm tra đăng nhập | Bớt 3 lượt mỗi yêu cầu. Danh sách dự án giảm từ khoảng 1,65 giây xuống 0,96 giây khi độ trễ là 226 ms |
| [#72](https://github.com/taskpilot-platform/taskpilot/pull/72) | Khóa Groq bị cho nghỉ 10 phút dù chỉ cần chờ vài giây | Mô hình chính trả lời được cả 60/60 câu, trước đó là 31/60 |
| [#73](https://github.com/taskpilot-platform/taskpilot/pull/73) | Cách tạo vector chưa theo khuyến nghị của Google | Đoạn chứa đáp án đứng đầu ở 40/48 câu, trước đó là 31/48 |
| [#74](https://github.com/taskpilot-platform/taskpilot/pull/74) | Trợ lý chỉ xin 5 đoạn tài liệu trong khi thiết kế là 6 | Đoạn chứa đáp án tới được trợ lý ở 48/48 câu, trước đó là 47/48. Hỏi lại câu từng sai ba lần thì đúng hai |

Độ chính xác của trợ lý khi hỏi về tài liệu:

| Lần đo | Phiên bản | Bộ câu hỏi | Đúng |
|---|---|---|---|
| 1 | Bản đang triển khai trước khi sửa. Đây là con số chính trong báo cáo | 60 câu tự soạn | 55/60 (91,7%) |
| 2 | Thêm #72 | 60 câu tự soạn | 54/60 (90,0%) |
| 3 | Thêm #73 | 60 câu tự soạn | 57/60 (95,0%) |
| Kiểm tra thêm | Giống lần 3 | 40 câu của UIT-ViQuAD 2.0, do người khác viết | 29/40 (72,5%) |

Chưa có lần đo nào trên cả 60 câu sau khi gộp #74.

## 3. Việc nhóm cần làm hoặc xác nhận

Các việc được xếp theo mức độ quan trọng.

1. **Cập nhật cấu hình máy chủ** theo ghi chú riêng mà Thiện giữ.
2. **Kiểm tra Bảng A.1 về phân công công việc.** Bảng này được suy ra từ lịch sử Git và đề cương, nên có thể chưa đúng với thực tế.
3. **Đọc lại lời cảm ơn và Phụ lục D.** Phụ lục D khai báo nhóm đã dùng công cụ AI vào những việc gì. Hai phần này nói thay cho nhóm nên chỉ nhóm mới xác nhận được.
4. **Báo với giảng viên hướng dẫn về việc đổi thuật toán.** Đề cương ghi Online Gradient Descent, còn hệ thống dùng tìm kiếm lưới. Mục 5.4 của báo cáo giải thích lý do và so sánh hai cách.
5. **Chấm lại vài câu trả lời của trợ lý.** Mọi nhãn chấm đều do Claude ghi. Chỉ cần đọc các tệp `cham-tay*.csv` trong `evidence/danh-gia-rag/`, nhất là những câu bị chấm sai.
6. **Tạo lại vector cho tài liệu đã tải lên từ trước.** Có 14 tài liệu với tổng cộng 786 đoạn đang dùng cách cũ, nên chưa được hưởng lợi từ #73. Người quản lý dự án gọi `POST /api/v1/projects/{projectId}/documents/{documentId}/retry` cho từng tài liệu. Mỗi đoạn tốn một lượt trong hạn mức ngày của Gemini, vì vậy nên chia ra vài ngày.
7. **Họp thử với 4 đến 6 người thật.** Báo cáo chưa có số liệu về chất lượng cuộc họp, và việc này không thể tự động hóa.
8. **Xem các nhánh chưa gộp** ở mục 5 và quyết định gộp hay bỏ.

## 4. Những điểm đã biết nhưng chưa sửa

- **Trợ lý dễ tin vào giả định sai trong câu hỏi.** Với 10 câu bị cố ý đổi một chi tiết, trợ lý chỉ nhận ra 4 câu. Hướng thử đầu tiên là yêu cầu trợ lý đối chiếu giả định của câu hỏi với tài liệu, rồi đo lại bằng cả hai bộ câu hỏi.
- **Kết quả tìm kiếm nhạy với cách viết truy vấn.** Trợ lý tự viết truy vấn, và chỉ khác vài chữ cũng có thể làm mất đoạn cần tìm. Có thể thử tìm thêm bằng nguyên văn câu hỏi, hoặc thêm bước xếp hạng lại (reranking).
- **Backend và cơ sở dữ liệu ở hai châu lục.** Backend chạy ở Mỹ, cơ sở dữ liệu ở Singapore, nên mỗi lượt truy vấn mất khoảng 226 ms. Đây là nguyên nhân chính khiến API chậm. Khi 10 người cùng trong một kênh, người cuối cùng có thể nhận tin nhắn sau hơn 14 giây. Chuyển cả hai về cùng một vùng sẽ có tác dụng hơn mọi chỉnh sửa trong mã.
- **Máy chủ miễn phí ngủ sau 48 giờ không có ai dùng.** Trước buổi bảo vệ, hãy mở hệ thống sớm vài phút để nó khởi động lại.
- **Mỗi tài khoản chỉ có một phiên đăng nhập.** Đăng nhập ở máy khác sẽ làm phiên cũ hết hiệu lực. Đây là thiết kế có chủ đích, trong mã gọi là `REPLACED_BY_LOGIN`.
- **Hai lớp còn dài.** `SmartRoutingService` có 942 dòng và `LiveMeetingRoom.tsx` có 2.254 dòng, nên tách tiếp.

## 5. Các nhánh đã đẩy nhưng chưa gộp

Đây là phần việc làm dở có sẵn trên máy của Thiện trước ngày 28/12/2026. Chúng được đẩy lên để không bị mất, chưa được rà soát hay chạy thử lại.

| Kho | Nhánh | Nội dung |
|---|---|---|
| `report` | `docs/s1-advisor-decisions` | Trạng thái, UAT và kết quả kiểm chứng của Phase 3–4; bản viết lại của skill kiểm tra trước khi triển khai |
| `taskpilot-e2e` | `test/activate-account-after-register` | Tự kích hoạt tài khoản trong cơ sở dữ liệu sau khi đăng ký, vì đăng ký nay phải xác minh email |
| `taskpilot` | `fix/s1-stabilize` | Một commit ngày 26/10/2026 về tài liệu OAuth2 và kiểm thử RAG. Nhánh này cũ hơn `main` nhiều, nên xem kỹ trước khi dùng |

## 6. Quy ước khi viết tiếp báo cáo

- Báo cáo không quá 120 trang, tính cả phụ lục. Phần nội dung chính phải dưới 100 trang theo quy định của trường.
- Sửa trong `src/*.md` rồi dựng lại, không sửa thẳng tệp Word. Số thập phân dùng dấu phẩy, số hàng nghìn dùng dấu chấm.
- Viết câu đầy đủ, dùng ví dụ có tên người như Lan, Minh, An. Giữ các thuật ngữ tiếng Anh quen thuộc và giải thích ở lần đầu xuất hiện.
- Mọi con số ở Chương 5 phải có tập lệnh hoặc kết quả trong `evidence/`. Kết quả không tốt cũng ghi lại, vì mục 5.7 đã nêu rõ giới hạn của từng phép đo.
- Số lượng kiểm thử tính trên mã của #74. Nếu mã thay đổi thì cập nhật Bảng ở mục 5.1, phần tóm tắt và mục tiêu MT1 ở mục 5.6.

## 7. Lưu ý khi chạy hệ thống trên máy

- Tệp `.env` của backend trỏ vào **cơ sở dữ liệu chung của nhóm**. Muốn thử nghiệm thì dùng cơ sở dữ liệu tạm như trong `README.md`, và chạy từ thư mục không có `.env`.
- Mỗi lần gộp vào nhánh `main` của kho `taskpilot`, GitHub tự triển khai lên hệ thống thật.
- Không đưa `.env` hoặc khóa vào Git, vì tất cả các kho của nhóm đều công khai.
