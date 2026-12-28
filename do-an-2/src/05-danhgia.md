# Kiểm thử và đánh giá

Chương này trả lời ba câu hỏi: hệ thống có chạy đúng không, kết quả đạt đến đâu so với mục tiêu, và nội dung nào chưa được kiểm chứng. Mỗi con số đều kèm điều kiện đo, vì phần lớn dữ liệu trên hệ thống hiện nay do nhóm tạo ra trong lúc phát triển và thử nghiệm. Chương trình đo và dữ liệu thô nằm trong thư mục `do-an-2/evidence` của kho `report`, để người khác chạy lại và kiểm tra được.

## Kiểm thử chức năng

### Các mức kiểm thử

Mỗi mức kiểm thử phát hiện một loại lỗi khác nhau, nên nhóm kết hợp bốn mức:

- **Kiểm thử đơn vị** kiểm tra từng lớp hoặc từng thành phần giao diện riêng lẻ. Mức này chạy nhanh và không cần mạng.
- **Kiểm thử tích hợp** chạy với PostgreSQL thật trong container. Mức này cần thiết vì hàng đợi, khóa dòng và tìm kiếm vector phụ thuộc vào cách cơ sở dữ liệu hoạt động, không thể thay bằng đối tượng giả.
- **Kiểm thử trên trình duyệt** dùng Playwright để điều khiển Chromium như một người dùng. API được giả lập để kết quả ổn định.
- **Kiểm thử với backend thật** gọi API của hệ thống đang chạy, nhằm tìm những lỗi mà API giả lập che mất.

### Kết quả

{bang:test} tổng hợp lần chạy gần nhất của từng bộ kiểm thử, theo nhật ký kiểm thử của nhóm.

!bang test | Kết quả các bộ kiểm thử | 2.6 6.0 1.4 2.8 2.7
Bộ kiểm thử | Phạm vi | Số ca | Kết quả | Ngày
Backend | 173 lớp kiểm thử ở sáu module, gồm cả tích hợp với PostgreSQL | 915 | Đạt 915 | 28/12/2026
Migration | Tạo mới và nâng cấp cơ sở dữ liệu | 34 | Đạt 34 | 22/12/2026
Frontend | Thành phần giao diện và xử lý dữ liệu | 256 | Đạt 256 | 22/12/2026
Trình duyệt | Thao tác trên Chromium với API giả lập, mỗi ca chạy hai lần | 181 | Đạt 181 | 22/12/2026
Backend thật | Bảy nhóm chức năng và sáu hành trình nối nhiều chức năng | 212 | Tìm được 10 lỗi | 04/11/2026
!het

Trong 915 ca backend, module `ai` có 334 ca, `app` 182, `projects` 164, `infrastructure` 130, `users` 56 và `contracts` 49. Module `ai` có nhiều ca nhất vì đây là phần được tái cấu trúc, đồng thời là phần có hành vi khó đoán nhất. GitHub Actions chạy lại toàn bộ kiểm thử backend cho mỗi pull request.

### Lỗi tìm được khi kiểm thử với backend thật

Bộ kiểm thử này được viết vào đầu tháng 11/2026, khi các chức năng chính đã hoàn thành. Ngoài 212 kịch bản ở trên, bộ này còn 12 ca đối chiếu trực tiếp cơ sở dữ liệu. Các ca đó tự bỏ qua khi máy chạy không kết nối được tới cơ sở dữ liệu, nên báo cáo không tính vào kết quả.

Lỗi DEF-005 là ví dụ cho loại lỗi mà các mức kiểm thử trước đã bỏ sót.

**Kịch bản.** An đã có tài khoản với email `an@example.com`. Sau đó có người đăng ký bằng `An@Example.com`.

**Đúng ra.** Với hầu hết nhà cung cấp, hai địa chỉ này thuộc cùng một hộp thư, nên lần đăng ký sau phải bị từ chối.

**Thực tế.** Hệ thống so sánh có phân biệt chữ hoa và chữ thường nên tạo thêm tài khoản thứ hai. Nhóm sửa bằng cách đưa email về chữ thường trước khi xử lý, đồng thời thêm chỉ mục duy nhất trên email đã chuẩn hóa. Nhờ chỉ mục này, cơ sở dữ liệu vẫn chặn được khi mã nguồn bỏ sót một đường xử lý nào đó.

**Đã kiểm chứng.** Mã nguồn hiện tại có đủ hai lớp bảo vệ trên.

{bang:loi} liệt kê mười lỗi và tình trạng của chúng ngày 28/12/2026. Bản sửa đầu tiên được gộp ngày 09/11 nhưng phải hoàn tác ngay trong ngày, vì nó chứa một migration xung đột với lịch sử của cơ sở dữ liệu chung. Sáu lỗi được sửa lại trong đợt rà soát sau đó. Bốn lỗi còn lại bị bỏ sót cho đến khi nhóm đối chiếu với mã nguồn, và được sửa trong ngày 28/12.

!bang loi | Mười lỗi tìm được khi kiểm thử với backend thật | 2.0 5.9 3.2 4.4
Mã | Tình huống | Trước khi sửa | Ngày 28/12/2026
DEF-001 | Làm mới phiên đăng nhập | Lỗi 500 | Đã sửa
DEF-002 | Người ngoài dự án xin gợi ý phân công | Lỗi 500 | Đã sửa, trả 403
DEF-003 | Kho tệp chính gặp sự cố khi đang tải tệp lên | Lỗi 500 | Đã sửa, tự chuyển sang kho còn lại
DEF-004 | Gửi yêu cầu tải tệp nhưng không kèm tệp | Lỗi 500 | Đã sửa, trả 400
DEF-005 | Đăng ký trùng email nhưng khác chữ hoa | Tạo thêm tài khoản | Đã sửa
DEF-006 | Giao việc cho người không thuộc dự án | Vẫn giao được | Đã sửa
DEF-007 | Gửi một trạng thái công việc không tồn tại | Lỗi 500 | Đã sửa, trả 400
DEF-008 | Đính kèm vào tin nhắn một tệp không tồn tại | Lỗi 500 | Đã sửa, trả 404
DEF-009 | Tài khoản đã bị khóa đăng nhập lại | Không báo đúng lý do | Đã sửa, trả 403
DEF-010 | Mở phiên trò chuyện AI của người khác | Lỗi 500 | Đã sửa, trả 404
!het

