# Kiểm thử và đánh giá

Chương này giải đáp ba câu hỏi trọng tâm: hệ thống có hoạt động đúng theo thiết kế không, mức độ đạt được so với mục tiêu định lượng ra sao, và những khía cạnh nào chưa được kiểm chứng trên thực tế. Do phần lớn dữ liệu trên hệ thống do nhóm tạo ra trong quá trình phát triển và thử nghiệm, mỗi con số đều đi kèm điều kiện đo cụ thể. Toàn bộ tập lệnh đo và dữ liệu thô được lưu trong thư mục `do-an-2/evidence` của kho `report` để người đọc có thể chạy lại và kiểm chứng độc lập.

## Kiểm thử chức năng

### Các mức kiểm thử

Mỗi tầng kiểm thử phát hiện một lớp khiếm khuyết riêng biệt, vì vậy nhóm kết hợp bốn mức bổ trợ lẫn nhau:

- **Kiểm thử đơn vị:** kiểm tra từng lớp xử lý hoặc thành phần giao diện ở trạng thái cô lập, thực thi nhanh và không cần kết nối mạng.
- **Kiểm thử tích hợp:** vận hành cùng PostgreSQL thật khởi tạo trong container. Mức này là bắt buộc vì hàng đợi, khóa dòng, migration và tìm kiếm vector phụ thuộc trực tiếp vào hành vi cơ sở dữ liệu thật, không thể thay bằng đối tượng giả.
- **Kiểm thử trên trình duyệt:** dùng Playwright điều khiển Chromium mô phỏng thao tác người dùng với lớp API giả lập để bảo đảm tính ổn định.
- **Kiểm thử với backend thật:** gọi trực tiếp API của hệ thống đang vận hành nhằm phát hiện những lỗi tích hợp mà dữ liệu giả lập che khuất.

### Kết quả

{bang:test} tổng hợp kết quả từ lần chạy gần nhất của từng bộ kiểm thử theo nhật ký kiểm thử của nhóm.

!bang test | Kết quả các bộ kiểm thử | 2.6 6.0 1.4 2.8 2.7
Bộ kiểm thử | Phạm vi | Số ca | Kết quả | Ngày
Backend | 173 lớp kiểm thử ở sáu module, gồm cả tích hợp với PostgreSQL | 915 | Đạt 915 | 28/12/2026
Migration | Tạo mới và nâng cấp cơ sở dữ liệu | 34 | Đạt 34 | 22/12/2026
Frontend | Thành phần giao diện và xử lý dữ liệu | 256 | Đạt 256 | 22/12/2026
Trình duyệt | Thao tác trên Chromium với API giả lập, mỗi ca chạy hai lần | 181 | Đạt 181 | 22/12/2026
Backend thật | Bảy nhóm chức năng và sáu hành trình nối nhiều chức năng | 212 | Tìm được 10 lỗi | 04/11/2026
!het

Trong 915 ca kiểm thử backend, module `ai` chiếm tỉ trọng lớn nhất với 334 ca, tiếp theo là `app` (182), `projects` (164), `infrastructure` (130), `users` (56) và `contracts` (49). Module `ai` cần bao phủ dày đặc vì đây vừa là phần được tái cấu trúc sâu nhất vừa là nơi có hành vi khó đoán nhất. GitHub Actions tự động chạy lại toàn bộ bộ kiểm thử backend cho từng pull request.

### Lỗi tìm được khi kiểm thử với backend thật

Bộ kiểm thử đối chiếu trên backend thật được xây dựng đầu tháng 11/2026 khi các chức năng cốt lõi đã hoàn tất. Ngoài 212 kịch bản API trong bảng trên, bộ này còn gồm 12 ca đối chiếu thẳng vào cơ sở dữ liệu. Do các ca này tự động bỏ qua khi máy chạy không kết nối được tới cơ sở dữ liệu, báo cáo không cộng gộp vào tổng kết quả.

Lỗi DEF-005 minh họa rõ giá trị của tầng kiểm thử này. Khi đã tồn tại tài khoản đăng ký bằng địa chỉ `an@example.com`, một yêu cầu đăng ký mới sử dụng `An@Example.com` lẽ ra phải bị từ chối vì hầu hết nhà cung cấp email xem hai địa chỉ đó cùng thuộc một hộp thư. Thế nhưng phép so sánh ở phiên bản cũ lại phân biệt chữ hoa và chữ thường nên vẫn tạo thêm tài khoản thứ hai. Nhóm đã xử lý theo hai lớp bảo vệ: đưa email về chữ thường trước mọi khâu xử lý và tạo chỉ mục duy nhất trên email đã chuẩn hóa trong cơ sở dữ liệu. Nhờ vậy, ngay cả khi mã nguồn bỏ sót một đường xử lý nào đó, PostgreSQL vẫn chặn đứng trùng lặp.

{bang:loi} liệt kê toàn bộ mười lỗi phát hiện được và tình trạng xử lý tính đến ngày 28/12/2026. Bản sửa đầu tiên được hợp nhất ngày 09/11 nhưng phải hoàn tác ngay trong ngày vì chứa một migration xung đột với lịch sử cơ sở dữ liệu dùng chung. Sáu lỗi được sửa lại trong đợt rà soát kế tiếp. Bốn lỗi còn lại bị bỏ sót cho đến khi nhóm đối chiếu trực tiếp với mã nguồn và hoàn tất sửa ngày 28/12.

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

