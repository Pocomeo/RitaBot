> **Đọc `text-corpus.md` TRƯỚC file này.** Chữ trên video phải viết theo khuôn câu thật của 14 video mẫu sếp gửi; file này là luật bổ sung (cấm văn AI, giọng, kỹ thuật).

# Viết chữ trên video — tự nhiên, lôi cuốn, như người thật (không quảng cáo, không giọng AI)

Người xem lướt TikTok để nghe **bạn bè kể**, không phải để đọc tờ rơi. Chữ trên video phải nghe như
một đứa bạn vừa ăn xong nhắn: "ê quán này được nè, mà nói trước là…". Lint tự chặn giọng quảng cáo
(xem §2) và review chỉ toàn khen (xem §4).

## 0. Từ cấm / từ thay thế (luật khách + TikTok — áp dụng cho MỌI chữ trên video và caption đăng bài)
| Không viết | Viết |
|---|---|
| giá (tiền) | rá ("đánh giá", "giá trị" vẫn được) |
| menu | me nu |
| đặt bàn | giữ chỗ |
| Zalo | dép lào |
| hotline / số điện thoại | (không ghi; số trên biển hiệu phải làm mờ) |
| rượu, soju, giải phẫu, phẫu thuật | (không bao giờ ghi) |
| spa: "trị dứt", "chữa khỏi", "vĩnh viễn", "100% hiệu quả", "cam kết" | (không ghi — claim y tế) |
Khuyến mãi dùng "chỉ còn". Không ghi con số rá nếu sếp chưa đưa rá hiện tại.

## 0b. Không viết như AI / văn mẫu (lint + `copy_check.py` chặn)
Câu "AI" là câu nghe trơn tru, nhiều tính từ đẹp, nhưng **không chứa một thông tin nào người xem tự kiểm được**.
Người thật không nói "hương vị hòa quyện tinh tế đánh thức vị giác", người thật nói "nước lèo ngọt xương, húp tới giọt cuối".

**Cụm bị chặn** (FAIL khi có ≥2, WARN khi có 1): hành trình · khám phá · đánh thức/bùng nổ vị giác · hòa quyện · tinh tế ·
tuyệt tác · nâng tầm · trải nghiệm ẩm thực · điểm đến lý tưởng · thiên đường ẩm thực · lựa chọn hoàn hảo · sự kết hợp hoàn hảo ·
hài hòa · xứng đáng · chắc chắn sẽ · hãy cùng · mang đậm · níu chân · làm say lòng · không thể cưỡng lại · nhớ mãi không quên ·
mãn nhãn · thực khách · không gian ấm cúng · thưởng thức trọn vẹn · đậm chất · tinh hoa · bản giao hưởng · thăng hoa · chinh phục ·
để lại ấn tượng · đáng để thử · một trải nghiệm đáng nhớ · góc nhỏ bình yên · giữa lòng Sài Gòn · nhịp sống hối hả · xua tan ·
tận hưởng · thỏa mãn mọi giác quan · được chế biến từ · nguyên liệu tươi ngon · hương vị đặc trưng/độc đáo · view cực chill · decor xinh xắn…
(đủ danh sách: `scripts/copy_check.py`).

**Câu cứng kiểu văn viết** (WARN): bên cạnh đó · ngoài ra · không chỉ… mà còn · đặc biệt là · là một trong những · mang lại ·
mang đến · vô cùng · tuy nhiên · nhìn chung · có thể nói · phải nói rằng · chúng tôi · quý khách · bạn sẽ được · tọa lạc · sở hữu.
-> Bỏ từ nối, tách thành 2 câu ngắn. Người ta nói chuyện bằng câu ngắn.

**Câu rỗng / vô nghĩa** (WARN): câu chỉ có chữ khen chung ("Món ăn rất ngon và đẹp", "Không gian đẹp, phục vụ tốt"),
hoặc câu dài mà không có chi tiết giác quan, con số, so sánh, người thật. Mỗi câu phải trả lời được: **ngon CỤ THỂ là sao?**