Bốn lỗi bị bỏ sót là DEF-002, DEF-004, DEF-007 và DEF-010. Ba lỗi sau có cùng một dạng: yêu cầu không hợp lệ vẫn bị từ chối và không làm lộ dữ liệu, nhưng máy chủ trả mã 500 như thể có sự cố nội bộ. Người dùng ít gặp chúng vì giao diện không gửi những yêu cầu như vậy. Tuy nhiên, nhật ký bị lẫn nhiều báo động giả nên khó nhận ra sự cố thật. Riêng DEF-002 trước đó mới được sửa một nửa. Người ngoài dự án đã bị từ chối, nhưng thành viên thường vẫn xem được bảng gợi ý, dù thiết kế chỉ dành chức năng này cho người quản lý.

Để kiểm chứng, nhóm gửi cùng 16 yêu cầu tới phiên bản trước và phiên bản sau khi sửa. Các yêu cầu này gồm bốn lỗi trên và những yêu cầu sai có cùng dạng. Phiên bản trước trả đúng mã ở 3 yêu cầu, còn phiên bản sau trả đúng cả 16.

## Kết quả tái cấu trúc module AI

Mục này kiểm tra mục tiêu MT1 bằng cách so sánh mã nguồn trước và sau khi tách. Mốc trước là phiên bản ngày 28/07/2026, khi nhóm chưa bắt đầu Đồ án 2.

!bang tach | Mã nguồn trước và sau khi tái cấu trúc | 6.3 4.0 5.2
Nội dung | Ngày 28/07/2026 | Ngày 22/12/2026
Lớp `AiStreamingService` | 3.527 dòng | 187 dòng
Lớp dài nhất trong luồng hội thoại | 3.527 dòng | 1.273 dòng (`StreamingChatEngine`)
Lớp `TaskPilotAiTools` | 2.155 dòng | 950 dòng, chuyển việc cho 12 lớp
Số hàm mô hình được gọi | 68 | 85
Trang trò chuyện AI trên frontend | 3.352 dòng | 489 dòng, tách thành 16 tệp
Số tệp kiểm thử backend | 3 | 180
!het

Tổng số dòng không giảm, vì phần xử lý được chuyển sang nơi khác chứ không bị xóa. Lợi ích thật nằm ở chỗ từng phần nhỏ kiểm thử được riêng. Trước đây, muốn kiểm tra cách chọn mô hình dự phòng thì phải dựng cả luồng hội thoại. Hiện nay, ca kiểm thử chỉ cần gọi `CandidateChainBuilder`. Cũng nhờ vậy, lỗi tin nhắn trống ở Chương 4 được tái hiện bằng kiểm thử tự động trước khi sửa.

Việc tách chưa hoàn tất. Lớp `SmartRoutingService` còn 942 dòng, và ở frontend, thành phần phòng họp `LiveMeetingRoom.tsx` dài 2.254 dòng. Đây là hai nơi cần được tách tiếp.

## Đánh giá phân hệ RAG

Đề cương đặt mục tiêu trợ lý trả lời đúng ít nhất 80% câu hỏi về tài liệu của dự án. Mục này cho biết tài liệu được nạp nhanh đến đâu, trợ lý trả lời đúng bao nhiêu phần trăm, và vì sao có câu trả lời sai.

### Thời gian nạp tài liệu

Nhóm lấy số liệu từ hệ thống đang triển khai, tính từ lúc tải tệp lên đến lúc tài liệu sẵn sàng. Trong tháng 12/2026, ba tài liệu có 18, 19 và 31 đoạn cần từ 9,0 đến 9,9 giây. Tài liệu lớn nhất là một tệp Word hơn 11 MB, được chia thành 543 đoạn. Tài liệu này cần khoảng 19,5 giờ và phải nhận xử lý lại 19 lần. Nhiều khả năng nguyên nhân là hạn ngạch ngày của gói miễn phí đã hết, vì nhóm thử nghiệm nhiều tài liệu trong cùng ngày. Nhờ các đoạn đã có vector được giữ lại giữa các lần, tài liệu cuối cùng vẫn hoàn tất.

### Cách đo độ chính xác

Muốn biết một câu trả lời đúng hay sai thì phải biết trước đáp án. Vì vậy, phép đo dùng mười tài liệu giả định về dự án phần mềm “Thư viện Sao Mai”, gồm đặc tả, thiết kế, quy trình làm việc, biên bản họp, kế hoạch kiểm thử, sổ rủi ro và một số tài liệu khác. Các tài liệu có đủ ba định dạng Word, PDF và Markdown. Nội dung hoàn toàn mới nên mô hình không thể nhớ sẵn đáp án, và không có tài liệu thật nào bị gửi cho nhà cung cấp AI.

Bộ câu hỏi có 60 câu, mỗi câu ghi sẵn đáp án và tài liệu nguồn:

- **48 câu có đáp án trong tài liệu.** Có câu chỉ hỏi một ý, có câu dùng cách nói khác hẳn tài liệu, có câu phải ghép thông tin từ nhiều đoạn, và có câu hỏi về một quy định đã thay đổi theo thời gian.
- **12 câu không có đáp án trong tài liệu.** Nhóm câu này kiểm tra xem trợ lý có nói rõ là không tìm thấy, hay tự bịa ra câu trả lời.

Trong đó, 20 câu được dùng để điều chỉnh hệ thống, còn 40 câu chỉ dùng để đánh giá. Tài liệu và câu hỏi được chốt trước lần đo đầu tiên. Mã băm của chúng được lưu lại, nhờ vậy ai cũng kiểm tra được rằng không câu nào bị sửa sau khi có kết quả.

