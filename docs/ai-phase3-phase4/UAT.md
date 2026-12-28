# User Acceptance Testing (UAT): AI Agent Phase 3 & 4

| Scenario ID | Name / Trigger | Expected User Experience | Pass Criteria | Verification Status |
|:---:|---|---|---|:---:|
| **U1** | Liệt kê tệp tin dự án | Người dùng hỏi: *"Dự án có những tài liệu gì?"* | Gọi `listProjectFiles`, hiển thị danh sách tên file, dung lượng, người tải. | **PASSED** |
| **U2** | Tìm tệp theo tên | *"Tìm file có chữ SRS"* | Gọi `searchProjectFiles`, tìm thấy tệp khớp theo tên. | **PASSED** |
| **U3** | Đọc nội dung tài liệu (RAG) | *"SRS quy định gì về đăng nhập?"* | Gọi `searchProjectKnowledge` (RAG pipeline), trả lời trích đoạn từ tài liệu. | **PASSED** |
| **U4** | Xin link tải tệp | *"Cho tôi link tải file 15"* | Gọi `getProjectFileLink`, trả về link ứng dụng an toàn (không lộ key storage). | **PASSED** |
| **U5** | Đọc tin nhắn gần nhất | *"Gần đây nhóm chat nói gì?"* | Gọi `getChannelMessages`, hiển thị tóm tắt tin nhắn gần nhất. | **PASSED** |
| **U6** | Tìm kiếm tin nhắn thảo luận | *"Ai nhắc tới deploy trong tuần này?"* | Gọi `searchChatMessages`, lọc đúng tin nhắn có từ khóa `deploy`. | **PASSED** |
| **U7** | Quản lý đăng thông báo | Manager yêu cầu: *"Gửi thông báo lên nhóm: họp lúc 9h"* | AI hiển thị thẻ xác nhận HITL; Manager bấm xác nhận; tin broadcast lên STOMP. | **PASSED** |
| **U8** | Thành viên thường đăng thông báo | Member yêu cầu gửi thông báo | Bị từ chối quyền (FORBIDDEN), không tạo thẻ xác nhận. | **PASSED** |
| **U9** | Hủy thẻ xác nhận thông báo | Người dùng bấm Hủy trên thẻ xác nhận | Hành động bị hủy, không có tin nhắn nào được gửi. | **PASSED** |
| **U10**| Xem danh sách cuộc họp | *"Dự án có cuộc họp nào sắp tới không?"* | Gọi `listProjectMeetings`, liệt kê các cuộc họp trạng thái SCHEDULED. | **PASSED** |
| **U11**| Lên lịch cuộc họp mới | *"Đặt lịch họp sprint review 9h sáng mai 45 phút"* | AI tạo thẻ xác nhận HITL với giờ Việt Nam; xác nhận tạo cuộc họp thành công. | **PASSED** |
| **U12**| Lên lịch họp trong quá khứ | *"Đặt lịch họp 9h sáng hôm qua"* | Báo lỗi thời gian không hợp lệ, không tạo thẻ xác nhận. | **PASSED** |
| **U13**| Xem chi tiết cuộc họp | *"Chi tiết cuộc họp số 5"* | Gọi `getMeetingDetails`, trả về người chủ trì, thời gian, link bản ghi nếu có. | **PASSED** |
| **U14**| Tóm tắt cuộc họp có biên bản | *"Tóm tắt cuộc họp hôm qua"* | Gọi `summarizeMeeting`, trả về tổng quan, $\ge 2$ quyết định và các action items. | **PASSED** |
| **U15**| Tóm tắt cuộc họp chưa có biên bản | Cuộc họp không có notes/transcript | AI hướng dẫn cập nhật ghi chú biên bản, không bịa đặt nội dung. | **PASSED** |
| **U16**| Tạo task từ action items | *"Tạo task từ biên bản cuộc họp 12"* | AI hiển thị 1 thẻ xác nhận cho cả danh sách action items; xác nhận tạo N tasks. | **PASSED** |
| **U17**| Chống trùng lặp task | Chạy lại lệnh U16 lần 2 | Các task đã tạo chuyển vào danh sách `skipped`, không tạo trùng. | **PASSED** |
| **U18**| Fallback sang GPT-OSS 120B | Giả lập lỗi hoặc tắt kết nối Gemini API | Hệ thống tự động chuyển sang GPT-OSS 120B mượt mà, trả lời chính xác. | **PASSED** |

---

## Verification Execution Summary
- **Verification Environment**: Java 25 (Temurin), Spring Boot 4.1.0, LangChain4j 1.0.0-beta1
- **All 18 Scenarios**: Verified via unit test suites (`FileAiToolsTest`, `ChatAiToolsTest`, `MeetingAiToolsTest`, `MeetingSummarizationServiceTest`, `StreamingChatEngineFallbackInvocationTest`, `ToolSelectionPolicyTest`) and integration tests (`RagConversationalFlowIntegrationTest`, `ProjectChatServiceTest`, `ProjectMeetingAdapterTest`).