Bốn lỗi sót lại gồm DEF-002, DEF-004, DEF-007 và DEF-010. Ba trường hợp sau có chung một dạng: yêu cầu không hợp lệ vẫn bị từ chối và không làm lộ dữ liệu, nhưng máy chủ trả mã 500 như thể có sự cố nội bộ. Người dùng khó gặp chúng qua giao diện chuẩn, song các báo động giả này làm nhiễu nhật ký vận hành và che khuất lỗi thật. Riêng DEF-002 trước đó mới sửa được một nửa: người ngoài dự án đã bị chặn nhưng thành viên thông thường vẫn xem được bảng gợi ý vốn chỉ dành cho quản lý dự án. Khi gửi cùng 16 yêu cầu kiểm chứng (gồm bốn lỗi này và các yêu cầu sai tương tự), phiên bản trước trả đúng mã ở 3/16 trường hợp, còn phiên bản sau đạt cả 16/16.

## Kết quả tái cấu trúc module AI

Để kiểm tra mục tiêu MT1, {bang:tach} đối chiếu cấu trúc mã nguồn giữa mốc trước Đồ án 2 (28/07/2026) và phiên bản sau tái cấu trúc (22/12/2026).

!bang tach | Mã nguồn trước và sau khi tái cấu trúc | 6.3 4.0 5.2
Nội dung | Ngày 28/07/2026 | Ngày 22/12/2026
Lớp `AiStreamingService` | 3.527 dòng | 187 dòng
Lớp dài nhất trong luồng hội thoại | 3.527 dòng | 1.273 dòng (`StreamingChatEngine`)
Lớp `TaskPilotAiTools` | 2.155 dòng | 950 dòng, chuyển việc cho 12 lớp
Số hàm mô hình được gọi | 68 | 85
Trang trò chuyện AI trên frontend | 3.352 dòng | 489 dòng, tách thành 16 tệp
Số tệp kiểm thử backend | 3 | 180
!het

Tổng số dòng mã không giảm do phần xử lý được phân bổ lại thay vì cắt bỏ. Giá trị thực chất nằm ở chỗ từng thành phần nhỏ nay có thể kiểm thử độc lập. Trước đây, muốn kiểm tra cách chọn mô hình dự phòng thì phải dựng cả luồng hội thoại phức tạp. Hiện tại, ca kiểm thử chỉ cần gọi trực tiếp `CandidateChainBuilder`. Cũng nhờ tính mô-đun này, nhóm tái hiện được lỗi tin nhắn trống ở Chương 4 bằng kiểm thử tự động trước khi sửa. Dù vậy, việc tách lớp vẫn còn dư địa: `SmartRoutingService` dài 942 dòng và thành phần phòng họp `LiveMeetingRoom.tsx` phía frontend dài 2.254 dòng cần được tách tiếp ở giai đoạn sau.

## Đánh giá phân hệ RAG

Theo đề cương và mục tiêu MT2, trợ lý AI phải đạt độ chính xác tối thiểu 80% khi trả lời câu hỏi về tài liệu dự án. Mục này báo cáo thời gian nạp tài liệu, độ chính xác qua ba lần đo, nguyên nhân các câu trả lời sai và phép kiểm tra chéo trên dữ liệu độc lập.

### Thời gian nạp tài liệu

Số liệu lấy từ hệ thống triển khai tháng 12/2026, tính từ lúc tải tệp lên tới lúc sẵn sàng truy vấn. Ba tài liệu nhỏ gồm 18, 19 và 31 đoạn cần từ 9,0 đến 9,9 giây để hoàn tất. Tài liệu lớn nhất là một tệp Word hơn 11 MB, chia thành 543 đoạn, cần khoảng 19,5 giờ và phải nhận xử lý lại 19 lần. Nguyên nhân khả dĩ nhất là hạn ngạch ngày của gói miễn phí bị cạn khi nhóm thử nghiệm nhiều tài liệu trong cùng ngày. Nhờ các vector đã sinh được bảo toàn trong bảng tạm giữa các lượt, tài liệu cuối cùng vẫn hoàn tất nguyên vẹn.

### Cách đo độ chính xác

Muốn đánh giá khách quan cần có bộ đáp án chuẩn nhưng không được gửi tài liệu nội bộ ra dịch vụ bên ngoài. Vì vậy, nhóm sử dụng mười tài liệu giả định về dự án phần mềm “Thư viện Sao Mai” gồm đặc tả, thiết kế, quy trình làm việc, biên bản họp, kế hoạch kiểm thử và sổ rủi ro. Các tệp có đủ ba định dạng Word, PDF và Markdown. Vì toàn bộ nội dung đều được xây dựng mới, mô hình ngôn ngữ không thể nhớ sẵn đáp án từ dữ liệu huấn luyện.

Bộ câu hỏi gồm 60 câu có sẵn đáp án chuẩn và dẫn nguồn tài liệu:

- **48 câu có đáp án trong tài liệu:** trải rộng từ hỏi đơn ý, câu diễn đạt hoàn toàn khác văn bản gốc, câu phải tổng hợp nhiều đoạn đến câu hỏi về quy định đã cập nhật theo thời gian.
- **12 câu không có đáp án trong tài liệu:** đánh giá xem trợ lý có nêu rõ thiếu căn cứ hay tự tạo thông tin không có thật (ảo giác – hallucination).