Backend chạy trên máy cá nhân và gọi mô hình thật của Groq và Google. Mỗi câu được hỏi trong một phiên trò chuyện mới, qua đúng API mà giao diện dùng. Mọi câu trả lời đều được đọc và so với đáp án. Câu trả lời chỉ được tính là đúng khi đủ ý và không kèm chi tiết sai.

### Độ chính xác đo được

Phép đo được thực hiện ba lần. Lần 1 dùng phiên bản đang triển khai vào ngày 28/12/2026. Lần 1 cho thấy hai lỗi của hệ thống, nên nhóm sửa từng lỗi rồi đo lại: lần 2 sau khi sửa lỗi về khóa Groq, lần 3 sau khi sửa thêm lỗi về cách tạo vector. Phần tiếp theo giải thích hai lỗi này.

!bang rag-kq | Số câu trả lời đúng của trợ lý trong ba lần đo | 4.7 1.7 3.0 3.0 3.1
Nhóm câu hỏi | Số câu | Lần 1 | Lần 2 | Lần 3
Có đáp án trong tài liệu | 48 | 44 | 43 | 45
Không có đáp án trong tài liệu | 12 | 11 | 11 | 12
Tất cả | 60 | 55 (91,7%) | 54 (90,0%) | 57 (95,0%)
Riêng phần đánh giá | 40 | 36 (90,0%) | 35 (87,5%) | 37 (92,5%)
!het

Cả ba lần đo trong {bang:rag-kq} đều vượt mức 80%. Con số quan trọng nhất là của lần 1, vì khi đó chưa có gì được điều chỉnh theo bộ câu hỏi. Do chỉ có 60 câu, tỉ lệ thật có thể lệch so với tỉ lệ đo được. Với độ tin cậy 95%, tỉ lệ của lần 1 nằm trong khoảng từ 81,9% đến 96,4%. Cận dưới vẫn cao hơn 80%, nên nhóm kết luận mục tiêu đã đạt trên bộ câu hỏi này.

### Vì sao trợ lý trả lời sai

Ba trong năm câu sai ở lần 1 có chung một nguyên nhân: đoạn văn bản chứa đáp án không nằm trong các đoạn được đưa cho mô hình. Câu hỏi sau đây là một ví dụ.

**Kịch bản.** An hỏi: “Hiện tại thẻ phổ thông được mượn tối đa mấy cuốn?”. Đặc tả ban đầu ghi 5 cuốn, nhưng cuộc họp ngày 19/10 đã quyết định tăng lên 7 cuốn.

**Đúng ra.** Trợ lý phải trả lời 7 cuốn, vì biên bản họp ghi rõ quyết định này thay cho con số trong đặc tả.

**Thực tế.** Ở lần 1 và lần 2, trợ lý trả lời 5 cuốn. Khi tìm kiếm, đoạn trong biên bản họp chỉ đứng thứ 11, nên mô hình không hề đọc được nó. Nguyên nhân là cách tạo vector. Google khuyến nghị viết nhiệm vụ ngay trong văn bản khi dùng `gemini-embedding-2`: đoạn tài liệu cần có tiêu đề ở trước, còn câu hỏi cần có phần mô tả nhiệm vụ ở trước [@gemini-emb]. TaskPilot chỉ gửi văn bản thô, nên vector của đoạn này không mang thông tin nó thuộc biên bản họp.

**Cách sửa.** Nhóm thử nhiều cách viết trên phần câu hỏi điều chỉnh, chọn cách tốt nhất, rồi kiểm tra lại trên phần đánh giá. {bang:rag-tim} so sánh kết quả khi tìm bằng nguyên văn câu hỏi. Sau khi sửa, câu nào có đáp án cũng tìm được đoạn chứa đáp án.

!bang rag-tim | Vị trí của đoạn chứa đáp án khi tìm kiếm, tính trên 48 câu | 7.5 3.6 4.4
Tài liệu được nạp bằng | Đứng đầu | Nằm trong sáu đoạn được chọn
Cách cũ, gửi văn bản thô | 31 câu | 45 câu
Một nửa cách cũ, một nửa cách mới | 29 câu | 45 câu
Cách mới, có tiêu đề và nhiệm vụ | 40 câu | 48 câu
!het

Dòng giữa của bảng là lưu ý khi triển khai. Nếu một dự án có cả tài liệu cũ lẫn tài liệu mới, việc tìm kiếm không tốt lên. Vì vậy, người quản lý cần cho hệ thống tạo lại vector của các tài liệu đã nạp từ trước.

**Đã kiểm chứng.** Ở lần 3, đoạn trong biên bản họp được tìm thấy và trợ lý trả lời đúng là 7 cuốn. Tuy nhiên, khi An hỏi gộp cả ba loại thẻ, trợ lý có nhắc tới quyết định tăng lên 7 cuốn nhưng vẫn kết luận là 5, vì đặc tả chưa được sửa theo. Như vậy, cách sửa này giúp tìm đúng đoạn, còn việc chọn giữa hai con số mâu thuẫn vẫn phụ thuộc vào mô hình.

Lần 3 còn làm lộ một lỗi khác, qua câu hỏi sau.

**Kịch bản.** An hỏi: “Lỗi phiếu mượn bị trùng sau khi có mạng trở lại đã sửa xong chưa, khi nào?”. Sổ rủi ro ghi rằng Long đã sửa ngày 19/11 và Bảo kiểm tra lại ngày 20/11.

**Đúng ra.** Trợ lý phải nhận được đoạn này, vì nó đứng thứ sáu khi tìm kiếm và hệ thống được thiết kế để đưa sáu đoạn cho mô hình.

**Thực tế.** Trợ lý chỉ xin năm đoạn, nên trả lời rằng lỗi mới được giao cho Long. Nguyên nhân là phần mô tả của hàm tìm kiếm ghi số mặc định là 5, còn mã nguồn dùng 6. Mô hình chỉ đọc được phần mô tả, và làm theo con số đó ở cả 60 câu của lần 3.