| Văn AI / cứng / rỗng | Người thật nói |
|---|---|
| Hành trình khám phá ẩm thực Hàn Quốc giữa lòng Sài Gòn | Ăn BBQ Hàn mà khỏi bay qua Hàn, ngay Q1 luôn |
| Hương vị hòa quyện tinh tế, đánh thức mọi giác quan | Sốt ngọt trước, cay sau, gắp miếng thứ 2 lúc nào không hay |
| Nước dùng đậm đà hương vị đặc trưng | Nước lèo ngọt xương, húp tới giọt cuối mà không khát |
| Thịt bò được chế biến từ nguyên liệu tươi ngon | Thịt bò thái dày cỡ đốt ngón tay, nướng xong còn hồng |
| Không gian ấm cúng, lý tưởng cho những buổi hẹn hò | Đèn vàng, bàn cách xa, nói nhỏ vẫn nghe |
| Đây chắc chắn là lựa chọn hoàn hảo cho cả gia đình | Đi 4 người gọi 1 lẩu + 2 dĩa thịt là no |
| Một trải nghiệm đáng nhớ mà bạn không nên bỏ lỡ | Tui sẽ quay lại, lần sau rủ thêm đứa em |
| Không chỉ ngon mà còn đẹp mắt | Bưng ra là ai cũng giơ điện thoại lên trước |
| Món ăn rất ngon và hấp dẫn | Cắn cái nghe "rộp", bên trong còn nóng hổi |
| Nhân viên phục vụ nhiệt tình chu đáo | Bạn nhân viên nướng giùm tới miếng cuối, tui chỉ việc ăn |
| Mang đến cảm giác thư giãn tuyệt đối (spa) | Nằm 10 phút là tui ngủ quên luôn |
| Tận hưởng không gian yên bình giữa nhịp sống hối hả | Bước vô là nghe mùi sả, tiếng xe ngoài đường mất tiêu |

**Kiểm tra 3 giây trước khi dùng một câu**
1. **Đọc to lên**: có giống đang nhắn tin/nói với đứa bạn không? Nghe như đọc bản tin -> viết lại.
2. **Gạch hết tính từ khen** (ngon, đẹp, tuyệt, chất lượng): câu còn lại có thông tin gì không? Không còn gì -> thay bằng 1 chi tiết thật.
3. **Có thể chụp/quay được không?** "Sốt sệt bám từng sợi mì" quay được. "Hương vị tinh tế" không quay được.
4. **Có ai khác nói được câu này cho MỌI quán không?** Nếu đúng -> câu vô dụng, phải là chi tiết riêng của quán này.

## 0c. Hai giọng viết — chọn đúng trước khi viết (`"voice"` trong plan)
| | `"voice": "reviewer"` (mặc định) — người đi ăn kể lại | `"voice": "quan"` — quán tự review / kênh của quán |
|---|---|---|
| Xưng | tui, mình, tụi mình, 2 đứa, đứa bạn tui | quán mình, tụi mình, nhà mình, bếp tụi mình, anh chủ, chị bếp |
| Gọi người xem | mọi người, mấy bà, ai thích cay | mọi người, khách quen, mấy bạn hay ghé |
| Điểm mạnh | cảm giác thật khi ăn, so sánh, phản ứng | chuyện hậu trường: nấu từ mấy giờ, vì sao làm vậy, khách hay hỏi gì |
| Chê nhẹ | điểm trừ + mẹo cho người xem | thẳng thắn về giới hạn của quán + cách quán xử lý |
| Mẫu hook | "Tưởng quán hẻm chắc bình thường… ai dè" | "Nồi nước lèo này tụi mình hầm từ 4h sáng" |
| Mẫu caption | "Đứa bạn tui không ăn cay mà gắp hoài" | "Khách quen hay xin thêm chén {nước sốt} này lắm" |
| Mẫu chê | "Giờ trưa lên món {hơi lâu} xíu, đi trước 11h30 nha" | "Quán nhỏ, giờ trưa {hơi chật}, mọi người ghé sau 1h là có chỗ" |
| CTA | "Cuối tuần rủ đứa bạn ghé thử nha" | "Ghé quán chơi nha, nhớ nói tụi mình bớt cay nếu ăn yếu" |
Giọng quán: **không** khoe kiểu "chúng tôi tự hào mang đến…", **không** "quý khách". Kể như chủ quán đứng bếp nói chuyện với khách quen.
Giọng quán vẫn thật: không tự khen "ngon nhất", để chi tiết và phản ứng khách nói thay.

## 0d. Lôi cuốn mà vẫn thật — 6 kỹ thuật
1. **Mở vòng tò mò, đóng ở cuối**: hook hứa 1 điều ("tui đi thử coi có đúng lời đồn"), end card trả lời ("đúng thiệt, trừ vụ chờ món").
2. **Chi tiết lạ, nhỏ, thật**: "quán chỉ bán 40 tô/ngày", "anh chủ tự nướng từng xiên", "ly nước mía to bằng bình hoa".
3. **Phản ứng thay lời khen**: "im lặng 3 giây", "đứa bạn gắp miếng thứ 3", "bàn bên gọi thêm phần".
4. **Nhịp câu so le**: câu dài 1 dòng -> câu cực ngắn ("Ai dè." / "Xỉu.") -> câu kể. Không để 4 câu cùng độ dài, cùng mở đầu.
5. **Nói giới hạn trước khi khen**: "Không gian bình thường thôi, nhưng tô bún này…" — người xem tin phần khen hơn.
6. **Kết bằng lời rủ cụ thể**: ai nên đi, đi lúc nào, gọi món gì ("đi 2 người gọi combo A là vừa").