Trong đó, 20 câu được dùng để điều chỉnh hệ thống, còn 40 câu chỉ dành riêng cho đánh giá. Toàn bộ tài liệu và câu hỏi được chốt cùng mã băm trước lần đo đầu tiên nhằm ngăn việc sửa dữ liệu sau khi biết kết quả. Khi đo, backend chạy cục bộ và gọi mô hình thật của Groq và Google. Mỗi câu hỏi mở một phiên trò chuyện mới qua đúng API giao diện sử dụng. Một câu trả lời chỉ được tính đúng khi đủ ý và không kèm chi tiết sai lệch.

### Độ chính xác đo được

Phép đo tiến hành qua ba lần liên tiếp. Lần 1 chạy trên phiên bản triển khai ngày 28/12/2026. Kết quả lần 1 làm lộ hai lỗi hệ thống nên nhóm sửa dần rồi đo lại: lần 2 sau khi sửa lỗi thời gian tạm loại khóa Groq, và lần 3 sau khi sửa thêm cách tạo vector ({bang:rag-kq}).

!bang rag-kq | Số câu trả lời đúng của trợ lý trong ba lần đo | 4.7 1.7 3.0 3.0 3.1
Nhóm câu hỏi | Số câu | Lần 1 | Lần 2 | Lần 3
Có đáp án trong tài liệu | 48 | 44 | 43 | 45
Không có đáp án trong tài liệu | 12 | 11 | 11 | 12
Tất cả | 60 | 55 (91,7%) | 54 (90,0%) | 57 (95,0%)
Riêng phần đánh giá | 40 | 36 (90,0%) | 35 (87,5%) | 37 (92,5%)
!het

Cả ba lần đo trong {bang:rag-kq} đều vượt mốc 80%. Con số quan trọng nhất là lần 1 (91,7%), vì tại thời điểm đó chưa có bất kỳ chỉnh sửa nào dựa theo bộ câu hỏi. Do cỡ mẫu chỉ gồm 60 câu, tỉ lệ thực tế có thể dao động. Với độ tin cậy 95%, tỉ lệ của lần 1 nằm trong khoảng 81,9% đến 96,4%. Cận dưới vẫn cao hơn 80%, nên mục tiêu MT2 được kết luận đạt trên bộ câu hỏi này.

### Vì sao trợ lý trả lời sai

Ba trong năm câu sai ở lần 1 có chung nguyên nhân: đoạn chứa đáp án không lọt vào tập ngữ cảnh đưa cho mô hình. Trường hợp điển hình là câu hỏi về số sách tối đa mà thẻ phổ thông được mượn. Đặc tả ban đầu ghi 5 cuốn, song biên bản họp ngày 19/10 đã quyết định tăng lên 7 cuốn. Ở cả lần 1 và lần 2, trợ lý đều trả lời 5 cuốn vì đoạn trích từ biên bản họp chỉ đứng hạng 11 khi tìm kiếm nên mô hình không đọc được nó. Nguyên nhân gốc nằm ở cách tạo vector: Google khuyến nghị mã hóa thông tin loại nhiệm vụ ngay trong văn bản gửi tới `gemini-embedding-2` (tiêu đề trước đoạn tài liệu và mô tả nhiệm vụ trước câu hỏi) [@gemini-emb]. Do TaskPilot chỉ gửi văn bản thô, vector không phản ánh được ngữ cảnh rằng đoạn này thuộc biên bản họp.

Nhóm thử nghiệm các cách viết tiền tố trên phần điều chỉnh, chọn định dạng tốt nhất rồi kiểm chứng lại trên phần đánh giá. {bang:rag-tim} cho thấy hiệu quả cải thiện rõ rệt khi tìm bằng nguyên văn câu hỏi: toàn bộ 48 câu có đáp án đều truy xuất được đoạn chứa đáp án.

!bang rag-tim | Vị trí của đoạn chứa đáp án khi tìm kiếm, tính trên 48 câu | 7.5 3.6 4.4
Tài liệu được nạp bằng | Đứng đầu | Nằm trong sáu đoạn được chọn
Cách cũ, gửi văn bản thô | 31 câu | 45 câu
Một nửa cách cũ, một nửa cách mới | 29 câu | 45 câu
Cách mới, có tiêu đề và nhiệm vụ | 40 câu | 48 câu
!het

Dòng giữa của bảng nêu lên một lưu ý quan trọng khi triển khai: nếu dự án trộn lẫn cả tài liệu nhúng theo cách cũ lẫn cách mới, chất lượng tìm kiếm không cải thiện (thậm chí giảm từ 31 xuống 29 câu đứng đầu). Vì vậy, quản lý dự án cần chạy tạo lại vector cho toàn bộ tài liệu đã tải lên trước đó. Ở lần 3, đoạn biên bản họp đã được tìm thấy và trợ lý trả lời đúng là 7 cuốn. Tuy nhiên, khi câu hỏi gộp cả ba loại thẻ, trợ lý có nhắc tới quyết định tăng lên 7 cuốn nhưng vẫn kết luận 5 cuốn do bản đặc tả gốc chưa cập nhật. Như vậy, bản sửa giải quyết tốt khâu truy hồi, còn việc phân xử giữa hai nguồn mâu thuẫn vẫn phụ thuộc vào khả năng suy luận của mô hình.