**Đã kiểm chứng.** Nhóm cho hai nơi dùng chung một hằng số, rồi hỏi lại câu này ba lần. Cả ba lần trợ lý đều xin sáu đoạn, nhưng chỉ trả lời đúng hai lần. Ở lần còn lại, trợ lý tự viết truy vấn khác đi vài chữ, và đoạn cần tìm lại rơi khỏi nhóm sáu đoạn. Như vậy, kết quả vẫn phụ thuộc vào cách mô hình đặt truy vấn. Nhóm không đo lại cả 60 câu sau lần sửa này.

### Hai điều khác mà phép đo cho thấy

**Khóa Groq bị loại lâu hơn cần thiết.** Ở lần 1, từ câu 10 đến câu 38, trợ lý phải chuyển từ Groq sang Gemini. Groq giới hạn số token mỗi phút, và mỗi khi từ chối đều cho biết cần chờ bao lâu, thường chỉ vài giây. Backend bỏ qua thông tin này và cho khóa nghỉ 10 phút, nên cả tám khóa lần lượt bị loại. Nhóm sửa để backend chờ đúng thời gian mà Groq yêu cầu. Nhờ vậy, ở lần 2, mô hình `gpt-oss-120b` trả lời được cả 60 câu, và một nửa số câu xong trong 2,1 giây.

**Ngưỡng 0,40 không lọc được đoạn lạc đề.** Trong mọi lần tìm kiếm, đoạn kém liên quan nhất vẫn có độ tương đồng từ 0,47 trở lên. Với 12 câu không có đáp án, đoạn đứng đầu đạt từ 0,59 đến 0,70, chồng lên khoảng 0,58 đến 0,83 của các câu có đáp án. Sau khi sửa cách tạo vector, hai khoảng này vẫn chồng lên nhau. Do đó, không có ngưỡng nào tách được hai nhóm, và việc từ chối đúng lúc phụ thuộc vào mô hình ngôn ngữ. Mô hình làm đúng 11 trong 12 câu ở lần 1. Câu sai hỏi về cuộc khảo sát lần hai: tài liệu ghi rằng khảo sát này chưa được thực hiện, nhưng trợ lý lại lấy số liệu của lần thứ nhất để trả lời.

### Kiểm tra thêm bằng câu hỏi do người khác viết

Bộ 60 câu do Claude soạn, nên có thể vô tình dễ với trợ lý. Để kiểm tra điều này, nhóm dùng thêm 40 câu từ UIT-ViQuAD 2.0, một bộ dữ liệu đọc hiểu tiếng Việt do con người viết [@viquad]. Các câu được rút ngẫu nhiên từ 11 bài Wikipedia và đặt cho phiên bản của lần 3. Trong đó có 10 câu mà người viết cố ý đổi một chi tiết, khiến bài viết không còn đáp án.

!bang viquad | Kết quả trên 40 câu của UIT-ViQuAD 2.0 | 8.7 2.6 4.2
Nhóm câu hỏi | Số câu | Trả lời đúng
Có đáp án trong bài viết | 30 | 25 (83,3%)
Bị đổi chi tiết nên không có đáp án | 10 | 4 (40,0%)
Tất cả | 40 | 29 (72,5%)
!het

Theo {bang:viquad}, trợ lý đúng 83,3% ở nhóm câu có đáp án, trong khi cùng phiên bản này đạt 93,8% trên bộ tự soạn. Điểm yếu rõ nhất nằm ở nhóm thứ hai. Chẳng hạn, có câu hỏi người tị nạn ở Uganda tham gia đông đảo vào ngành kinh tế nào. Bài viết chỉ nói nông nghiệp thu hút 80% lao động của cả nước, không nhắc tới việc làm của người tị nạn, nhưng trợ lý vẫn trả lời là nông nghiệp. Trong sáu câu sai của nhóm này, ba câu là do trợ lý suy diễn như vậy. Ở ba câu còn lại, trợ lý nêu thông tin đúng trong bài nhưng không báo rằng câu hỏi đã sai.

Như vậy, trợ lý tìm thông tin khá tốt nhưng dễ tin vào giả định sai trong câu hỏi. Khi câu trả lời quan trọng, người dùng nên mở tài liệu được trích dẫn để kiểm tra lại. Phép thử này nhỏ, và mô hình có thể đã biết sẵn một phần nội dung Wikipedia, nên các con số chỉ có giá trị tham khảo.

### Giới hạn của phép đo

Bộ tài liệu chỉ có 38 đoạn và được viết gọn gàng. Một dự án lâu năm có thể có hàng nghìn đoạn lặp lại hoặc mâu thuẫn nhau, nên tỉ lệ đúng có thể thấp hơn. Ngoài ra, tài liệu, câu hỏi và đáp án của bộ 60 câu đều do Claude soạn theo yêu cầu của nhóm, và Claude cũng là bên chấm câu trả lời của cả hai bộ theo tiêu chí ở trên. Toàn bộ câu trả lời và lý do chấm được lưu lại, nhưng nhóm chưa chấm lại một cách độc lập.

## Đánh giá gợi ý thích ứng

Mục này đánh giá phần học trọng số bằng hai cách. Cách thứ nhất là minh họa trên giao diện thật để kiểm tra quy trình. Cách thứ hai là mô phỏng nhiều người quản lý để biết thuật toán hoạt động ra sao khi quyết định của con người không hoàn hảo.

### Minh họa trên dữ liệu dựng sẵn

Nhóm dùng công cụ tạo dữ liệu để dựng 25 công việc Java. Ở cả 25 công việc, người quản lý đều chọn người giỏi hơn nhưng bận hơn, giống ví dụ về Lan ở Chương 3. Hệ thống học từ 20 công việc đầu và kiểm định trên 5 công việc sau.

{hinh:recommend} là bảng gợi ý cho cùng một công việc, trước và sau khi kích hoạt trọng số mới. Tên trong ảnh do công cụ đặt: “Minh Specialist” đóng vai người giỏi Java nhưng đang có 3 công việc, còn “An Generalist” đóng vai người biết ít Java hơn nhưng đang rảnh. Trước khi học, người đang rảnh đứng đầu. Thậm chí một thành viên không có kỹ năng Java cũng đứng thứ hai, vì trọng số gốc dành 65% cho tải công việc. Sau khi học, người giỏi Java lên đứng đầu, đúng với cách chọn của người quản lý.