Chấm nhanh bất kỳ câu nào (caption đăng bài, kịch bản VO, chữ trên video):
`python scripts/copy_check.py --voice reviewer "câu 1" "câu 2"` hoặc `copy_check.py plan.json` (đọc cả `post_caption`).

## 1. Giọng: 7 nguyên tắc
1. **Ngôi thứ nhất, đời thường**: "tui", "mình", "tụi mình", "2 đứa" (giọng quán: "quán mình", "nhà mình"). Không "quý khách", "bạn sẽ được", "chúng tôi".
2. **Cụ thể thay vì khen chung**: số, chi tiết, giác quan. "Thịt dày cỡ 1 đốt ngón tay" > "thịt chất lượng".
3. **So sánh đời thường**: "ngọt kiểu ngọt xương, không phải ngọt bột ngọt", "giòn nghe rộp luôn".
4. **Một ý một câu**, câu ngắn, ngắt dòng đúng chỗ ngắt hơi. Tối đa 2 dòng.
5. **Cảm xúc thật, liều vừa**: 1–2 câu cảm thán mỗi video ("Chời ơi", "xỉuuu"), không "!!!" mọi câu.
6. **Có chê nhẹ** (§4): 1 ý chê chấp nhận được làm cả video đáng tin hơn gấp mấy lần.
7. **Không ra lệnh**: không "hãy đến ngay", "nhanh tay", "còn chờ gì nữa". CTA là lời rủ: "cuối tuần rủ đứa bạn ghé thử nha".

## 2. Câu sáo rỗng -> viết lại (lint chặn khi có ≥3 cụm, cảnh báo khi có 1–2)
| Đừng viết | Viết kiểu này |
|---|---|
| Không gian sang trọng, ấm cúng | Bàn cách nhau xa, nói chuyện khỏi gào · Đèn vàng vàng ngồi chill dễ sợ |
| Phục vụ tận tình, chu đáo | Anh nhân viên nướng giùm tới miếng cuối, tui chỉ việc ăn |
| Hương vị tuyệt vời, khó quên | Nước lèo ngọt xương, húp tới giọt cuối mà không khát nước |
| Thực đơn đa dạng phong phú | Me nu dài cả trang, chọn mỏi tay luôn |
| Nguyên liệu tươi ngon chất lượng hàng đầu | Tôm còn ngọt, bóc ra thịt chắc nịch |
| Giá cả phải chăng | 2 đứa ăn no căng mà hoá đơn không làm tui đau lòng (chỉ ghi số khi có rá thật) |
| Không thể bỏ lỡ / Hãy đến ngay | Ghé quận 3 thì ghé thử 1 lần cho biết nha |
| Ngon tuyệt cú mèo, đỉnh cao | Ăn miếng đầu là im lặng luôn 3 giây |
| Đảm bảo bạn sẽ hài lòng | Tui thì sẽ quay lại, còn bạn thử rồi kể tui nghe |
| Trải nghiệm ẩm thực đẳng cấp | Ăn kiểu Hàn mà khỏi bay qua Hàn |

## 3. Công thức câu hay
- **[Chi tiết] + [cảm giác]**: "Sốt sệt bám từng sợi mì, cuộn 1 đũa là đủ vị."
- **[Kỳ vọng] -> [thực tế]**: "Tưởng quán nhỏ trong hẻm chắc bình thường… ai dè."
- **[Tip thật có giờ giấc]** (@utcungdidau): "Đi từ 17h–18h còn được tặng bánh hẹ" · "Các bạn nhân viên sẽ nướng cho mình từ a–z, việc của mình chỉ việc ăn thôi".
- **[Cảnh hoá đơn]**: "Rá okilah" / "2 đứa no căng mà hoá đơn nhẹ nhàng" (không ghi số nếu chưa có rá thật).
- **[Mẹo dùng]**: "Chấm sốt xanh trước, sốt đỏ sau mới đã." · "Đi 2 người gọi 1 phần là đủ, để bụng ăn món khác."
- **[Người thật]**: "Đứa bạn tui không ăn cay mà gắp hoài." · "Bàn bên cạnh gọi thêm phần thứ hai."
- **[Con số cụ thể]**: "Ngồi 1 tiếng mà than vẫn đỏ." · "Tô to bằng mặt tui."
- **Câu kể chuyện chia qua nhiều cảnh** (học từ @diuanhlaca): "Tui không phải người lớn lên ở Sài Gòn" ->
  "nên thật sự cái hương vị hủ tiếu ở đây" -> "rất là lạ với tui". Mỗi cảnh 1 vế, cùng vị trí, cùng style.