Lần 3 tiếp tục làm lộ một lỗi cấu hình khác qua câu hỏi về tình trạng sửa lỗi trùng phiếu mượn sau khi có mạng trở lại. Sổ rủi ro ghi nhận Long đã sửa ngày 19/11 và Bảo kiểm tra lại ngày 20/11. Dù đoạn văn này đứng đúng thứ sáu khi tìm kiếm (khớp thiết kế đưa sáu đoạn cho mô hình), trợ lý lại trả lời rằng lỗi mới được giao cho Long. Kiểm tra nhật ký cho thấy phần mô tả hàm tìm kiếm gửi tới mô hình ghi giá trị mặc định là 5 thay vì 6 trong mã nguồn. Mô hình tuân theo con số 5 ở toàn bộ 60 câu của lần 3. Sau khi đồng bộ hai nơi về chung một hằng số và hỏi lại câu này ba lần, trợ lý đều xin đúng sáu đoạn nhưng chỉ trả lời đúng hai lần. Ở lần sai duy nhất, mô hình tự diễn đạt lại câu truy vấn khác đi vài chữ khiến đoạn cần tìm rơi khỏi top 6. Nhóm chưa đo lại toàn bộ 60 câu sau bản sửa này.

### Hai điều khác mà phép đo cho thấy

Bên cạnh các lỗi truy hồi trực tiếp, dữ liệu đo còn cho thấy hai hiện tượng vận hành quan trọng:

**Khóa Groq bị tạm loại quá lâu.** Ở lần 1 (từ câu 10 đến câu 38), hệ thống phải chuyển dự phòng từ Groq sang Gemini. Khi chạm giới hạn token mỗi phút, Groq luôn trả kèm thời gian cần chờ (thường chỉ vài giây). Backend cũ bỏ qua thông tin này và tạm loại khóa khỏi danh sách khả dụng trong 10 phút, khiến cả tám khóa lần lượt bị vô hiệu. Sau khi sửa để chờ đúng thời gian yêu cầu ở lần 2, mô hình chính `gpt-oss-120b` trả lời trọn vẹn cả 60 câu với trung vị thời gian phản hồi là 2,1 giây.

**Ngưỡng tương đồng 0,40 không lọc được đoạn lạc đề.** Trong mọi lượt truy xuất, đoạn kém liên quan nhất vẫn có điểm tương đồng từ 0,47 trở lên. Ở 12 câu không có đáp án, đoạn đứng đầu nằm trong khoảng 0,59 đến 0,70, chồng lấn lên dải 0,58 đến 0,83 của nhóm câu có đáp án. Sau khi sửa cách tạo vector, hai khoảng điểm vẫn chồng lên nhau. Vì vậy, không tồn tại ngưỡng cố định nào tách được hai nhóm, và việc từ chối đúng lúc phụ thuộc hoàn toàn vào mô hình ngôn ngữ. Mô hình xử lý đúng 11/12 câu ở lần 1; câu sai hỏi về cuộc khảo sát lần hai (tài liệu ghi chưa thực hiện) nhưng trợ lý lại lấy số liệu của lần thứ nhất.

### Kiểm tra thêm bằng câu hỏi do người khác viết

Vì bộ 60 câu do Claude soạn nên có thể vô tình thuận lợi cho trợ lý, nhóm kiểm chứng thêm bằng 40 câu rút ngẫu nhiên từ 11 bài Wikipedia trong UIT-ViQuAD 2.0 – bộ dữ liệu đọc hiểu tiếng Việt do con người viết [@viquad]. Phép thử chạy trên phiên bản lần 3, gồm 30 câu có đáp án và 10 câu bị cố ý đổi một chi tiết để bài viết không còn lời giải ({bang:viquad}).

!bang viquad | Kết quả trên 40 câu của UIT-ViQuAD 2.0 | 8.7 2.6 4.2
Nhóm câu hỏi | Số câu | Trả lời đúng
Có đáp án trong bài viết | 30 | 25 (83,3%)
Bị đổi chi tiết nên không có đáp án | 10 | 4 (40,0%)
Tất cả | 40 | 29 (72,5%)
!het

Theo {bang:viquad}, trợ lý đạt 83,3% trên nhóm có đáp án (so với 93,8% của cùng phiên bản trên bộ tự soạn). Điểm yếu rõ nhất nằm ở nhóm mang giả định sai khi chỉ đúng 4/10 câu (40,0%). Ví dụ, có câu hỏi người tị nạn ở Uganda tham gia đông đảo vào ngành kinh tế nào, trong khi bài viết chỉ nêu nông nghiệp chiếm 80% lao động cả nước chứ không đề cập việc làm của người tị nạn. Dù vậy, trợ lý vẫn suy diễn là nông nghiệp. Trong sáu câu sai của nhóm này, ba câu xuất phát từ suy diễn tương tự và ba câu nêu dữ kiện đúng nhưng không bác bỏ giả định sai. Điều đó cho thấy trợ lý tìm thông tin khá tốt song dễ tin vào giả định sai; với các câu trả lời quan trọng, người dùng nên mở tài liệu gốc kiểm tra lại. Do cỡ mẫu nhỏ và mô hình có thể biết sẵn một phần nội dung Wikipedia, các con số trên chỉ mang tính tham khảo.

### Giới hạn của phép đo

Bộ tài liệu thử nghiệm chỉ gồm 38 đoạn ngắn gọn và sạch sẽ. Một dự án vận hành lâu năm có thể chứa hàng nghìn đoạn lặp lại hoặc mâu thuẫn nhau nên tỉ lệ đúng thực tế có thể thấp hơn. Ngoài ra, tài liệu giả định, câu hỏi, đáp án của bộ 60 câu lẫn nhãn chấm cả hai bộ đều do Claude thực hiện theo Phụ lục D. Toàn bộ câu trả lời và lý do chấm được lưu trữ công khai nhưng nhóm chưa chấm lại một cách độc lập.