!hinh recommend | img/ch5_recommend.png | Bảng gợi ý trước và sau khi kích hoạt trọng số mới | 15.5

Trọng số của kỹ năng, tải công việc và kết quả trước đây đổi từ 23/65/12% thành 57,2/30,8/12%, tức là *α* tăng từ 0,261 lên 0,650. Số lần đoán đúng người đứng đầu tăng từ 0/20 lên 20/20 trên mẫu học, và từ 0/5 lên 5/5 trên mẫu kiểm định.

Kết quả này chỉ chứng minh quy trình chạy đúng từ đầu đến cuối. Cả 25 quyết định đều theo cùng một kiểu, nên tỉ lệ 100% là điều dễ hiểu. Chính hệ thống cũng gắn nhãn “mẫu nhỏ, chỉ để tham khảo” cho đề xuất này.

### Cách mô phỏng

Chương trình mô phỏng tạo ra nhiều người quản lý giả lập. Mỗi người có một bộ trọng số thật mà thuật toán không biết. Với mỗi công việc, chương trình sinh ngẫu nhiên năm ứng viên và để người quản lý chọn theo trọng số thật của mình. Riêng 20% số lần, họ chọn ngẫu nhiên, vì ngoài đời người quản lý có lúc quyết định theo lý do mà hệ thống không thấy. Phần chấm điểm, tìm kiếm và kiểm định gọi thẳng các lớp của TaskPilot, nên kết quả phản ánh đúng mã đang dùng.

Có bốn nhóm người quản lý:

- **Giống trọng số gốc:** đang hài lòng với gợi ý hiện tại, nên không cần đổi trọng số.
- **Hơi khác:** coi trọng kỹ năng hơn một chút, *α* thật nằm trong khoảng 0,35 đến 0,50.
- **Rất khác:** coi trọng kỹ năng hơn hẳn, *α* thật nằm trong khoảng 0,55 đến 0,80.
- **Coi trọng kết quả trước đây:** trọng số thật là 30/20/50%. Nhóm này được thêm vào để thử giới hạn của thiết kế, vì hệ thống đang giữ cố định trọng số thứ ba ở 12%.

### Bước kiểm định có đáng tin không?

{bang:gate} cho biết tỉ lệ người quản lý nhận được một đề xuất đạt kiểm định. Mỗi ô tính trên 2.000 người quản lý, sai số không quá 2,2 điểm phần trăm ở độ tin cậy 95%.

!bang gate | Tỉ lệ có đề xuất đạt kiểm định trong mô phỏng | 5.0 3.8 3.3 3.4
Mẫu học + mẫu kiểm định | Giống trọng số gốc | Hơi khác | Rất khác
20 + 5 (mức tối thiểu đang dùng) | 0,4% | 47,3% | 81,9%
20 + 20 | 0,5% | 82,1% | 99,2%
40 + 5 | 0,2% | 51,6% | 84,7%
40 + 20 | 0,2% | 89,3% | 99,3%
100 + 20 | 0,1% | 91,5% | 99,5%
!het

Cột “Giống trọng số gốc” là trường hợp không nên thay đổi. Chưa đến 1% số người trong nhóm này nhận được đề xuất, nên bước kiểm định ngăn thay đổi sai rất tốt. Ở hai nhóm còn lại, gần như mọi đề xuất đã qua kiểm định đều giúp gợi ý chính xác hơn.

Đổi lại, hệ thống khá thận trọng. Với mức tối thiểu 20 + 5, hơn một nửa số người “hơi khác” không được đổi trọng số dù đáng được đổi. Nguyên nhân chính là 5 mẫu kiểm định quá ít. Tăng mẫu kiểm định từ 5 lên 20 nâng tỉ lệ này từ 47,3% lên 82,1%, trong khi tăng gấp đôi mẫu học chỉ nâng lên 51,6%. Do đó, khi có thêm dữ liệu, hệ thống nên ưu tiên tăng phần kiểm định.

### Tìm kiếm lưới so với Online Gradient Descent

Đề cương dự kiến dùng OGD, còn sản phẩm dùng tìm kiếm lưới. Để kiểm tra lựa chọn này, nhóm so sánh tìm kiếm lưới với hai phiên bản OGD. Phiên bản thứ nhất học cả ba trọng số theo {ct:ogd}. Phiên bản thứ hai chỉ học *α* giống tìm kiếm lưới, với hàm mất mát softmax trên cả năm ứng viên. Mỗi phiên bản được thử với sáu tốc độ học từ 0,003 đến 1.

{bang:so-sanh} ghi tỉ lệ đoán đúng người đứng đầu trên 400 công việc mới, tính trung bình trên 1.000 người quản lý. Cột OGD lấy phiên bản và tốc độ học tốt nhất cho từng hàng. Cách chọn này ưu ái OGD, vì trong thực tế không ai biết trước tốc độ nào tốt nhất. Cột cuối là một hướng mở rộng chưa có trong sản phẩm.

!bang so-sanh | Tỉ lệ đoán đúng người đứng đầu trên công việc mới trong mô phỏng | 4.7 1.7 2.1 2.2 2.4 2.4
Nhóm người quản lý | Số mẫu học | Trọng số gốc | OGD tốt nhất | Lưới một tham số | Lưới hai tham số
Giống trọng số gốc | 20 | 100% | 99,9% | 98,0% | 96,0%
Hơi khác | 20 | 79,9% | 91,5% | 95,0% | 92,8%
Rất khác | 20 | 55,8% | 89,9% | 95,1% | 92,4%
Coi trọng kết quả trước đây | 20 | 55,6% | 83,4% | 70,4% | 92,6%
Giống trọng số gốc | 100 | 100% | 99,9% | 99,8% | 99,3%
Hơi khác | 100 | 80,0% | 95,4% | 98,0% | 97,6%
Rất khác | 100 | 55,8% | 93,7% | 98,4% | 97,7%
Coi trọng kết quả trước đây | 100 | 55,5% | 88,8% | 72,4% | 99,8%
!het