- **Nhãn món cố định + bình luận đổi theo cảnh**: nhãn "Gamberoni Pasta" giữ 4 cảnh, dòng dưới đổi:
  "tôm sú siêu to" -> "sợi mì dai vừa phải" -> "áo đều bởi lớp {sốt gạch đầu tôm}" -> "{thơm mùi gạch}, không ngấy".

## 4. Chê nhẹ — khách quan nhưng không phá quán
Mỗi video review có **đúng 1 ý chê** (2 nếu video > 60 s). Lint FAIL nếu không có
(trừ khi plan ghi `"honest_review": false` vì khách không cho).

**Luật chọn ý chê**
- PHẢI là sự thật: lấy từ brief/footage/sếp. Không có thông tin thì HỎI sếp, KHÔNG BỊA.
- Chỉ chê thứ người xem **tự tránh được** hoặc **quán khắc phục được**, mức độ nhẹ ("hơi", "xíu", "chút").
- Không bao giờ chê: vệ sinh, an toàn thực phẩm, thái độ nhân viên, món signature, chất lượng chính (với khách hàng của CY HUB).
- Luôn kèm **mẹo hoặc "bù lại"** để người xem thấy được giúp, không thấy bị dìm.
- Đặt ở 55–80% thời lượng (sau khi đã khen món chính), không ở hook, không ở end card.
- Hình thức: role `"minus"` (keyword tô hồng nhạt), hoặc thẻ meme `diem_tru_nho` / `khoan_da` + caption, hoặc `meme_fx: "freeze_zoom"`.

**Kho ý chê chấp nhận được** (chọn cái ĐÚNG với quán)
| Nhóm | Câu mẫu (đã kèm mẹo) |
|---|---|
| Chờ món giờ cao điểm | "Điểm trừ nhỏ: giờ trưa đông, lên món {hơi lâu} xíu -> đi trước 11h30 là khỏi chờ" |
| Ship / giao hàng | "Đặt ship giờ tan tầm thì {hơi lâu}, tui đợi gần 45 phút -> ăn tại quán vẫn ngon hơn" |
| Thời tiết / chỗ ngồi | "Trời mưa chỉ ngồi được {phía trong}, hơi chật -> đi nhóm đông nhớ giữ chỗ trước" |
| Đông khách | "Tối cuối tuần {hết bàn sớm}, tầm 7h là phải đứng chờ" |
| Gửi xe / khó tìm | "Quán nằm sâu trong hẻm, lần đầu {hơi khó kiếm}, cứ theo bản đồ là tới" |
| Ồn / nóng | "Giờ cao điểm {hơi ồn}, hợp đi ăn với bạn hơn là hẹn hò" · "Ngồi gần bếp nướng {hơi nóng}, chọn bàn phía ngoài" |
| Khẩu vị vùng miền | "Vị {hơi đậm} với người miền Bắc, dặn bớt mặn là ổn" · "Nước chấm ngọt kiểu miền Nam" |
| Phần ăn | "Phần cơm {hơi ít} với mấy bạn ăn khoẻ, gọi thêm chén là vừa" |
| Me nu | "Món chay {chưa nhiều}, đi với bạn ăn chay thì cân nhắc" |
| Giờ mở cửa | "Quán bán {tới 9h tối} thôi, cú đêm thì hơi tiếc" |
| Món phụ | "Món tráng miệng thì {bình thường}, tập trung món chính là đủ" |
| Ít nhân viên | "Mình đi giờ trưa khá đông, quán chỉ có {1 cô bếp & 1 bạn phục vụ}" (để người xem tự hiểu là sẽ chờ) |
| Nêm nếm | "Canh nêm nhạt, có thể thêm {muối/tiêu/ớt} cho đậm đà hơn" |
| Panchan/đồ kèm | "Panchan {đơn giản}" — nói ngắn, không chê nặng |
| Spa | "Cuối tuần {kín lịch}, nhớ giữ chỗ trước 1–2 ngày" · "Phòng máy lạnh {hơi lạnh}, mang theo áo khoác mỏng" |

**Cách nói khéo**: "Điểm trừ nhỏ:", "Nói thiệt là…", "Chỉ tiếc là…", "Lưu ý xíu:", "Nếu khó tính thì…", "Bù lại…".
Không dùng: "dở", "tệ", "thất vọng", "không nên tới".