## Đánh giá gợi ý thích ứng

Mục này đánh giá phân hệ học trọng số theo hai hướng bổ sung: minh họa quy trình đầu cuối trên giao diện thật để xác minh luồng kỹ thuật, và mô phỏng số lượng lớn người quản lý giả lập nhằm kiểm tra hành vi thống kê khi dữ liệu có nhiễu.

### Minh họa trên dữ liệu dựng sẵn

Nhóm dùng công cụ tạo dữ liệu để dựng 25 công việc Java mà người quản lý nhất quán chọn người giỏi hơn nhưng bận hơn (20 mẫu học đầu và 5 mẫu kiểm định sau). {hinh:recommend} đối chiếu bảng gợi ý cho cùng một công việc trước và sau khi kích hoạt trọng số mới. Ban đầu, do trọng số gốc dành 65% cho tải công việc, ứng viên rảnh “An Generalist” đứng đầu, thậm chí một thành viên không có kỹ năng Java cũng xếp thứ hai. Sau khi học và kích hoạt, “Minh Specialist” (thành thạo Java nhưng đang có 3 công việc) lên dẫn đầu đúng theo khuynh hướng của người quản lý.

!hinh recommend | img/ch5_recommend.png | Bảng gợi ý trước và sau khi kích hoạt trọng số mới | 15.5

Bộ trọng số (kỹ năng / tải công việc / kết quả trước đây) chuyển từ 23/65/12% sang 57,2/30,8/12%, tương ứng *α* tăng từ 0,261 lên 0,650. Số lần đoán đúng người đứng đầu tăng từ 0/20 lên 20/20 trên tập học và từ 0/5 lên 5/5 trên tập kiểm định. Kết quả tuyệt đối này chỉ chứng minh quy trình chạy thông suốt từ đầu đến cuối vì cả 25 quyết định đều đồng nhất không nhiễu; bản thân hệ thống cũng tự gắn nhãn “mẫu nhỏ, chỉ để tham khảo”.

### Cách mô phỏng

Chương trình mô phỏng sinh ngẫu nhiên nhiều người quản lý giả lập, mỗi người có một bộ trọng số thật mà thuật toán không biết trước. Với mỗi công việc gồm năm ứng viên ngẫu nhiên, người quản lý chọn theo trọng số thật ở 80% số lần và chọn ngẫu nhiên ở 20% còn lại để phản ánh những yếu tố ngoài hệ thống. Quá trình chấm điểm, tìm kiếm và kiểm định gọi trực tiếp các lớp mã nguồn của TaskPilot nên phản ánh chính xác hành vi sản phẩm. Bốn nhóm người quản lý được thiết lập gồm:

- **Giống trọng số gốc:** hài lòng với cấu hình hiện tại nên không cần thay đổi.
- **Lệch nhẹ sang kỹ năng:** coi trọng kỹ năng hơn một chút (*α* thật ∈ [0,35; 0,50]).
- **Ưu tiên mạnh kỹ năng:** đặt trọng tâm rõ rệt vào chuyên môn (*α* thật ∈ [0,55; 0,80]).
- **Coi trọng kết quả trước đây:** trọng số thật là 30/20/50%, được đưa vào nhằm thử thách giới hạn của thiết kế hiện hành vốn giữ cố định trọng số thứ ba ở mức 12%.

### Bước kiểm định có đáng tin không?

{bang:gate} báo cáo tỉ lệ người quản lý nhận được đề xuất vượt qua bước kiểm định trên mỗi nhóm kịch bản. Mỗi ô tính trên 2.000 người quản lý giả lập với sai số không quá 2,2 điểm phần trăm ở độ tin cậy 95%.

!bang gate | Tỉ lệ có đề xuất đạt kiểm định trong mô phỏng | 5.0 3.8 3.3 3.4
Mẫu học + mẫu kiểm định | Giống trọng số gốc | Lệch nhẹ sang kỹ năng | Ưu tiên mạnh kỹ năng
20 + 5 (mức tối thiểu đang dùng) | 0,4% | 47,3% | 81,9%
20 + 20 | 0,5% | 82,1% | 99,2%
40 + 5 | 0,2% | 51,6% | 84,7%
40 + 20 | 0,2% | 89,3% | 99,3%
100 + 20 | 0,1% | 91,5% | 99,5%
!het

Ở cột “Giống trọng số gốc” (trường hợp không nên thay đổi), chưa tới 1% người quản lý nhận đề xuất sai, chứng tỏ bước kiểm định chặn rất tốt thay đổi nhầm. Ở hai nhóm còn lại, gần như mọi đề xuất qua kiểm định đều nâng cao độ chính xác. Đổi lại, ngưỡng tối thiểu 20 + 5 khá thận trọng khi hơn một nửa nhóm lệch nhẹ sang kỹ năng chưa được cập nhật. Nguyên nhân chính là 5 mẫu kiểm định còn quá ít: tăng mẫu kiểm định từ 5 lên 20 đẩy tỉ lệ này từ 47,3% lên 82,1%, trong khi nhân đôi mẫu học chỉ nâng lên 51,6%. Vì vậy, khi có thêm dữ liệu, hệ thống nên ưu tiên mở rộng phần kiểm định.