Từ bảng này và {hinh:ogd}, có ba lý do để dùng tìm kiếm lưới ở giai đoạn hiện tại:

1. **Chính xác hơn khi ít dữ liệu.** Với hai nhóm “hơi khác” và “rất khác”, 20 quyết định đủ để tìm kiếm lưới đoán đúng khoảng 95%, trong khi OGD đạt 91,5% và 89,9% dù đã được chọn sẵn tốc độ học tốt nhất.
2. **Không phải chọn tốc độ học.** Tốc độ tốt nhất của OGD khác nhau giữa các nhóm, trải từ 0,003 đến 1. Chọn sai có thể làm kết quả giảm hơn 20 điểm phần trăm. Hệ thống không biết trước một người quản lý thuộc nhóm nào, nên không có căn cứ để chọn.
3. **Lặp lại được.** Khi xáo trộn thứ tự của cùng 20 quyết định 30 lần, *α* mà OGD học được chênh nhau trung bình 0,08 giữa lần cao nhất và lần thấp nhất. Tìm kiếm lưới luôn cho đúng một kết quả, nên quản trị viên có thể chạy lại để kiểm tra một đề xuất cũ.

Mô phỏng cũng chỉ ra điểm yếu của thiết kế hiện tại. Với người coi trọng kết quả trước đây, tìm kiếm lưới chỉ đạt khoảng 70%, thấp hơn OGD học ba trọng số. Nguyên nhân là trọng số thứ ba đang bị giữ cố định, nên tìm kiếm lưới không thể học được sở thích này dù có bao nhiêu dữ liệu.

!hinh ogd | diagrams/out/ch5_ogd.png | Tỉ lệ đoán đúng theo tốc độ học, mô phỏng với 20 quyết định | 15.5

Nếu mở rộng thành lưới hai tham số với 232 bộ trọng số, kết quả của nhóm này tăng lên 92,6%. Đổi lại, ba nhóm kia giảm từ 2 đến 3 điểm khi chỉ có 20 quyết định. Nhóm chưa đưa lưới hai tham số vào sản phẩm, vì hiện nay phần lớn thành viên chưa có đủ công việc được nghiệm thu để thành phần thứ ba có ý nghĩa. Đây là bước mở rộng hợp lý khi hệ thống có thêm dữ liệu.

### Kết luận rút ra được

Mô phỏng cho thấy thuật toán tìm lại được sở thích của người quản lý khi sở thích đó có thể biểu diễn bằng công thức của hệ thống, và bước kiểm định ngăn được phần lớn thay đổi sai. Mô phỏng không chứng minh gợi ý sẽ tốt hơn trong dự án thật, vì người thật không quyết định theo một công thức cố định. Tính đến ngày 28/12/2026, hệ thống chưa có mẫu học hợp lệ nào từ người dùng thật.

Ngoài ra, thuật toán học cách *đoán đúng lựa chọn của người quản lý*, chứ không học cách chọn người làm tốt nhất. Nếu Lan có thói quen thiên vị một thành viên, hệ thống có thể học theo thói quen đó. Đây là một lý do nữa để giữ bước phê duyệt của con người.

## Số liệu vận hành

Mục này cho biết hệ thống chạy ra sao trên môi trường thật và đang chậm ở đâu. Số liệu được đọc từ cơ sở dữ liệu và Grafana Cloud vào ngày 28/12/2026. Phần lớn dữ liệu do nhóm tạo ra khi phát triển và kiểm thử, nên không phản ánh lượng người dùng thật.

### Mức sử dụng

Hệ thống có 201 dự án, 186 công việc, 6.496 tin nhắn trong 593 phiên trò chuyện với AI, 118 cuộc họp, 42 tệp dự án với tổng dung lượng khoảng 145 MB, và 14 tài liệu được chia thành 786 đoạn có vector. Số người có mặt cùng lúc nhiều nhất trong một cuộc họp là hai người.

Luồng ghi hình trên máy chủ đã chạy với dịch vụ thật. Năm bản ghi trong hai ngày 03 và 04/12/2026 dài từ 19 đến 71 giây, dung lượng từ 6,6 đến 26,1 MB.

### Bảng theo dõi trên Grafana

Nhóm dùng bảng theo dõi trong {hinh:grafana} từ ngày 23/11/2026. Bảng có 38 ô số liệu và biểu đồ về tình trạng dịch vụ, API, công việc nền, cơ sở dữ liệu, WebSocket, bộ nhớ, các lượt gọi AI, log và trace. Trong hình, độ trễ thấp ở phần lớn thời gian vì chỉ có các lượt kiểm tra tự động. Khi có người dùng thật, lúc khoảng 08 giờ 20 phút theo giờ UTC, độ trễ tăng lên khoảng 5 giây.

### Thời gian phản hồi của API

Từ ngày 15 đến 28/12/2026, Grafana ghi lại 174 lượt gọi API, không tính các kết nối giữ lâu để nhận câu trả lời của AI hoặc thông báo. Trung bình mỗi lượt mất 2,3 giây, và chỉ có 3 lượt xong trong chưa đầy một giây. Riêng việc tải danh sách dự án mất khoảng 4 giây. Người dùng sẽ cảm nhận rõ sự chậm trễ này.

!hinh grafana | img/ch5_grafana.png | Bảng theo dõi TaskPilot trên Grafana Cloud, chụp ngày 28/12/2026 | 14.6

Để tìm nguyên nhân, nhóm so sánh cùng một truy vấn ở hai phía. Truy vấn tìm công việc nền đến hạn chỉ chạy 0,08 mili giây bên trong PostgreSQL, nhưng backend phải đợi trung bình 226 mili giây mới nhận được kết quả. Như vậy, gần như toàn bộ thời gian là đường truyền mạng. Theo tài liệu của Hugging Face, Space không thuộc gói Team hoặc Enterprise được đặt ở Mỹ [@hf-region], trong khi cơ sở dữ liệu Supabase của nhóm đặt ở Singapore.