## 5. Hook (frame đầu) — tự nhiên, gây tò mò
| Công thức | Mẫu |
|---|---|
| Loại quán + điểm khác + ở đâu | "Tiệm lẩu Trùng Khánh của anh chủ người Trung ở Quận 10" |
| Lời đồn -> kiểm chứng | "Quán bị đồn ngon nhất Q3, tui đi thử coi có thiệt không" |
| Khách quan | "Ưu và nhược của quán hải sản 10 năm ở Sài Gòn" |
| Núp hẻm / bất ngờ | "Quán Nhật núp hẻm mà ngon hơn tui tưởng" |
| So sánh | "Thịt nướng y như phim Hàn mà khỏi bay qua Hàn" |
| POV | "POV: rủ đứa bạn kén ăn đi ăn lẩu" |
| Hoàn cảnh + lựa chọn A hay B (@utcungdidau, rất dễ lên xu hướng) | "Trời mưa / mọi người sẽ chọn đi ăn {mì lạnh} hay {canh nóng}?" · "Trời nóng / chọn {trà sữa} hay {nước mía}?" — video sau đó trả lời "quán này có cả 2" |
| Câu hỏi theo địa điểm (Băng Nhi Ăn Gì Thế) | "SÀI GÒN / Quán ăn healthy ở đâu ngon ?" · "QUẬN 1 / Ăn trưa dưới 100k ở đâu ?" — trả lời ngay bằng chính video; caption đăng bài hỏi lại người xem ("liệu đây có phải là nơi các bạn muốn đến?") |
| Loại quán + hợp với dịp gì (Đi Ăn Thôi) | "TIỆM CAFE CHAY / nhẹ nhàng hợp hẹn hò lắm" · "Chân ái của team \"thích ăn chay thêm cafe\"" |
| Câu khẳng định đời | "Đây là bữa ốc tui muốn ăn lại nhất năm nay" |
Tránh: "Review quán…", "Hôm nay mình đi ăn…", "Xin chào mọi người".

## 6. CTA mềm (2–4 s trước end card)
"Cuối tuần rủ đứa bạn ghé thử nha" · "Thèm hải sản sốt thì tui sẽ quay lại tiếp" · "Ai ăn rồi kể tui nghe với" ·
"Lưu lại để dành cuối tháng" · "Tag đứa hay rủ bạn đi ăn vô đây".

## 7. Kho từ (1–2 từ/caption, đừng dồn)
- Vị: béo ngậy, thấm, đậm vừa, cay tê, chua chua, ngọt xương, giòn rụm, mềm mọng, dai giòn, sần sật, thơm lừng, nóng hổi, cuốn, bắt vị, ăn hoài không ngán, đưa cơm.
- Lượng: ê hề, đầy đặn, no căng, tô to bằng mặt.
- Rá: hạt dẻ, mềm, bình dân, 30xu/50xu (=30k/50k) — chỉ khi có rá thật.
- Teen: nèee, luônnn, xỉuuu, khum, thui, siu, hen, nha, á, :)) — kéo dài nguyên âm 1 lần mỗi 3–4 caption.
- Dấu ".." cuối câu liệt kê (kiểu Đi Đi Ngại Chi), "~" cuối câu nhẹ (kiểu quán ốc).

## 8. Keyword tô màu `{…}`
Đúng 1 cụm đắt nhất mỗi caption: tên món, con số, chi tiết khác biệt, phần chê (role minus tô hồng nhạt).

## 9. Ví dụ viết lại cả video (trước -> sau)
| Cảnh | Trước (cứng, quảng cáo) | Sau (tự nhiên, khách quan) |
|---|---|---|
| Hook | Nhà hàng hải sản cao cấp hàng đầu Sài Gòn | The Crab Shack — quán hải sản sốt Cajun 10 năm, tui ghé coi có đúng lời đồn |
| Không gian | Không gian sang trọng, rộng rãi | Quán 2 tầng, đi nhóm 6 người vẫn ngồi thoải mái |
| Món 1 | Hải sản tươi ngon, sốt đậm đà tuyệt hảo | Mâm này 2 đứa ăn là {no tới chiều} |
| Món 1 tiếp | Hương vị khó quên | Sốt sệt, bóc tôm xong liếm tay luôn :)) |
| Món 2 | Cua sốt sữa thơm ngon hấp dẫn | Cua gạch béo, sốt thấm tới từng {sợi mì} |
| Chê | (không có) | Điểm trừ nhỏ: giờ trưa đông, lên món {hơi lâu} xíu -> đi sớm trước 11h30 |
| CTA | Hãy đến ngay để thưởng thức! | Thèm hải sản sốt thì tui sẽ quay lại tiếp |

## 10. Độ dài & thời gian đọc
≤ 2 dòng, mỗi dòng ≤ ~26 ký tự (review) / ~34 (vlog). Thời gian ≥ 0,5 s + số ký tự/22 (lint kiểm, <60% là FAIL).
40 ký tự ≈ 2,3 s ≈ 2 cảnh.