### Tìm kiếm lưới so với Online Gradient Descent

Do sản phẩm sử dụng tìm kiếm lưới thay cho OGD như đề cương dự kiến, nhóm đối chiếu trực tiếp tìm kiếm lưới với hai phiên bản OGD: phiên bản thứ nhất học cả ba trọng số theo {ct:ogd}, phiên bản thứ hai chỉ học *α* với hàm mất mát softmax trên năm ứng viên. Mỗi phiên bản khảo sát sáu tốc độ học từ 0,003 đến 1. {bang:so-sanh} thống kê tỉ lệ đoán đúng người đứng đầu trên 400 công việc mới, lấy trung bình trên 1.000 người quản lý. Cột OGD chọn sẵn biến thể và tốc độ học tốt nhất ở từng hàng (cách chọn ưu ái OGD vì thực tế không biết trước tốc độ tối ưu). Cột cuối đánh giá phương án mở rộng lưới hai tham số chưa đưa vào sản phẩm.

!bang so-sanh | Tỉ lệ đoán đúng người đứng đầu trên công việc mới trong mô phỏng | 4.7 1.7 2.1 2.2 2.4 2.4
Nhóm người quản lý | Số mẫu học | Trọng số gốc | OGD tốt nhất | Lưới một tham số | Lưới hai tham số
Giống trọng số gốc | 20 | 100% | 99,9% | 98,0% | 96,0%
Lệch nhẹ sang kỹ năng | 20 | 79,9% | 91,5% | 95,0% | 92,8%
Ưu tiên mạnh kỹ năng | 20 | 55,8% | 89,9% | 95,1% | 92,4%
Coi trọng kết quả trước đây | 20 | 55,6% | 83,4% | 70,4% | 92,6%
Giống trọng số gốc | 100 | 100% | 99,9% | 99,8% | 99,3%
Lệch nhẹ sang kỹ năng | 100 | 80,0% | 95,4% | 98,0% | 97,6%
Ưu tiên mạnh kỹ năng | 100 | 55,8% | 93,7% | 98,4% | 97,7%
Coi trọng kết quả trước đây | 100 | 55,5% | 88,8% | 72,4% | 99,8%
!het

Từ {bang:so-sanh} và đồ thị tại {hinh:ogd}, có ba lý do rõ ràng để chọn tìm kiếm lưới trong giai đoạn hiện tại:

1. **Chính xác hơn khi ít dữ liệu.** Với hai nhóm lệch nhẹ và ưu tiên mạnh kỹ năng ở mốc 20 quyết định, tìm kiếm lưới đạt xấp xỉ 95%, cao hơn OGD (91,5% và 89,9%) dù OGD đã được chọn sẵn tốc độ học tối ưu.
2. **Không phải chọn tốc độ học.** Tốc độ tối ưu của OGD trải rộng từ 0,003 đến 1 tùy nhóm người quản lý. Chọn sai có thể làm độ chính xác sụt hơn 20 điểm phần trăm, trong khi thực tế không có căn cứ biết trước phong cách của từng người.
3. **Lặp lại được kết quả.** Khi xáo trộn thứ tự của cùng 20 quyết định qua 30 lần thử, giá trị *α* do OGD học được lệch nhau trung bình 0,08 giữa cực đại và cực tiểu. Ngược lại, tìm kiếm lưới luôn cho cùng một đáp án để quản trị viên tái kiểm tra.

Mô phỏng cũng làm rõ điểm yếu của thiết kế một tham số: ở nhóm coi trọng kết quả trước đây, tìm kiếm lưới chỉ đạt khoảng 70%, kém hơn OGD học ba trọng số do trọng số thứ ba đang cố định ở 12%.

!hinh ogd | diagrams/out/ch5_ogd.png | Tỉ lệ đoán đúng theo tốc độ học, mô phỏng với 20 quyết định | 15.5

Nếu mở rộng thành lưới hai tham số (232 bộ trọng số), kết quả nhóm này tăng lên 92,6% ở mốc 20 mẫu (và 99,8% ở mốc 100 mẫu), song ba nhóm còn lại giảm từ 2 đến 3 điểm khi mới có 20 quyết định. Vì phần lớn thành viên hiện chưa đủ lịch sử nghiệm thu để tiêu chí thứ ba phát huy tác dụng, nhóm giữ mô hình một tham số và coi lưới hai tham số là bước nâng cấp hợp lý khi dữ liệu dồi dào hơn.

### Kết luận rút ra được

Mô phỏng khẳng định thuật toán tìm lại được sở thích nằm trong phạm vi biểu diễn của công thức, và bước kiểm định chặn được phần lớn thay đổi sai. Tuy nhiên, mô phỏng không chứng minh gợi ý sẽ tốt hơn ngoài thực tế vì con người không quyết định theo một công thức cố định; đến ngày 28/12/2026, hệ thống chưa có mẫu học hợp lệ nào từ người dùng thật. Hơn nữa, thuật toán học cách *đoán đúng lựa chọn của quản lý* chứ không tối ưu năng suất làm việc. Nếu tồn tại thiên vị cá nhân, mô hình có nguy cơ học theo thiên vị đó – thêm một lý do bắt buộc giữ khâu phê duyệt của con người.

## Số liệu vận hành

Phần này đánh giá hiệu năng thực tế và xác định điểm nghẽn hạ tầng dựa trên dữ liệu đọc từ cơ sở dữ liệu và Grafana Cloud ngày 28/12/2026. Phần lớn dữ liệu phát sinh trong quá trình phát triển nên chưa phản ánh lưu lượng thương mại thực tế.