Một yêu cầu API cần nhiều lượt đi về như vậy, nên độ trễ cộng dồn. Để kiểm tra kết luận này, nhóm chạy cùng một bản backend trên máy cá nhân với dữ liệu mẫu, trong hai trường hợp. Ở trường hợp đầu, cơ sở dữ liệu nằm ngay trên máy đó. Ở trường hợp sau, mỗi lượt đi về được làm chậm thêm 226 mili giây, đúng bằng độ trễ đo được trên bản triển khai. {bang:do-tre} cho thấy chỉ riêng khoảng cách này đã biến các API vài chục mili giây thành khoảng hai giây. Thời gian khởi động cũng tăng từ 25 lên 81 giây.

!bang do-tre | Thời gian phản hồi của bốn API theo độ trễ đến cơ sở dữ liệu | 6.6 4.3 4.6
API | CSDL trên cùng máy | Thêm 226 ms mỗi lượt
Danh sách dự án | 30 ms | 2.461 ms
Danh sách phiên trò chuyện với AI | 25 ms | 1.623 ms
Thông tin người dùng | 26 ms | 1.846 ms
Số thông báo chưa đọc | 26 ms | 1.650 ms
!het

Phần lớn các lượt đi về đến từ bước kiểm tra tài khoản và phiên đăng nhập. Trong một yêu cầu kéo dài 2,32 giây trên bản triển khai, riêng bước này mất 1,45 giây. Backend đọc cơ sở dữ liệu ở mỗi yêu cầu để tài khoản bị khóa mất quyền ngay lập tức, nên không thể bỏ hẳn bước này. Tuy nhiên, tài khoản và phiên đăng nhập trước đây được đọc trong hai giao dịch riêng, mỗi giao dịch tốn hai lượt. Ngày 28/12/2026, nhóm gộp chúng thành một truy vấn, nhờ vậy mỗi yêu cầu bớt được ba lượt. {bang:do-tre-sau} so sánh hai phiên bản trong cùng điều kiện, đều thêm 226 mili giây mỗi lượt.

!bang do-tre-sau | Bốn API trước và sau khi gộp bước kiểm tra đăng nhập | 5.5 2.3 2.3 2.7 2.7
API | Số lượt, bản trước | Số lượt, bản sau | Thời gian, bản trước | Thời gian, bản sau
Danh sách dự án | 8 | 5 | 1.652 ms | 958 ms
Danh sách phiên trò chuyện với AI | 7 | 4 | 1.649 ms | 944 ms
Thông tin người dùng | 8 | 5 | 2.003 ms | 1.191 ms
Số thông báo chưa đọc | 7 | 4 | 1.957 ms | 1.114 ms
!het

Thời gian của bản trước không trùng với {bang:do-tre} vì hai lần đo dùng hai tài khoản có lượng dữ liệu khác nhau. Nhóm chưa đo lại trên bản triển khai, nơi có nhiều dữ liệu hơn và CPU yếu hơn máy thử. Phần chậm còn lại đến từ chính khoảng cách địa lý, nên cách khắc phục triệt để vẫn là đặt backend và cơ sở dữ liệu trong cùng một vùng.

### Khả năng chịu tải của trò chuyện

Mục này kiểm tra xem tin nhắn có đến đủ và đến nhanh khi nhiều người cùng ở trong một phòng trò chuyện. Nhóm viết một chương trình đóng vai 10, 50 và 100 thành viên của cùng một dự án, mỗi người giữ một kết nối WebSocket riêng. Một người gửi 20 tin, mỗi giây một tin. Chương trình ghi lại thời gian từ lúc gửi đến lúc từng người nhận được. Backend, cơ sở dữ liệu và chương trình thử cùng chạy trên một máy cá nhân.

!bang tai-ws | Thời gian nhận tin theo số người trong phòng trò chuyện | 2.6 4.2 2.9 2.9 2.9
Số người | Số tin nhận được | Trung vị | 95% số tin | Lâu nhất
10 | 200/200 | 60 ms | 97 ms | 137 ms
50 | 1.000/1.000 | 193 ms | 361 ms | 481 ms
100 | 2.000/2.000 | 412 ms | 888 ms | 1.310 ms
!het

{bang:tai-ws} cho thấy không có tin nào bị mất, và không kết nối nào bị ngắt. Tuy nhiên, thời gian nhận tăng gần như tỉ lệ với số người. Nguyên nhân nằm ở một lựa chọn bảo mật: trước khi chuyển tin đến mỗi người, backend kiểm tra lại quyền của người đó trong cơ sở dữ liệu, lần lượt từng người một. Nhờ bước này, một thành viên vừa bị xóa khỏi dự án sẽ không nhận thêm tin nhắn. Đổi lại, mỗi người nhận tốn thêm năm lượt đi về đến cơ sở dữ liệu.

Khi cơ sở dữ liệu ở xa, chi phí này lộ rõ. Nhóm lặp lại phép thử với độ trễ 226 mili giây mỗi lượt giống bản triển khai, và gửi lần lượt ba tin. Người nhận cuối cùng thấy tin sau trung bình 5,4 giây nếu phòng có 2 người, 9,0 giây nếu có 5 người và 14,6 giây nếu có 10 người. Mỗi người thêm vào làm tin đến chậm thêm khoảng 1,2 giây.

Nhóm giữ nguyên bước kiểm tra vì đây là lớp bảo vệ dữ liệu. Có hai cách khắc phục mà không giảm an toàn: đặt backend cùng vùng với cơ sở dữ liệu, hoặc kiểm tra quyền của tất cả người nhận bằng một truy vấn duy nhất.

### Thời gian trả lời của trợ lý AI

Từ ngày 01/11 đến 28/12/2026 có 38 lượt hỏi đáp ghi lại được thời gian hoàn tất. Một nửa số lượt xong trong 11,6 giây, và ba phần tư xong trong 22,5 giây. Tuy nhiên, 5 lượt chạm giới hạn 60 giây. Thời gian khá dài vì một câu hỏi có thể cần mô hình chạy tối đa bốn vòng, xen kẽ với các lần gọi hàm.

### Tính sẵn sàng