## 11. Caption đăng bài + hashtag (bàn giao kèm video)
`[1 câu kể thật] 📍[Tên quán] – [địa chỉ ngắn] ⏰[giờ] (+ 💸[tầm rá] nếu có)`
Ví dụ: "Ăn xong mâm cua 2 đứa no tới chiều, chỉ là giờ trưa đợi món hơi lâu xíu 📍The Crab Shack – Q1 ⏰10h–22h"
Hashtag 3–5: 1 rộng (#ancungtiktok #reviewanngon), 1 địa phương (#saigonfood #quan10), 1 món (#haisan #lau), 1 tên quán.
Cover: frame có title + món rõ nhất (0,3–0,8 s).

## 12. Voice-over
VO kể chuyện tự nhiên; chữ trên màn hình KHÔNG chép lại VO, chỉ tên món + điểm nhấn + ý chê.
VO làm bằng skill `voice-work-vieneu-voicestudio` (VieNeu / VoiceStudio).

## 13. Biện pháp tu từ cho voice-over và chữ — lôi cuốn mà vẫn đời
Kênh voice hay không dùng chữ đẹp, mà dùng **hình ảnh người xem thấy được trong đầu**. Mỗi video 3–5 nét tu từ, rải đều,
không câu nào cũng "văn". Nét nào nghe sến hay giống AI thì bỏ (kiểm bằng `copy_check.py`).

| Biện pháp | Cách dùng cho đồ ăn / quán / spa | Ví dụ |
|---|---|---|
| **So sánh đời thường** | so với thứ ai cũng biết, càng đời càng hay | "Miếng chả dày như cuốn tập học sinh" · "Nước lèo trong như nước suối mà ngọt như nước hầm xương" |
| **Ẩn dụ** | gọi món/quán bằng một hình ảnh | "Tô bún này là cái máy sưởi mùa mưa" · "Cái hẻm này là mê cung, mà cuối mê cung có kho báu" |
| **Nhân hoá** | cho món/đồ vật hành động như người | "Miếng phô mai nó không chịu rời đũa" · "Nồi lẩu sôi lên như đang vỗ tay chào khách" |
| **Nói quá (phóng đại vui)** | phóng to cảm giác, ai nghe cũng biết là đùa | "Cay tới mức tui nghe được tiếng mình suy nghĩ" · "Tô to bằng cái nón bảo hiểm" |
| **Nói giảm / nói tránh** | chê nhẹ mà không phá quán | "Lên món hơi thong thả" (= chậm) · "Quán ấm cúng theo nghĩa đen" (= hơi nóng, chật) |
| **Điệp ngữ** | lặp 1 chữ để tạo nhịp, nhất là hook và kết | "Ăn miếng đầu: im. Miếng thứ hai: im. Miếng thứ ba: gọi thêm." · "Giòn. Giòn nữa. Giòn tới cuối." |
| **Tượng thanh, tượng hình, từ láy** | âm thanh và chuyển động của món (khớp SFX) | "rộp rộp", "xèo xèo", "sùng sục", "lóng lánh", "mềm oặt", "béo ngậy ngầy", "nóng hôi hổi" |
| **Liệt kê có nhịp (3 vế)** | 3 vế ngắn dần hoặc dài dần, vế cuối bất ngờ | "Thịt mềm, sốt đậm, và cái bụng thì hết chỗ" |
| **Tương phản / đối** | đặt 2 cái ngược nhau cạnh nhau | "Mặt tiền 3 mét, hàng chờ 30 người" · "Nhìn thì hiền, ăn thì cay" |
| **Câu hỏi tu từ** | hỏi mà không cần trả lời, kéo người xem vào | "Ai mà từ chối được miếng thịt đang nhỏ mỡ xèo xèo vậy?" |
| **Chơi chữ / nói lái nhẹ** | dùng tên món, tên quán, chữ đồng âm | "Quán Mập — ăn xong mập thiệt" · "Bánh xèo mà ai ăn cũng phải xuýt xoa" |
| **Kể chuyện có "nút thắt"** | đặt kỳ vọng -> lật lại | "Tui định ăn 1 cái cho biết. Ba cái sau, tui biết thiệt." |

**Khung voice 30–45 s dùng tu từ**
1. **Hook (0–3 s)**: tương phản hoặc câu hỏi tu từ. "Quán rộng có 3 mét, mà ngày nào cũng có người đứng chờ. Vì sao?"
2. **Bối cảnh (3–8 s)**: 1 so sánh đời thường để người xem hình dung chỗ đó. "Bước vô như lạc vô nhà bà ngoại dưới quê."
3. **Món chính (8–25 s)**: tượng thanh + nhân hoá + 1 câu nói quá, khớp đúng cảnh (tiếng cắn khớp "rộp", cảnh kéo phô mai khớp "không chịu rời đũa").
4. **Chê nhẹ (25–32 s)**: nói giảm. "Món lên hơi thong thả, nên đói thì ghé sớm."
5. **Kết (32–40 s)**: điệp ngữ hoặc chơi chữ, gom lại câu hỏi ở hook. "Vì sao người ta chờ? Ăn một miếng là biết."

**Tránh**: chồng 3 hình ảnh trong 1 câu · so sánh với thứ người xem không thấy ("như tinh hoa đất trời") · thơ văn sến
("bản tình ca của vị giác") · nói quá thành nói sai (không "ngon nhất Việt Nam", không claim sức khoẻ) · voice đọc lại y chữ trên màn hình.
Voice thu bằng skill `voice-work-vieneu-voicestudio`; đọc to bản nháp trước, câu nào vấp lưỡi là câu quá văn.

## 14. Giọng THUYẾT MINH kể chuyện (học từ @thienduong.amthuc.64 — mì hải sản Busan)
**Phân tích cách viết đầy đủ (mổ từng câu, 10 nguyên tắc, khung câu, kịch bản mẫu): `voice-script-writing.md`.**
`"voice": "thuyet_minh"`. Người kể đứng ngoài, gọi người xem là "bạn", kể như phim tài liệu ngắn: mở bằng một
nghịch lý có con số, rồi dắt người xem vào hậu trường từng bước. Lôi cuốn nhờ **minh hoạ cụ thể + tương phản + nhịp nối**,
không nhờ tính từ. Hợp: quán có quy trình đáng xem (sơ chế, nấu, nướng, làm bánh), quán có con số lạ, spa có quy trình.

**Lời gốc (phần đọc được từ phụ đề, 0–102 s)**
> Ở Seoul, mười một nghìn won thậm chí còn chưa chắc đủ mua hai cốc cà phê tử tế. Nhưng đến Busan, với số tiền ấy,
> bạn lại có thể thưởng thức một tô mì đầy ắp hải sản, nhiều đến mức gần như che khuất cả sợi mì bên dưới.
> Ở những nơi khác, người ta ăn mì rồi gọi thêm một chút hải sản ăn kèm. Còn quán này thì làm ngược lại: trước tiên chất
> đầy hải sản vào tô, sau đó mới cho bạn biết bên dưới thực ra còn có cả mì. Quán mì nhỏ nằm trên phố này mỗi ngày phải
> tiêu thụ hàng chục cân hải sản còn sống. Trong khi những quán khác chỉ rắc thêm chút hải sản vào, thì ở đây hải sản mới
> là nhân vật chính của cả tô, mì chỉ giống như phần ăn kèm. Mỗi tô có tới hơn một cân hải sản tươi sống. Khẩu phần vừa
> nhiều vừa hào phóng… chẳng trách món mì hải sản này được người dân địa phương ở Busan liên tục nhắc tên.
> Nhưng điểm đặc biệt của tô mì không chỉ nằm ở lượng hải sản khổng lồ. Muốn nước dùng đủ thơm ngọt, trước hết phải sơ chế
> hải sản thật sạch. Đầu tiên là những con vẹm có vỏ mỏng, cũng là loại khó xử lý nhất. Công đoạn này không thể giao cho
> máy móc mà phải làm hoàn toàn bằng tay. Nhân viên đeo găng cao su nắm lấy phần gốc của con vẹm rồi giật mạnh để loại
> bỏ những sợi tơ bám bên ngoài, giống như đám cỏ dại. Thao tác tưởng chừng đơn giản này thực ra lại ảnh hưởng rất lớn
> đến hương vị khi ăn. Sau khi làm xong, toàn bộ vẹm được đổ vào một chiếc khay lớn sạch sẽ, thêm nước rồi dùng hai tay
> vò đi vò lại để rửa từng chút bùn đất và tạp chất bám trên vỏ. Vẹm phải được rửa bằng tay, nhưng đến lượt nghêu trắng
> và sò điệp có vỏ cứng, nhà bếp lập tức chuyển sang dùng máy. Một khay nghêu trắng được đổ vào máy rửa. Những con lăn
> chổi ở đáy máy bắt đầu hoạt động, khiến chúng liên tục lăn qua lăn lại và cọ sát vào nhau, nhanh chóng đánh bật chất bẩn
> trên bề mặt vỏ. Chẳng mấy chốc, cả khay nghêu trắng đã được rửa sạch bong. Nghêu rửa xong vẫn chưa hết, ngay sau đó là
> một khay sò điệp được đưa vào máy…

**Vì sao nghe cuốn — 12 công thức rút ra**
| # | Công thức | Câu gốc | Dùng cho quán Việt |
|---|---|---|---|
| 1 | **Nghịch lý giá trị có con số + vật đối chiếu đời thường** | "11.000 won… chưa chắc đủ mua hai cốc cà phê tử tế" | "Ở Q1, tiền một ly cà phê muối đôi khi bằng cả tô bún ở hẻm này" (chỉ ghi số khi có rá thật) |
| 2 | **"Nhưng đến X, với số tiền ấy, bạn lại có…"** — lật kỳ vọng | "Nhưng đến Busan, với số tiền ấy…" | "Nhưng vô hẻm này, với số tiền ấy, bạn lại có…" |
| 3 | **Nói quá bằng hình ảnh kiểm được** | "nhiều đến mức gần như che khuất cả sợi mì" | "thịt nhiều đến mức không thấy cơm đâu" |
| 4 | **Đảo vai (ẩn dụ "nhân vật chính")** | "hải sản mới là nhân vật chính, mì chỉ là phần ăn kèm" | "ở đây nước sốt mới là nhân vật chính" |
| 5 | **Tương phản nơi khác ↔ quán này** | "Ở những nơi khác… Còn quán này thì làm ngược lại" | "Nơi khác chan nước mắm sẵn, còn ở đây…" |
| 6 | **Trình tự gây tò mò** | "trước tiên chất đầy hải sản, sau đó mới cho bạn biết bên dưới thực ra còn có cả mì" | "gắp hết lớp thịt mới thấy bên dưới còn trứng" |
| 7 | **Con số quy mô** | "mỗi ngày hàng chục cân", "mỗi tô hơn một cân" | "mỗi sáng 3 nồi xương", "một ngày bán 200 tô" (số thật) |
| 8 | **Bằng chứng xã hội, kết đoạn bằng "chẳng trách…"** | "chẳng trách… người dân địa phương liên tục nhắc tên" | "chẳng trách 7h sáng đã hết chỗ ngồi" |
| 9 | **Bản lề chuyển cảnh** | "Nhưng điểm đặc biệt… không chỉ nằm ở…" | chuyển từ món sang hậu trường |
| 10 | **Nhân quả "Muốn… trước hết phải…"** | "Muốn nước dùng đủ thơm ngọt, trước hết phải sơ chế thật sạch" | "Muốn bánh xèo giòn, trước hết phải…" |
| 11 | **"Tưởng chừng… thực ra lại…"** + so sánh | "Thao tác tưởng chừng đơn giản… thực ra lại ảnh hưởng rất lớn"; tơ vẹm "giống như đám cỏ dại" | "Đảo sốt tưởng chừng đơn giản, thực ra quyết định cả mâm" |
| 12 | **Động từ mạnh, từ láy, nối nhịp liên tục** | "giật mạnh", "vò đi vò lại", "lăn qua lăn lại", "đánh bật", "sạch bong", "Chẳng mấy chốc", "…vẫn chưa hết, ngay sau đó…" | mỗi công đoạn 1 động từ mạnh + 1 từ láy; nối cảnh bằng "ngay sau đó", "đến lượt", "chẳng mấy chốc" |

**Khung kịch bản thuyết minh (60–100 s, ~4 tiếng/giây)**
1. *Nghịch lý có số* (0–6 s): công thức 1–2. 2. *Lời hứa hình ảnh* (6–12 s): công thức 3.
3. *Khác biệt* (12–25 s): 5 + 6 + 4. 4. *Quy mô + uy tín* (25–40 s): 7 + 8.
5. *Bản lề* (40–45 s): 9. 6. *Hậu trường từng công đoạn* (45–90 s): 10 + 11 + 12, mỗi công đoạn 1 so sánh, cắt hình theo câu.
7. *Chê nhẹ / lưu ý* (nói giảm): "món lên hơi thong thả vì làm tay từng phần". 8. *Kết*: trả lời nghịch lý ở câu 1.

**Hình (preset kèm theo)**: footage ngang để nguyên, đặt giữa trên nền chính nó làm mờ tối (`"fit": "letterbox_blur"`, `"frame_y": 0.40`);
phụ đề karaoke 2–3 tiếng IN HOA, trắng viền đen, chữ đang đọc vàng, đặt mép dưới khung hình (`"karaoke"`, y≈0.655);
không tiêu đề to, chỉ handle kênh nhỏ ở trên. Cắt theo câu thuyết minh (1,5–3 s/cảnh), không theo beat. Nhạc nền nhẹ do sếp gắn trong TikTok.
Lưu ý: video mẫu là video Hàn lồng tiếng lại (phụ đề Hàn bị làm mờ) — chỉ học lời và bố cục; video giao dùng footage của khách.
Template: `assets/templates/thuyet_minh.json`. Lời đọc thu bằng VieNeu, phụ đề SRT lấy từ VoiceStudio rồi đưa vào `"karaoke": {"srt": ...}`.