### Mức sử dụng

Hệ thống đang lưu 201 dự án, 186 công việc, 6.496 tin nhắn trong 593 phiên hội thoại với AI, 118 cuộc họp, 42 tệp dự án (khoảng 145 MB) và 14 tài liệu đã chia thành 786 đoạn có vector. Cuộc họp đông nhất từng ghi nhận có hai người tham gia. Luồng ghi hình phía máy chủ đã vận hành với dịch vụ thật: năm bản ghi trong hai ngày 03 và 04/12/2026 dài từ 19 đến 71 giây với dung lượng từ 6,6 đến 26,1 MB.

### Bảng theo dõi trên Grafana

{hinh:grafana} được vận hành từ ngày 23/11/2026 với 38 ô số liệu và biểu đồ theo dõi tình trạng dịch vụ, API, công việc nền, cơ sở dữ liệu, WebSocket, bộ nhớ, cuộc gọi AI, log và trace. Trên biểu đồ, độ trễ thấp phần lớn thời gian khi chỉ có các lượt kiểm tra tự động; vào lúc khoảng 08 giờ 20 phút UTC khi có người dùng thật, độ trễ tăng lên quanh mức 5 giây.

### Thời gian phản hồi của API

Từ ngày 15 đến 28/12/2026, Grafana ghi nhận 174 lượt gọi API thông thường (loại trừ các kết nối giữ lâu nhận câu trả lời AI hoặc thông báo). Thời gian phản hồi trung bình là 2,3 giây và chỉ có 3 lượt xong dưới một giây; riêng API tải danh sách dự án mất khoảng 4 giây, gây độ trễ cảm nhận rõ rệt.

!hinh grafana | img/ch5_grafana.png | Bảng theo dõi TaskPilot trên Grafana Cloud, chụp ngày 28/12/2026 | 14.6

Để tìm nguyên nhân gốc, nhóm so sánh cùng một truy vấn tìm công việc nền ở hai phía. Bên trong PostgreSQL câu lệnh chỉ chạy 0,08 mili giây, nhưng phía backend phải đợi trung bình 226 mili giây mới nhận kết quả. Như vậy, gần như toàn bộ thời gian nằm ở đường truyền mạng xuyên châu lục: theo tài liệu của Hugging Face, Space miễn phí đặt ở Mỹ [@hf-region], còn cơ sở dữ liệu Supabase của nhóm đặt ở Singapore.

Mỗi yêu cầu API thực hiện nhiều lượt khứ hồi nên độ trễ cộng dồn nhanh chóng. Thí nghiệm cục bộ so sánh cùng một bản backend trong hai điều kiện: cơ sở dữ liệu trên cùng máy và cơ sở dữ liệu chèn thêm 226 mili giây mỗi lượt. {bang:do-tre} xác nhận chỉ riêng khoảng cách mạng đã biến các API vài chục mili giây thành xấp xỉ 2 giây, đồng thời kéo thời gian khởi động ứng dụng từ 25 lên 81 giây.

!bang do-tre | Thời gian phản hồi của bốn API theo độ trễ đến cơ sở dữ liệu | 6.6 4.3 4.6
API | CSDL trên cùng máy | Thêm 226 ms mỗi lượt
Danh sách dự án | 30 ms | 2.461 ms
Danh sách phiên trò chuyện với AI | 25 ms | 1.623 ms
Thông tin người dùng | 26 ms | 1.846 ms
Số thông báo chưa đọc | 26 ms | 1.650 ms
!het

Phân rã một yêu cầu dài 2,32 giây trên bản triển khai cho thấy riêng bước kiểm tra tài khoản và phiên đăng nhập đã mất 1,45 giây. Do phải khóa quyền ngay khi tài khoản bị khóa, nhóm không thể bỏ khâu kiểm tra này mà tối ưu số lượt hỏi đáp. Trước đây tài khoản và phiên đọc trong hai giao dịch riêng (mỗi giao dịch hai lượt); ngày 28/12/2026, nhóm gộp chúng thành một truy vấn duy nhất để cắt giảm ba lượt mỗi yêu cầu. {bang:do-tre-sau} so sánh hai phiên bản dưới cùng điều kiện trễ mạng 226 mili giây.

!bang do-tre-sau | Bốn API trước và sau khi gộp bước kiểm tra đăng nhập | 5.5 2.3 2.3 2.7 2.7
API | Số lượt, bản trước | Số lượt, bản sau | Thời gian, bản trước | Thời gian, bản sau
Danh sách dự án | 8 | 5 | 1.652 ms | 958 ms
Danh sách phiên trò chuyện với AI | 7 | 4 | 1.649 ms | 944 ms
Thông tin người dùng | 8 | 5 | 2.003 ms | 1.191 ms
Số thông báo chưa đọc | 7 | 4 | 1.957 ms | 1.114 ms
!het

Số liệu bản trước không trùng khớp với {bang:do-tre} do hai lượt đo dùng hai tài khoản có lượng dữ liệu khác nhau, và nhóm chưa đo lại trên bản triển khai vốn có CPU yếu hơn. Phần độ trễ còn lại đến từ chính khoảng cách địa lý, do đó cách khắc phục triệt để vẫn là đặt backend và cơ sở dữ liệu trong cùng một vùng.

### Khả năng chịu tải của trò chuyện

