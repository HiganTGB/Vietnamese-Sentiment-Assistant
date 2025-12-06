import csv
import io

# Dữ liệu bạn đã yêu cầu: Văn bản | Rating (1-5)
# Lưu ý: Các dòng được nhập vào đây dưới dạng chuỗi văn bản lớn
data_raw = ["""Hôm nay nhặt được tiền, thật may mắn!|5
Gặp đúng người cần gặp, vận may bất ngờ.|4
Cỏ 4 lá mang lại năng lượng tích cực cho tôi.|4
Tôi đã trúng giải nhỏ, vui quá chừng!|5
Mọi chuyện suôn sẻ hơn tôi nghĩ, thật may mắn.|5
Đi đường gặp lộc, ngày mai sẽ tốt đẹp thôi.|4
Nhờ có bùa hộ mệnh này mà tôi luôn bình an.|5
Cơ hội này là do may mắn trời cho.|5
Đúng là chuột sa chĩnh gạo, quá hời.|5
Tôi cảm thấy rất may mắn khi có bạn.|4
Không ai tin tôi thắng nhờ may mắn đâu.|4
Thắng liên tục ba ván bài.|5
Tôi tin vào bói toán hôm nay.|4
Chiếc áo này mang lại may mắn cho tôi.|4
Đây là một ngày may mắn.|5
Làm gì cũng thành công.|5
May mắn là một phần, nỗ lực mới là chính.|3
Chỉ là sự tình cờ thôi, không phải may mắn.|3
Thua nhưng không buồn, vì đã cố gắng hết sức.|3
Kết quả này nằm trong dự đoán của tôi.|3
Thấy mọi người nói vậy nên tôi cũng tin.|3
Thành công là 99% nỗ lực, 1% may mắn.|3
Tôi tin vào duyên số và định mệnh hơn.|3
Việc này không liên quan đến may mắn.|3
Tôi không quá quan tâm đến may mắn.|3
Việc thắng thua là chuyện bình thường.|3
Mọi thứ diễn ra theo lẽ tự nhiên.|3
Họ nói thế nào cũng được, tôi không bận tâm.|3
Vận may chỉ là lời an ủi.|3
Tôi đã làm mất chiếc vòng may mắn.|2
Cả tuần nay xui xẻo liên tục, quá tệ!|1
Luật bất thành văn nói tôi sẽ thất bại.|2
Cầu mãi mà chẳng thấy may mắn đâu cả.|1
Số 13 luôn mang lại rắc rối cho tôi.|2
Trượt xổ số rồi, xui xẻo cả ngày.|1
Ván này tôi thua vì quá đen đủi.|1
Tôi không bao giờ tin vào những điều may rủi.|2
Chắc chắn là vận rủi đang theo tôi.|1
Hôm nay tôi đã gặp phải nhiều chuyện không may.|2
Phép màu đã không xảy ra với tôi.|1
Đúng là đen đủi hết sức tưởng tượng.|1
Vận may đã quay lưng với tôi rồi.|1
Cuộc đời không dễ dàng như tôi nghĩ.|2
Đây là sự thật nghiệt ngã, không phải xui xẻo.|2
Thật là một ngày tồi tệ.|1
Đừng bao giờ dựa vào may mắn.|2
Tôi làm mất tiền trên đường đi.|1
Hỏng xe đúng lúc cần.|2
Gặp tai nạn nhỏ, thật xui xẻo.|1
Tự nhiên mất điện thoại.|1
Mọi nỗ lực đều vô ích.|2""",
            """Anh ấy/cô ấy là tất cả đối với tôi.|5
Tình yêu đích thực đã đến với tôi.|5
Tôi cảm thấy rất hạnh phúc khi ở bên gia đình.|5
Bạn bè luôn ủng hộ tôi vô điều kiện.|5
Mối quan hệ này thật sự rất tuyệt vời.|4
Chúng tôi hiểu nhau mà không cần nói.|4
Những khoảnh khắc ấm áp bên người thân.|5
Tôi tin tưởng hoàn toàn vào người yêu.|4
Cảm ơn vì đã luôn ở bên cạnh tôi.|5
Tình bạn này sẽ kéo dài mãi mãi.|4
Thật may mắn khi có những người bạn tốt.|5
Tôi không biết phải gọi mối quan hệ này là gì.|3
Mọi chuyện diễn ra bình thường, không có gì mới.|3
Chúng tôi vẫn là bạn bè, không hơn không kém.|3
Tôi không có ý kiến về chuyện tình cảm của họ.|3
Mối quan hệ này đang ở trạng thái cân bằng.|3
Tôi chỉ quan tâm đến công việc lúc này.|3
Mọi người đều có cuộc sống riêng của mình.|3
Gia đình vẫn ổn, không có biến cố gì.|3
Chúng tôi giữ khoảng cách vừa phải.|3
Tôi đã mất niềm tin vào tình yêu.|1
Cảm thấy cô đơn và thất vọng về tình bạn.|1
Mối quan hệ này đang dần trở nên tồi tệ.|2
Anh ấy/cô ấy đã phản bội tôi.|1
Chúng tôi thường xuyên cãi vã vì những chuyện nhỏ.|2
Tôi đang rất buồn và muốn khóc.|1
Không ai hiểu được cảm xúc của tôi lúc này.|2
Tôi cảm thấy bị bỏ rơi và cô lập.|1
Gia đình không ủng hộ quyết định của tôi.|2
Mối quan hệ độc hại và tiêu cực.|1
Tôi đang cố gắng quên đi người cũ.|2
Họ không còn nói chuyện với nhau nữa.|2
Tôi cảm thấy mệt mỏi với những rắc rối này.|1
Thật khó để tin tưởng ai đó lần nữa.|2
Sự chia ly này khiến tôi đau lòng.|1
Tôi không muốn gặp lại người đó.|2
Chúng tôi đã quyết định kết thúc.|2
Không còn cảm xúc gì với nhau.|3
Tôi đang tìm kiếm một mối quan hệ mới.|3
Mối quan hệ này có vẻ phức tạp.|3
Tôi đang chờ đợi một câu trả lời.|3
Chúng tôi có nhiều điểm khác biệt.|3
Cảm thấy nhẹ nhõm sau khi chia tay.|4
Bắt đầu một chương mới trong tình yêu.|4
Tôi đã học được rất nhiều điều.|4
Mọi chuyện sẽ tốt hơn thôi.|5
Tôi quyết định tha thứ cho họ.|4""",
            """Thị trường chứng khoán tăng mạnh hôm nay.|5
Chính sách kích cầu kinh tế đã phát huy hiệu quả.|5
Lợi nhuận quý này vượt xa mong đợi của chúng tôi.|4
Đầu tư vào công nghệ này là một quyết định sáng suốt.|5
Mức lạm phát đang được kiểm soát tốt.|4
Các chỉ số kinh tế vĩ mô đều rất tích cực.|5
Quỹ đầu tư của tôi đạt mức sinh lời kỷ lục.|5
Việc mở cửa thị trường là tín hiệu đáng mừng.|4
Giá vàng ổn định, thu hút thêm nhà đầu tư.|4
Ngân hàng trung ương đã hạ lãi suất thành công.|5
Tình hình thị trường hiện tại không có nhiều biến động.|3
Các chuyên gia giữ thái độ trung lập về triển vọng.|3
Chính phủ chưa đưa ra quyết định cuối cùng.|3
Số liệu thất nghiệp duy trì ở mức trung bình.|3
Giá dầu vẫn giữ nguyên mức cũ trong tuần này.|3
Tôi không có ý kiến về báo cáo tài chính đó.|3
Dòng tiền đang luân chuyển chậm và đều.|3
Các công ty lớn không tăng trưởng cũng không sụt giảm.|3
Chỉ số giá tiêu dùng không thay đổi nhiều.|3
Việc sáp nhập không tạo ra sự khác biệt lớn.|3
Thị trường bất động sản đang đóng băng.|1
Công ty phải đối mặt với nguy cơ phá sản.|1
Lãi suất tăng cao gây áp lực nặng nề lên doanh nghiệp.|2
Đầu tư vào lĩnh vực này là một sai lầm lớn.|1
Mức lạm phát vượt quá tầm kiểm soát.|1
Số liệu việc làm giảm sâu hơn dự kiến.|2
Chuỗi cung ứng toàn cầu đang gặp nhiều rắc rối.|2
Giá cổ phiếu của công ty đó đã chạm đáy.|1
Khả năng suy thoái kinh tế là rất cao.|1
Các khoản nợ công đang ngày càng chồng chất.|2
Chính sách thuế mới gây ra sự bất mãn.|2
Doanh thu quý này thấp hơn nhiều so với dự báo.|1
Dòng vốn nước ngoài đang rút khỏi thị trường.|2
Sự cạnh tranh gay gắt đang giết chết các doanh nghiệp nhỏ.|1
Nhiều nhà đầu tư đang hoảng loạn bán tháo.|1
Giá hàng hóa tăng phi mã, người dân khó khăn.|2
Cổ phiếu này không còn tiềm năng tăng trưởng.|2
Tôi đã bán hết để cắt lỗ.|1
Các biện pháp thắt chặt chi tiêu được ban hành.|3
Việc giải ngân đang bị trì hoãn.|2
Kỳ vọng vào quý tới là không cao.|3
Sự điều chỉnh thị trường là cần thiết.|3
Các nhà đầu tư thận trọng hơn.|3
Không có dấu hiệu phục hồi rõ rệt.|2
Đây là một tín hiệu báo động đỏ.|1""","""
Đội tuyển Việt Nam đã giành chiến thắng lịch sử!|5
Cú sút phạt đó thật sự quá đẳng cấp.|5
Cảm giác thật tuyệt vời sau buổi tập cường độ cao.|4
Vận động viên đó đã phá kỷ lục thế giới.|5
Tinh thần đồng đội của họ rất đáng học hỏi.|4
Trận đấu này quá kịch tính và hấp dẫn.|5
Tôi tin rằng đội nhà sẽ vô địch.|4
Chiến thuật của huấn luyện viên rất thông minh.|5
E-Sports đang phát triển rất mạnh mẽ.|4
Chúng tôi sẽ cố gắng hết sức trong giải đấu này.|4
Kết quả hòa là một kết quả công bằng cho cả hai đội.|3
Trận đấu diễn ra bình thường, không có nhiều điểm nhấn.|3
Huấn luyện viên nói không có gì đáng lo ngại.|3
Buổi tập hôm nay chỉ ở mức độ nhẹ.|3
Tôi không có nhận xét gì về phong độ của cầu thủ đó.|3
Các cổ động viên giữ thái độ trung lập.|3
Trọng tài đã đưa ra một quyết định chấp nhận được.|3
Giải đấu này chỉ mang tính giao hữu.|3
Họ chơi đúng như những gì tôi mong đợi.|3
Việc thay người không thay đổi cục diện trận đấu.|3
Thất bại này là một sự thất vọng lớn.|1
Cầu thủ đó đã chơi quá tệ, mắc nhiều sai lầm.|1
Trọng tài xử lý thiên vị, thật bất công.|2
Đội nhà thua vì thiếu tinh thần chiến đấu.|2
Tôi cảm thấy rất chán nản sau trận thua này.|1
Cơ sở vật chất của sân vận động quá tồi tàn.|2
Đây là màn trình diễn tệ nhất mà tôi từng xem.|1
Chiến thuật của đội bị đối thủ bắt bài.|2
Huấn luyện viên cần phải từ chức ngay lập tức.|1
Chấn thương này ảnh hưởng nghiêm trọng đến sự nghiệp.|1
Trận đấu đã bị hủy vì lý do thời tiết.|2
Tôi đã đặt cược nhầm đội rồi.|2
Khán giả la ó phản đối quyết định của trọng tài.|2
Tôi mất động lực để tiếp tục tập luyện.|1
Cầu thủ chủ chốt bị thẻ đỏ một cách vô lý.|1
Kết thúc buồn bã cho mùa giải này.|1
Thua liên tiếp ba trận đấu.|2
Họ không đủ thể lực để theo kịp đối thủ.|2
Anh ta đã bỏ lỡ một cơ hội ghi bàn rõ rệt.|1
Đây là một sự sỉ nhục cho bóng đá.|1
Các vận động viên đã có sự chuẩn bị tốt.|4
Tôi rất thích xem môn thể thao này.|4
Chỉ cần cải thiện thêm một chút.|3
Họ cần xem lại cách tổ chức giải đấu.|2
Cảm thấy đau cơ sau khi tập luyện.|2
""",
            """Giáo sư giải thích bài giảng rất dễ hiểu.|5
Khóa học này mang lại kiến thức vô cùng bổ ích.|5
Tôi đã đạt điểm A tuyệt đối cho môn học này.|5
Nội dung chương trình học rất thú vị và cập nhật.|4
Bài tập về nhà giúp tôi hiểu sâu hơn vấn đề.|4
Tôi rất thích cách giảng dạy truyền cảm hứng này.|5
Thầy cô luôn sẵn lòng hỗ trợ sinh viên.|4
Việc nghiên cứu đề tài này rất có ý nghĩa.|5
Đã vượt qua kỳ thi với kết quả xuất sắc.|4
Không khí học tập trong lớp rất tích cực.|4
Môn học này có vẻ không quá khó cũng không quá dễ.|3
Chương trình học tập ở mức cơ bản, chấp nhận được.|3
Thầy cô chỉ giảng theo giáo trình, không có gì mới.|3
Điểm số của tôi nằm ở mức trung bình của lớp.|3
Tôi chưa có nhận xét gì đặc biệt về môn học này.|3
Việc học trực tuyến mang lại sự tiện lợi vừa phải.|3
Không có nhiều tương tác trong giờ học.|3
Thời gian học khá dài, hơi buồn ngủ.|3
Bài thi không gây bất ngờ, đúng như dự đoán.|3
Tôi đang xem xét liệu có nên theo học tiếp không.|3
Tôi không hiểu gì về bài giảng ngày hôm nay.|1
Giáo viên chấm điểm quá khắt khe và không công bằng.|2
Môn học này quá khó và phức tạp, tôi bỏ cuộc.|1
Tài liệu học tập cũ kỹ và lỗi thời.|2
Kỳ thi cuối kỳ quá dài và áp lực.|1
Tôi cảm thấy rất chán nản với cách dạy này.|1
Đã trượt môn học này, thật tệ.|1
Hệ thống đăng ký môn học quá rắc rối.|2
Tôi phải tự học gần như toàn bộ kiến thức.|2
Giáo trình in sai quá nhiều lỗi.|1
Đề tài nghiên cứu quá mơ hồ, không rõ ràng.|2
Buổi thảo luận nhóm diễn ra không hiệu quả.|2
Tôi cảm thấy bị bỏ lại phía sau.|1
Việc nộp bài tập trực tuyến thường xuyên bị lỗi.|2
Môn học này thật lãng phí thời gian và tiền bạc.|1
Giáo viên không trả lời các câu hỏi của tôi.|2
Kết quả thi không phản ánh đúng năng lực.|1
Tôi sẽ không bao giờ học lại môn này.|1
Cần có sự điều chỉnh lớn về phương pháp giảng dạy.|2
Giáo sư nên dành thêm thời gian cho phần thực hành.|3
Việc học thêm này là cần thiết.|3
Phòng học quá nóng, khó tập trung.|2
Đây là một trải nghiệm học tập đáng quên.|1
Tôi đã học được điều gì đó mới.|4
Bài giảng cần được trình bày rõ ràng hơn.|2
Cảm thấy sẵn sàng cho thử thách mới.|4""",
            """Giá trị bất động sản của tôi đã tăng gấp đôi.|5
Tôi vừa hoàn thành việc mua căn nhà đầu tiên.|5
Việc quản lý tài sản đã mang lại sự yên tâm.|4
Tài sản thừa kế này là một món quà vô giá.|5
Tôi cảm thấy rất an toàn về mặt tài chính.|4
Quyết định bán cổ phiếu đúng thời điểm là thiên tài.|5
Việc đầu tư vào vàng đã chứng minh là khôn ngoan.|4
Tôi đã tìm được luật sư tài sản rất đáng tin cậy.|4
Kế hoạch nghỉ hưu của tôi đang rất tốt.|5
Đã thanh toán hết các khoản nợ thế chấp.|5
Tài sản hiện tại đủ cho nhu cầu cơ bản.|3
Quy trình định giá tài sản diễn ra bình thường.|3
Tôi không có ý kiến gì về việc phân chia tài sản.|3
Các tài liệu liên quan đến tài sản đang được xem xét.|3
Việc thuê nhà không quá đắt cũng không quá rẻ.|3
Chúng tôi quyết định giữ tài sản ở trạng thái hiện tại.|3
Việc phân chia tài sản được thực hiện công bằng.|3
Tôi đang tìm hiểu thêm về các loại tài sản khác.|3
Thông tin về tài sản này khá mơ hồ.|3
Việc đóng thuế tài sản diễn ra theo quy định.|3
Giá nhà đất đang lao dốc không phanh.|1
Tôi bị mất một khoản tiền lớn vì đầu tư sai lầm.|1
Các tranh chấp về thừa kế kéo dài quá lâu.|2
Tài sản của tôi bị định giá thấp hơn giá trị thực.|2
Tôi đang phải đối mặt với nguy cơ bị tịch thu tài sản.|1
Thuế bất động sản tăng quá cao, thật vô lý.|1
Việc bán tài sản đang gặp nhiều khó khăn.|2
Có sự gian lận trong các giấy tờ sở hữu.|1
Tôi cảm thấy tuyệt vọng về tình hình tài chính.|1
Việc bảo hiểm tài sản quá đắt đỏ.|2
Phải chi một số tiền lớn để sửa chữa tài sản.|2
Các khoản nợ đang chồng chất lên tài sản.|1
Tôi đã bị lừa mất một phần tài sản.|1
Kế hoạch tài chính cá nhân đã bị phá sản.|2
Luật sư không bảo vệ được quyền lợi của tôi.|2
Thị trường chứng khoán đã lấy đi của tôi mọi thứ.|1
Tôi không có tài sản đáng kể nào để lại.|1
Việc này gây ra căng thẳng lớn trong gia đình.|2
Phải bán tháo tài sản để trả nợ.|1
Tôi phải làm lại từ đầu.|2
Tôi đang cố gắng tiết kiệm từng chút một.|3
Cần phải có sự chuẩn bị tốt hơn.|3
Việc bán tài sản là cần thiết.|3
Tôi đang tìm kiếm lời khuyên từ chuyên gia.|3
Giá thị trường không phản ánh đúng giá trị.|2
Đây là một bài học đắt giá.|1""","""
Thái độ phục vụ của nhân viên cực kỳ chuyên nghiệp.|5
Cô ấy luôn niềm nở và sẵn sàng giúp đỡ.|5
Tôi rất ấn tượng với cách ứng xử lịch sự này.|4
Tinh thần làm việc của đội ngũ này thật sự nhiệt huyết.|5
Cách anh ấy giải quyết vấn đề rất khéo léo.|4
Họ luôn giữ thái độ tích cực trong mọi tình huống.|5
Sự tôn trọng mà họ dành cho khách hàng là tuyệt vời.|4
Tác phong làm việc nhanh nhẹn và hiệu quả.|5
Giữ lời hứa và đúng hẹn là điểm mạnh của họ.|4
Tôi cảm thấy được chào đón và quan tâm.|5
Thái độ của anh ấy/cô ấy hoàn toàn trung lập.|3
Họ chỉ làm đúng trách nhiệm, không hơn không kém.|3
Cách ứng xử này khá bình thường, không có gì nổi bật.|3
Tôi không thể đánh giá được thái độ của họ.|3
Nhân viên trả lời một cách thờ ơ, không cảm xúc.|3
Cách họ đối phó với tình huống khá máy móc.|3
Tôi nghĩ họ đã cố gắng hết sức.|3
Không có biểu hiện tiêu cực hay tích cực nào.|3
Tôi chỉ nhận xét về chất lượng sản phẩm thôi.|3
Anh ta giữ im lặng suốt buổi làm việc.|3
Thái độ của nhân viên cực kỳ hách dịch và coi thường.|1
Anh ấy/cô ấy nói chuyện rất thô lỗ và cộc cằn.|1
Tôi cảm thấy bị xúc phạm bởi cách ứng xử này.|1
Họ hành động thiếu chuyên nghiệp và vô trách nhiệm.|2
Nhân viên đổ lỗi cho khách hàng một cách trắng trợn.|1
Thái độ bất cần và thiếu tôn trọng.|1
Họ giải quyết vấn đề một cách miễn cưỡng.|2
Tôi cảm thấy khó chịu với sự chậm chạp này.|2
Người đó tỏ ra kiêu ngạo và không thân thiện.|1
Cách ứng xử này không thể chấp nhận được.|1
Họ phớt lờ yêu cầu của tôi một cách cố ý.|2
Thái độ phục vụ lạnh nhạt và vô tâm.|2
Làm việc cẩu thả, không có trách nhiệm.|1
Cô ấy đã ngắt lời tôi một cách đột ngột.|2
Tôi sẽ khiếu nại về thái độ này.|1
Họ không có một chút nhiệt tình nào.|2
Cách hành xử thiếu văn minh.|1
Tôi đã bị lừa dối bởi thái độ giả tạo này.|1
Thái độ này cần được cải thiện nghiêm trọng.|2
Tôi muốn một lời xin lỗi chính thức.|2
Họ đã thể hiện sự kiên nhẫn nhất định.|3
Tôi chỉ hơi bối rối về cách nói chuyện đó.|3
Việc này không phải là lỗi của họ.|3
Họ nên học cách kiểm soát cảm xúc.|2
Thật là một sự xúc phạm.|1""",
            """Tôi đánh giá sản phẩm này 5 sao, hoàn toàn xứng đáng.|5
Bài đánh giá này rất chi tiết và khách quan.|4
Mức xếp hạng cao phản ánh đúng chất lượng dịch vụ.|5
Kết quả khảo sát cho thấy sự hài lòng tuyệt đối.|5
Những bình luận tích cực đã thuyết phục tôi mua.|4
Tôi rất tin tưởng vào đánh giá từ người dùng này.|5
Phần review phim này vô cùng xuất sắc.|4
Điểm số 10/10 là hoàn toàn hợp lý.|5
Lời khen của chuyên gia rất có giá trị.|4
Nhìn chung, đây là một đánh giá rất tốt.|5
Tôi không thể quyết định giữa hai mức đánh giá.|3
Phần bình luận chỉ mang tính chất tham khảo.|3
Các ý kiến trái chiều tạo nên sự cân bằng.|3
Tôi chỉ xem qua các đánh giá nhưng chưa đọc kỹ.|3
Phần rating này không có gì đặc biệt.|3
Mọi người đều cho điểm trung bình.|3
Tôi không quá tin vào các bài đánh giá có trả phí.|3
Phần phản hồi chỉ nhắc lại thông tin sản phẩm.|3
Khảo sát này không đủ cơ sở để kết luận.|3
Tôi sẽ xem xét thêm trước khi đưa ra đánh giá.|3
Bài đánh giá này rõ ràng là sai sự thật.|1
Mức xếp hạng thấp một cách đáng ngờ.|1
Tôi không đồng ý với những bình luận tiêu cực đó.|2
Khảo sát này đầy rẫy các câu hỏi mơ hồ.|2
Điểm 1/5 là quá đáng, không công bằng.|2
Phần review này chỉ toàn những lời chê bai vô căn cứ.|1
Tôi cảm thấy bị đánh lừa bởi các đánh giá ảo.|1
Các bình luận tiêu cực đang gây tổn hại lớn.|1
Họ đã cố tình hạ thấp điểm số của chúng tôi.|2
Phần đánh giá này chỉ là sự sao chép.|2
Tôi rất thất vọng với kết quả xếp hạng này.|1
Nhiều người dùng phàn nàn về vấn đề tương tự.|2
Các đánh giá này đã làm tôi mất niềm tin.|1
Khó có thể tin vào những gì họ viết.|2
Phần bình luận quá ít thông tin, vô ích.|2
Đây là một đánh giá cực kỳ thiên vị.|1
Tôi đã xóa hết các đánh giá tiêu cực.|2
Kết quả khảo sát không đại diện cho tất cả.|1
Họ chỉ trích mà không đưa ra giải pháp.|2
Bài review này có vẻ hơi quá lời.|3
Cần có thêm bằng chứng cho đánh giá này.|3
Tôi không thấy điểm nào để chê.|4
Một đánh giá rất công tâm.|4
Phần nhận xét này quá ngắn.|3
Tôi không có ấn tượng tốt lắm.|2""","""Thời tiết hôm nay thật tuyệt vời, nắng ấm áp.|5
Dự báo cho biết cuối tuần sẽ có nắng đẹp.|4
Cảm giác se lạnh này rất dễ chịu.|4
Tôi yêu những ngày trời quang mây tạnh.|5
Mưa rào giúp không khí trở nên mát mẻ.|4
Đây là thời tiết lý tưởng cho buổi dã ngoại.|5
Bầu trời trong xanh, không một gợn mây.|5
Gió thổi nhẹ nhàng, rất thư giãn.|4
Tôi cảm thấy rất phấn chấn nhờ ánh nắng.|4
Thời tiết này rất tốt cho sức khỏe.|5
Dự báo thời tiết nói ngày mai sẽ có mưa phùn.|3
Nhiệt độ duy trì ở mức trung bình của mùa.|3
Trời hơi âm u, nhưng không có mưa.|3
Không khí khá khô, cần chú ý dưỡng ẩm.|3
Dự báo thời tiết không đưa ra cảnh báo gì đặc biệt.|3
Cảm giác không nóng cũng không lạnh.|3
Mây mù che phủ nhưng không ảnh hưởng nhiều.|3
Đây là kiểu thời tiết quen thuộc của tháng này.|3
Mọi thứ vẫn diễn ra như thường lệ.|3
Độ ẩm không khí ở mức chấp nhận được.|3
Cơn mưa lớn đã làm ngập lụt nhiều nơi.|1
Thời tiết quá nóng bức, không thể chịu nổi.|1
Tôi ghét những ngày trời đầy sương mù ẩm ướt.|2
Dự báo thời tiết sai hoàn toàn, thật tệ.|2
Bão đang đến gần, mọi thứ bị hủy bỏ.|1
Cái lạnh cắt da cắt thịt này làm tôi ốm.|1
Trời mưa suốt cả ngày, rất buồn chán.|2
Khói bụi làm không khí trở nên ngột ngạt.|2
Sét đánh đã làm mất điện toàn khu vực.|1
Tuyết rơi quá dày gây cản trở giao thông.|2
Nắng gắt làm cây cối khô héo.|1
Cảm thấy đau đầu vì áp suất không khí thay đổi.|2
Dự báo có gió lớn, rất nguy hiểm.|1
Thời tiết thay đổi thất thường, dễ bị bệnh.|2
Mưa đá đã gây thiệt hại lớn cho mùa màng.|1
Tôi không thể ra ngoài vì trời quá lạnh.|1
Thật xui xẻo khi đi du lịch gặp bão.|1
Thời tiết này làm tôi mất hết hứng thú.|2
Dự báo cho biết mưa sẽ kéo dài cả tuần.|2
Không khí quá khô, tôi bị dị ứng.|2
Tôi cảm thấy tuyệt vọng với thời tiết này.|1
Cầu mong trời đừng mưa nữa.|2
Hy vọng ngày mai sẽ nắng lên.|4
Cảm ơn vì đã có gió mát.|4
Thật là một ngày kinh khủng.|1
Tôi không tin vào dự báo này.|2"""
            ,"""Code base này sạch sẽ và dễ maintain.|5
Tôi đã debug xong lỗi khó nhất, thật tuyệt vời!|5
Ngôn ngữ Python giúp tôi hoàn thành dự án nhanh chóng.|4
Đồng nghiệp hỗ trợ rất nhiệt tình và chuyên nghiệp.|5
Framework mới này có hiệu suất vượt trội.|5
Tìm thấy tài liệu chính xác ngay lần đầu tìm kiếm.|4
Deploy thành công phiên bản mới mà không có bug.|5
Tôi rất thích làm việc với công nghệ AI này.|5
Buổi code review hôm nay rất hiệu quả.|4
Việc học Rust thật thú vị và đầy thách thức.|4
Dự án đang tiến triển theo đúng lộ trình đã đặt ra.|3
Phần mềm này hoạt động ổn định, không có lỗi lớn.|3
Tôi đang chờ phản hồi từ mentor về code của mình.|3
Thư viện này đáp ứng đủ yêu cầu cơ bản.|3
Buổi họp Scrum hôm nay diễn ra bình thường.|3
Tôi chỉ làm theo tài liệu hướng dẫn, không có sáng tạo.|3
Môi trường phát triển hơi chậm, nhưng vẫn dùng được.|3
Việc refactor code không mang lại cải thiện rõ rệt.|3
Phải chuyển sang một ngôn ngữ lập trình khác.|3
Tôi đang tìm kiếm một công cụ debug mới.|3
Thư viện này đã bị deprecated, thật tệ.|1
Code spaghetti này khiến tôi muốn bỏ cuộc.|1
Không thể reproduce được bug, rất bực mình.|2
Deadline quá gấp, không kịp hoàn thành.|1
Đã dành cả đêm để debug mà không ra lỗi.|1
Phần mềm bị crash liên tục không rõ lý do.|1
Đồng nghiệp làm việc quá chậm chạp, ảnh hưởng tiến độ.|2
Sự cố server đã khiến dự án bị gián đoạn.|1
Tôi ghét làm việc với legacy code này.|2
Documentation quá tệ, không hiểu gì cả.|1
Dùng framework này thật rắc rối và phức tạp.|2
Tôi cảm thấy bị cô lập trong đội ngũ.|2
Cả ngày chỉ fix những lỗi nhỏ nhặt.|1
Cần phải viết lại toàn bộ module này.|2
Build project thất bại không rõ nguyên nhân.|1
Tôi đang rất thất vọng về tiến độ dự án.|2
Đã mất toàn bộ dữ liệu vì lỗi backup.|1
Phần mềm này quá tốn tài nguyên.|2
Tôi đã tìm ra giải pháp thông minh cho vấn đề này.|5
Thiết kế kiến trúc rất logic và chặt chẽ.|4
Tôi cần phải nghỉ ngơi sau ca làm việc dài.|3
Tôi không hài lòng với kết quả CI/CD.|2
Đây là lỗi sơ đẳng nhất.|1"""]