Trong 13 ngày gần nhất, Grafana nhận được tín hiệu của backend trong khoảng 64% thời gian. Hai lần ngừng lâu nhất kéo dài khoảng 60 và 44 giờ. Nguyên nhân nhiều khả năng là Hugging Face cho Space miễn phí ngủ sau 48 giờ không có người truy cập [@hf-sleep]. Khi có người truy cập trở lại, backend cần từ 92 đến 103 giây để khởi động. Do đó, nhóm cần mở hệ thống trước vài phút khi trình diễn, và cần một máy chủ không ngủ nếu muốn dùng lâu dài.

## Đối chiếu với mục tiêu và đề cương

### Mức độ hoàn thành mục tiêu

{bang:ket-qua} đối chiếu kết quả với tám mục tiêu ở Chương 1. Mức “Đạt một phần” nghĩa là chức năng đã chạy nhưng còn một phần của mục tiêu chưa được chứng minh.

!bang ket-qua | Mức độ hoàn thành các mục tiêu | 1.3 11.6 2.6
Mã | Kết quả chính | Mức độ
MT1 | Lớp xử lý chính giảm từ 3.527 xuống 187 dòng, có 334 ca kiểm thử cho module `ai`, nơi gọi vào module không phải thay đổi | Đạt
MT2 | Nạp được PDF, Word và Markdown, tìm theo ngữ nghĩa, trả lời kèm nguồn. Trả lời đúng 91,7% trên bộ 60 câu hỏi, so với mục tiêu 80%. Còn yếu khi câu hỏi có giả định sai | Đạt
MT3 | Tệp có phân quyền theo dự án. Tin nhắn thời gian thực, tự tải bù tin bị lỡ khi mất kết nối | Đạt
MT4 | Họp video trên trình duyệt, ghi hình và xem lại được. Mới thử với hai người thay vì bốn đến sáu | Đạt một phần
MT5 | Trọng số thay đổi theo quyết định của từng người quản lý, có kiểm định và phê duyệt. Mới kiểm chứng trên dữ liệu dựng sẵn và mô phỏng | Đạt một phần
MT6 | Đăng nhập và liên kết tài khoản Google, GitHub, dùng chung cơ chế phiên với mật khẩu | Đạt
MT7 | Có biểu đồ Burndown, Velocity và Workload. Burndown và Velocity được tính từ lịch sử thay đổi của công việc | Đạt
MT8 | Chỉ số, log và trace của ứng dụng được gửi lên Grafana Cloud, có bảng theo dõi với 38 ô số liệu và biểu đồ | Đạt
!het

Nhóm cũng hoàn thành bốn chức năng mà đề cương xếp vào hướng phát triển: phụ đề trực tiếp, tóm tắt cuộc họp bằng AI, chia sẻ màn hình và lịch họp.

### Thay đổi so với đề cương

Trong quá trình thực hiện, nhóm thay đổi một số công nghệ so với dự kiến. {bang:thay-doi} ghi lại các thay đổi và lý do.

!bang thay-doi | Những thay đổi so với đề cương | 4.3 4.6 6.6
Đề cương | Sản phẩm | Lý do
Online Gradient Descent, dùng Apache Commons Math | Tìm kiếm lưới một tham số, học theo đợt | Dữ liệu ít, cần kết quả lặp lại được và có người duyệt. Chỉ còn một tham số nên không cần thư viện ma trận
Gemini là mô hình ngôn ngữ chính | Groq là lựa chọn đầu, Gemini và OpenRouter dự phòng | Hạn ngạch miễn phí của một nhà cung cấp dễ hết. Gemini vẫn được dùng để tạo vector
Tự chạy máy chủ LiveKit bằng Docker | Dùng LiveKit Cloud | Máy chủ LiveKit cần mở thêm cổng TCP và UDP [@lk-ports], trong khi Hugging Face Space chỉ mở một cổng ra bên ngoài
Thư viện `@livekit/components-react` | Tự viết giao diện trên `livekit-client` | Phòng họp có nhiều phần riêng như phụ đề, trò chuyện được lưu lại và làm mờ nền
Ghi hình lưu ở Supabase | Lưu ở Backblaze B2, sau đó chuyển sang Google Drive | Tệp ghi hình lớn, cần tách khỏi kho tài liệu
Biểu đồ dùng Recharts | Tự vẽ bằng SVG | Chỉ có ba biểu đồ, cần thể hiện ngày chưa có lịch sử và bảng số liệu đi kèm
Giao diện dùng Ant Design | Radix UI và Tailwind CSS | Giao diện Đồ án 1 đã dùng hai thư viện này, giữ nguyên để đồng nhất
Prometheus và Grafana trên một Space riêng | Prometheus Agent trong cùng container, Grafana Cloud | Không phải vận hành thêm một máy chủ
!het

## Giới hạn của việc đánh giá

Người đọc cần lưu ý năm giới hạn sau khi sử dụng các kết quả trong chương này:

- **Độ chính xác của RAG mới được đo trên một bộ tài liệu nhỏ.** Bộ này có 38 đoạn và do Claude soạn theo yêu cầu của nhóm. Với 40 câu hỏi do người khác viết, tỉ lệ đúng chỉ là 72,5%, vì trợ lý dễ tin vào giả định sai trong câu hỏi. Kết quả cần được kiểm tra lại trên tài liệu của một dự án thật.
- **Tải mới được thử trên máy cá nhân.** Phép thử trò chuyện với 100 người chỉ kéo dài 20 giây và chưa chạy trên bản triển khai. Nhóm cũng chưa họp với 4 đến 6 người, và chưa cho nhiều người cùng xem lại một bản ghi. Vì vậy, báo cáo không đưa ra con số nào về độ trễ video.
- **Trọng số thích ứng chưa có dữ liệu thật.** Kết quả hiện có đến từ dữ liệu dựng sẵn và mô phỏng.
- **Kiểm thử tự động dùng mô hình AI giả lập.** Hành vi với mô hình thật mới được thử thủ công một số lần, nên câu trả lời thật có thể khác khi nhà cung cấp thay đổi mô hình.
- **Kiểm thử trên trình duyệt chỉ chạy với Chromium.** Nhóm chưa kiểm tra tự động trên Firefox và Safari.