Phép thử tải WebSocket kiểm tra độ ổn định và độ trễ khi nhiều người ở cùng một phòng trò chuyện. Chương trình mô phỏng 10, 50 và 100 thành viên trong một dự án trên cùng máy cá nhân, mỗi người giữ một kết nối riêng; một người gửi 20 tin nhắn với tốc độ một tin mỗi giây ({bang:tai-ws}).

!bang tai-ws | Thời gian nhận tin theo số người trong phòng trò chuyện | 2.6 4.2 2.9 2.9 2.9
Số người | Số tin nhận được | Trung vị | 95% số tin | Lâu nhất
10 | 200/200 | 60 ms | 97 ms | 137 ms
50 | 1.000/1.000 | 193 ms | 361 ms | 481 ms
100 | 2.000/2.000 | 412 ms | 888 ms | 1.310 ms
!het

Toàn bộ tin nhắn đều tới đủ và không có kết nối nào bị ngắt. Tuy nhiên, thời gian nhận tăng gần như tuyến tính với số người do lựa chọn bảo mật: backend lần lượt tái xác thực quyền từng người nhận trong cơ sở dữ liệu (mỗi người năm lượt khứ hồi) trước khi chuyển tin. Khi lặp lại thí nghiệm với độ trễ 226 mili giây như bản triển khai (gửi ba tin liên tiếp), người nhận cuối thấy tin sau trung bình 5,4 giây ở phòng 2 người, 9,0 giây ở phòng 5 người và 14,6 giây ở phòng 10 người – chậm thêm khoảng 1,2 giây cho mỗi người gia nhập. Nhóm giữ nguyên bước kiểm tra để bảo vệ dữ liệu; hướng khắc phục đúng là gom phép kiểm tra quyền của toàn bộ người nhận vào một truy vấn duy nhất và đặt cơ sở dữ liệu cùng vùng với backend.

### Thời gian trả lời của trợ lý AI

Trong giai đoạn từ ngày 01/11 đến 28/12/2026, hệ thống ghi lại thời gian hoàn tất của 38 lượt hỏi đáp với Copilot. Một nửa số lượt xong trong 11,6 giây, ba phần tư xong trong 22,5 giây và có 5 lượt chạm ngưỡng giới hạn 60 giây. Thời gian phản hồi kéo dài vì một câu hỏi phức tạp có thể cần mô hình suy luận tới bốn vòng xen kẽ các lời gọi hàm công cụ.

### Tính sẵn sàng

Trong 13 ngày gần nhất, Grafana nhận tín hiệu của backend trong khoảng 64% thời gian, với hai đợt gián đoạn dài nhất khoảng 60 và 44 giờ. Nguyên nhân khả dĩ nhất là Hugging Face tự đưa Space miễn phí vào trạng thái ngủ sau 48 giờ không có người truy cập [@hf-sleep]. Khi có người dùng quay lại, backend cần 92 đến 103 giây để khởi động. Vì vậy, cần mở hệ thống trước vài phút khi trình diễn và chuyển sang máy chủ duy trì thường trực nếu vận hành lâu dài.

## Đối chiếu với mục tiêu và đề cương

### Mức độ hoàn thành mục tiêu

{bang:ket-qua} đối chiếu kết quả thực tế với tám mục tiêu ở Chương 1. Mức “Đạt một phần” cho biết chức năng đã chạy đầy đủ về mặt kỹ thuật nhưng một phần yêu cầu chưa được kiểm chứng trên quy mô người dùng thực tế.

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

Bên cạnh tám mục tiêu trên, nhóm đã hoàn thành bốn chức năng vốn được xếp vào hướng phát triển trong đề cương: phụ đề trực tiếp, tóm tắt cuộc họp bằng AI, chia sẻ màn hình và lịch họp tổng hợp.

### Thay đổi so với đề cương

Trong quá trình thực hiện, một số lựa chọn công nghệ được điều chỉnh so với dự kiến ban đầu nhằm thích ứng với ràng buộc hạ tầng và đơn giản hóa bảo trì ({bang:thay-doi}).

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

Người đọc cần cân nhắc năm giới hạn sau khi sử dụng các kết quả trong chương này:

- **Độ chính xác RAG mới đo trên bộ tài liệu nhỏ.** Bộ dữ liệu chỉ gồm 38 đoạn và do Claude soạn theo yêu cầu của nhóm. Trên 40 câu hỏi do con người viết (UIT-ViQuAD 2.0), tỉ lệ đúng chỉ đạt 72,5% do điểm yếu trước giả định sai, nên cần kiểm chứng lại trên tài liệu của một dự án thật.
- **Thử tải mới chạy trên máy cá nhân.** Phép thử trò chuyện 100 người chỉ kéo dài 20 giây và chưa chạy trên bản triển khai. Nhóm cũng chưa thử họp 4 đến 6 người thật hay cho nhiều người cùng xem lại một bản ghi, nên báo cáo không nêu số liệu độ trễ video.
- **Trọng số thích ứng chưa có dữ liệu thật.** Mọi kết quả hiện tại đến từ kịch bản dựng sẵn và mô phỏng.
- **Kiểm thử tự động sử dụng mô hình AI giả lập.** Hành vi với mô hình thật mới qua một số lượt thử thủ công nên kết quả có thể thay đổi khi nhà cung cấp cập nhật mô hình.
- **Kiểm thử trình duyệt chỉ chạy trên Chromium.** Nhóm chưa kiểm tra tự động trên Firefox và Safari.