# Tên file CSV sẽ được tạo
file_name = ["lucky_data.csv","love_data.csv","ecommerce_data.csv","sport_data.csv","subject_data.csv","money_data.csv","attitude_data.csv","review_data.csv","weather_data.csv","coding_data.csv"]

# Chuẩn bị dữ liệu
# 1. Tách chuỗi thành các dòng
# 2. Tách mỗi dòng thành [văn bản, rating] bằng dấu '|'
def save(file_name, data_raw):
    data_lines = data_raw.strip().split('\n')
    parsed_data = []
    for line in data_lines:
        # Kiểm tra để tránh dòng trống hoặc lỗi định dạng
        if '|' in line:
            parsed_data.append(line.split('|', 1))

    # Xuất file CSV
    try:
        with open(file_name, 'w', newline='', encoding='utf-8') as csvfile:
            # Khởi tạo writer, dùng dấu '|' làm delimiter
            csv_writer = csv.writer(csvfile, delimiter='|', quoting=csv.QUOTE_MINIMAL)

            # Viết dữ liệu vào file
            # Chức năng writeheader() không được gọi để đảm bảo không có tiêu đề
            csv_writer.writerows(parsed_data)

        print(f"✅ Đã xuất thành công {len(parsed_data)} dòng dữ liệu vào file: {file_name}")
        print("File này không có tiêu đề cột.")

    except Exception as e:
        print(f"❌ Có lỗi xảy ra trong quá trình xuất file: {e}")
for i,name in enumerate(file_name):
    save("data_train.csv", data_raw[i])
save()