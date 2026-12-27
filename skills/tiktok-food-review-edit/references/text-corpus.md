# Viết chữ trên video GIỐNG MẪU THẬT (bắt buộc đọc trước khi viết bất kỳ chữ nào)

Sếp nhận xét: chữ skill viết ra "vẫn kỳ, không hay, giả". Lý do: trước đây chữ được viết theo quy tắc chung
("có trợ từ", "có so sánh", "có chi tiết"), nên câu nào cũng cố tỏ ra duyên và nhét đủ nha/nè/á.
Reviewer thật không viết vậy. Từ nay mọi chữ phải viết theo **khuôn của câu thật** trong 14 video mẫu sếp gửi.

- Kho câu thật: `assets/text_corpus.json`, gồm 258 câu chép nguyên văn từ khung hình, có gắn vai trò và video gốc.
- Công cụ tra và chấm: `scripts/text_corpus.py`. `copy_check.py` và `lint.py` tự gọi phần chấm "giống mẫu".

```
python scripts/text_corpus.py style v05            # cách viết của 1 video mẫu (xưng hô, độ dài, trợ từ...)
python scripts/text_corpus.py show dish_desc       # mọi câu mô tả món thật
python scripts/text_corpus.py show caption panchan # câu thật có chữ "panchan"
python scripts/text_corpus.py near "câu mình vừa viết"   # so với 5 câu mẫu gần nhất
python scripts/text_corpus.py check plan.json      # chấm giống mẫu
```

## 1. Quy trình viết (làm đúng thứ tự)

1. **Chọn 1–2 video mẫu gần nhất** với quán đang làm (bảng §6), theo cùng loại quán và cùng giọng. Chạy `style vNN` để đọc cách viết của video đó.
   - Cả video theo đúng 1 giọng, gồm xưng hô, mức teen code và cách dùng emoji. Không trộn 5 giọng.
2. **Dựng thứ tự kể theo mẫu.** Đây là dàn ý chung của mẫu, bỏ bớt phần không có:
   hook block → vào quán / không gian (1–2 câu) → menu, rá → món 1, 2, 3… (tên món + 1–3 câu mô tả) → mẹo (tip) → phục vụ → 1 câu chốt → end card.
3. **Viết từng câu theo khuôn.** Mở `show <vai trò>`, chọn 1 câu mẫu cùng chức năng, rồi giữ:
   - độ dài;
   - cách ngắt dòng;
   - vị trí tính từ;
   - trợ từ (có hay không).

   Thay chi tiết bằng chi tiết thật của quán: món, rá, con số, cách ăn.
4. **Kiểm.** Chạy `copy_check.py plan.json`, việc này đã gồm phần chấm giống mẫu, rồi đọc to từng câu. Nếu câu nào nghe như "đang cố viết hay" thì viết lại cho phẳng hơn.

Không chép nguyên câu của reviewer khác (lint báo "chép gần nguyên câu mẫu"). Khuôn thì giữ, còn chi tiết luôn là của quán mình.

## 2. Chữ thật trông như thế nào (đo trên 258 câu)

| Đặc điểm | Mẫu thật | Chữ "giả" hay bị |
|---|---|---|
| Độ dài | trung vị **8 chữ/câu**, hiếm khi quá 12 | 15–25 chữ, văn viết |
| Ngắt dòng | gần như mọi câu **2 dòng**: dòng 1 là ý chính (món/chỗ/việc), dòng 2 là cảm nhận/kết quả. Mỗi dòng 3–8 chữ | 1 dòng dài hoặc 3–4 dòng |
| Trợ từ (nha, nè, luôn, siu, nhen, á…) | **30–65% câu**, đặt cuối câu, mỗi câu tối đa 1 | câu nào cũng có, có câu nhét 2–3 |
| Câu "duyên" (chơi chữ, so sánh, lật kỳ vọng) | **1–2 câu cả video** | câu nào cũng cố duyên |
| Câu kể phẳng | rất nhiều: "Không gian sân vườn\nthoáng mát", "Kèm theo trứng hấp và\ncanh kimchi", "Panchan đơn giản" | bị né vì sợ "nhạt", nên quá lố |
| Con số | video nào cũng có 2–4 con số: 50xu, 590xu, 500gr, 600g, 3 tầng, 17h-18h, đi 2 người, hơn 10 loại, 10 điểm | không có con số nào |
| Dấu câu | **không dấu chấm cuối câu**. Dấu phẩy để ngắt ý; ".." để treo câu; "!!!" chỉ ở câu cảm thán | câu nào cũng có dấu chấm |
| Emoji | 0–3 cái cả video, đặt cuối câu (😋 😚 😙 ✨). Kênh dễ thương dùng `>.<` | emoji ở mọi câu |
| Cảm xúc | nói cái thấy/ăn được: "Húp miếng canh nóng hổi\nbao phê" | "chữa lành", "thanh xuân", "ấm lòng", "trọn vẹn" (bị FAIL) |
| Kêu gọi (CTA) | hầu như không có. End card chỉ có tên + 📍 địa chỉ + giờ. Nếu có thì nhẹ: "Noel này lập kèo ghé\nMoggumeong nha" | "Ghé ngay", "Còn chần chờ gì nữa" |

## 3. Khuôn câu theo vai trò (câu thật bên trái, khuôn bên phải)

### Hook block (khối mở đầu, 2–4 tầng chữ)
| Câu thật | Khuôn |
|---|---|
| 뚜막 타오디엔 / BUTOOMAC / Tiệm thịt nướng Hàn Quốc y như bên Hàn\ngiữa Sài Gòn | [tên bản ngữ nhỏ] / TÊN QUÁN / Tiệm [loại] [điểm khác biệt] + [khu] |
| Tròn Kitchen / Quán ăn Nhật núp hẻm\ngiá mềm ở Quận 3 | Tên / Quán [loại] [vị trí đời thường] [rá] ở [quận] |
| MOGGUMEONG / Tiệm thịt nướng như phim Hàn\ndành cho người lười | TÊN / Tiệm [loại] như [hình ảnh] dành cho [kiểu người] |
| ~The Crab Shack~ / Hải sản sốt Cajun\nngon nhất từng ăn ở Sài Gòn | ~Tên~ / [món chủ lực] / [cảm nhận cá nhân có giới hạn] |
| Trời mưa\nmọi người sẽ chọn\nđi ăn mì lạnh hay canh nóng? | [tình huống] + câu hỏi chọn A hay B (quán trả lời được cả 2) |
| Hẹn hò người iu / THỊT NƯỚNG HÀN QUỐC / Nổi tiếng da heo nướng siu ngon | [dịp đi] / LOẠI QUÁN / [món nổi tiếng] |
| hủ tíu mì gà cá\nngon ngon quận 3 | [món] + từ láy + [quận] (kiểu viết tay, chữ thường) |
| Đây là bữa ốc\nNgon nhất trong tháng vừa rồi mình ăn | Đây là bữa [món] + [mức khen có giới hạn thời gian] |

### Caption kể chuyện (không gian, phục vụ, đi với ai)
- "Quán mới mở\nnằm bên hông CMT8" → [tình trạng]\n[vị trí cụ thể]
- "Không gian giống hệt\nnhư trong phim Hàn hay xem" → [chỗ] giống [hình ảnh ai cũng biết]
- "Bước vào đây tưởng đâu đang\nở bên Trung thiệt vậy á :))" → [hành động] tưởng đâu [chỗ khác] + 1 trợ từ
- "Mình đi giờ trưa khá đông khách,\nquán chỉ có 1 cô đứng bếp & 1 bạn nhân viên" → giờ đi + quan sát thật, có con số
- "Các bạn nhân viên sẽ nướng\ncho mình từ a-z luôn" / "Việc của mình chỉ việc ăn thoi" → câu 1 kể việc, câu 2 là câu ngắn đùa nhẹ
- "Càng về tối càng đông\nmà mấy bạn vẫn siêu nhiệt tình" → [điều kiện khó] mà [vẫn điểm tốt]
- "Anh chủ siêu nhiệt tình luôn" → [người thật] + 1 tính từ + luôn

### Tên món (dish_label)
Chọn **1 kiểu** và giữ nó suốt video:
- Title Case: "Mandu Chiên 🥟", "Canh Rong Biển", "Miến Trộn".
- IN HOA đầu câu rồi mô tả chữ thường: "CÁ NẤU CẢI CHUA chuẩn vị Hồ Nam,…".
- Chữ thường viết tay: "hủ tiếu khô", "cơm lươn".
- Tên tiếng Anh: "• SOURDOUGH BURGER MUSHROOM •", "Gamberoni Pasta".
- Có dòng phụ: "Best seller\n✨Hải sản sốt Cajun✨", "Món tủ của tui\n✨Cua hấp sữa sốt Thái✨".

### Mô tả món (dish_desc), 4 khuôn hay gặp nhất
1. **Hai tính từ + cách ăn:**
   - "Da heo giòn rụm, dai nhẹ\nchấm bột đậu nành thơm lắm"
   - "Bò mềm, béo, mọng nước\nnướng lên thơm lắm"
2. **Thành phần A + B:**
   - "Pasta sốt gạch đầu tôm + tôm sú biển tươi"
   - "500gr crawfish + 500gr tôm sú"
3. **Món + cách ăn / kết luận ngắn:**
   - "Sườn bò không xương\nchấm muối hợp vị 😋"
   - "Gọi thêm Salad Khô\năn cùng cho đỡ ngán"
   - "Húp miếng canh nóng hổi\nbao phê"
4. **Song song** (dùng 1 lần mỗi video):
   - "béo của gạch, ngậy của sữa"
   - "tưởng không ngon\nnhưng mà ngon không tưởng"

Với video giọng nói (subtitle), mỗi câu ngắn 3–6 chữ và đổi liên tục, kiểu v01/v04:
"tôm sú siêu to, thịt tôm chắc và ngọt" → "sợi mỳ dai vừa phải" → "thơm mùi gạch, không ngấy".

### Điểm trừ (minus): chê thật nhưng nhẹ, viết phẳng
- "Canh nêm nhạt,\ncó thể thêm muối/tiêu/ớt\ncho đậm đà hơn" → [món] [lỗi] + [cách khắc phục]
- "Mì lạnh ở đây dùng sợi nhỏ dai\nmà nước chưa ngon lắm" → [điểm được] mà [điểm chưa được] + "chưa … lắm"
- "mỗi tội nếu ăn hơi nhanh\nthì sẽ dễ bị sặc vì vị nồng của ớt nhen" → mỗi tội + [tình huống] + nhen
- "Panchan đơn giản" / "Gọi thêm soup mandu bánh gạo\năn chơi cũng ổn" → khen có chừng mực: "cũng ổn", "khá", "đơn giản"
- "Nước cùng rau cần nước\nthấy lạ hen.." → nói thật là lạ miệng
- Mẹo thay lời chê: "Đi 2 người gọi 1 phần cơm là được rồi\nđể bụng ăn món khác kkk" (ngầm nói phần ăn to)

### Mẹo, rá (tip / price)
- "Đi từ 17h-18h\ncòn được tặng bánh hẹ"
- "Must try thêm mỳ lạnh\nđể buổi nướng ngon hơn nhen"
- "Recommend gọi set để thử:\nthịt, nọng, thú linh, nấm.. đủ cả"
- "me nu đa dạng, từ 30xu thui"
- "chất lượng vậy mà có 50xu\ntin được khum"
- "Mình chọn combo 590xu gồm,\n600g thịt và tất cả loại lòng"
- "Rau sống, nước suối, khăn ướt\npanchan.. refill mĩn pí"

### Câu chốt / end card
- Chốt: "Thèm hải sản xốt ca jun\nmình sẽ quay lại tiếp 😙", "lần sau thì chắc là\ntui sẽ thử đi chi nhánh Bến Thành", "Noel này lập kèo ghé\nMoggumeong nha".
- End card: **TÊN QUÁN** + 📍 địa chỉ + ⏰ giờ. Không số điện thoại, không "ghé ngay".

## 4. Từ khen người thật dùng (thay cho "ngon / tuyệt vời / hấp dẫn")
- **Độ ngon:** cuốn, siêu cuốn, ngon xỉu, đã miệng, bao phê, okela, đều đỉnh, hợp gu, hợp vị, over hợp, 10 điểm luôn, ngon mắt, ăn chơi cũng ổn, khá dễ ăn, đỡ ngán.
- **Kết cấu:** giòn rụm, giòn nhẹ, dai nhẹ, dai vừa phải, mềm mọng, mọng nước, chắc và ngọt, tươi dày, beo ngon, béo ngậy, ngọt thanh, nóng hổi, cay tê, cay cay tê tê, the mát, thấm đẫm, thấm đều sợi, được áo đều.
- **Số lượng:** ê hề, đầy ụ, đầy ắp, đầy đặn, một tô cực to, refill thoải mái, phờ ri (free).
- **Rá:** giá mềm → viết "rá mềm"; giá hạt dẻ → viết "rá hạt dẻ"; dùng "xu" thay "k" (30xu, 50xu).

  Quy tắc nhà luôn thắng chữ trong mẫu:
  - **rá** (không viết "giá"); **me nu**; **giữ chỗ** (không viết "đặt bàn"); **dép lào**;
  - không rượu, soju, giải phẫu;
  - không số điện thoại.

  Mẫu v06 viết "Nên đặt ban trước nhé"; mình viết "Nên giữ chỗ trước nhé".
- **Mức độ có chừng mực:** khá thích, khá dễ ăn, cũng chất lượng nha, chưa ngon lắm, hơi.

## 5. Dấu hiệu "giả" (lint/copy_check bắt, tự soát thêm)
1. Câu nào cũng kết bằng nha/nè/á/luôn. Mẫu thật có nhiều câu không trợ từ.
2. Câu nào cũng chơi chữ hoặc so sánh. Cả video chỉ nên có 1–2 câu "đắt".
3. Văn cảm xúc trừu tượng: chữa lành, thanh xuân, ấm lòng, trọn vẹn, bình yên, tâm hồn.
4. Văn quảng cáo hoặc AI: xem `caption-copywriting.md` §0b.
5. Câu khen mà không có danh từ: "Ngon xuất sắc luôn nha" (ngon cái gì?). Mẫu thật luôn có tên món hoặc chi tiết đi kèm.
6. Câu 1 dòng dài 12+ chữ. Phải ngắt thành 2 dòng.
7. Gọi người xem kiểu MC: "các bạn ơi", "cả nhà ơi", "ghé ngay". Mẫu thật gần như không gọi; nếu có thì dùng "mọi người".
8. Câu có dấu chấm cuối, hoặc emoji ở mọi câu.
9. Trộn 3–4 kiểu xưng hô. Chọn 1 trong 3: tui / mình / ẩn ngôi.

## 6. Bảng 14 video mẫu: chọn video gần quán mình nhất

| Mã | Kênh | Quán | Giọng |
|---|---|---|---|
| v01 | @diuanhlaca | hủ tiếu mì gà cá Q3 | tui, giọng nói kể chuyện, chữ thường, chê kiểu "mỗi tội… nhen" |
| v02 | — | quán Tứ Xuyên Q7 | tui, tên món IN HOA, ":))" |
| v03 | Đi Đi Ngại Chi | nướng Hàn Q2 | mình, "..", "refill mĩn pí", CTA theo mùa |
| v04 | @diuanhlaca | pizza & pasta Thảo Điền | tui/tụi tui, voice, tên món tiếng Anh, "A + B" |
| v05 | — | nướng Hàn Thảo Điền | tui, "nèee", Title Case |
| v06 | Đi Ăn Thôi | hải sản Cajun Q2 | tui → mình, "Chời ơi", >.<, ✨tên món✨ |
| v07 | — | ốc Hà Nội | phỏng vấn chủ quán, giọng Bắc, "~", "@@" |
| v08 | — | lẩu Trùng Khánh Q10 | mình, "Ta nói", "okela", "Phờ-ri" |
| v09 | — | nướng vibe Hàn Tân Bình | ẩn ngôi, "xu", "khum", "thui", nhãn món + emoji |
| v10 | tuhoangdethuong | Nhật núp hẻm Q3 | tui, "tốp tốp", "kkk", mẹo thay chê |
| v11 | Đi Ăn Thôi | cafe chay Thảo Điền | ẩn ngôi, "!!!", >.<, • TÊN •, dịu |
| v12 | @utcungdidau | Hàn canh/mì lạnh Q7 | Mình, điềm tĩnh, gần như không trợ từ, CHÊ THẬT |
| v13 | @utcungdidau | nướng Hàn mở khuya Q7 | mình, "nhen", "thoi", nhiều tip, "590xu" |
| v14 | @toiladansaigon | BBQ Ông Mập Q1 | ẩn ngôi, "iu/siu/lun", "Kêu thêm…" |

- **Quán tự review (voice: quan):** giữ đúng khuôn câu trên, chỉ đổi ngôi sang "quán mình / tụi mình".
- **Spa:** chọn giọng v11 (dịu, ẩn ngôi, ít trợ từ) hoặc v12 (điềm tĩnh), kèm từ ngữ trong `spa.md`.

## 7. Ví dụ viết lại (trước → sau)

**Trước** (skill cũ viết, nghe giả):
```
Quán nướng siêu chill luôn nha mọi người ơi
Thịt bò mềm tan chảy, ngon xuất sắc luôn á
Không gian ấm cúng, chữa lành tâm hồn nè
Rá cả hợp lý, nhân viên dễ thương xỉu luôn
Ghé ngay kẻo lỡ nha cả nhà
```

**Sau** (theo khuôn v13 + v12):
```
Quán nướng mở tới 2h sáng
ngay trong hẻm Q.10
Mình gọi set 399xu
có ba chỉ, nạc vai, lòng non
Ba chỉ nướng lên giòn mép
cuốn rau chấm tương đậu siêu cuốn
Nạc vai hơi khô nếu nướng lâu
nên gắp sớm 1 xíu
Đi sau 21h còn được
refill panchan thoải mái
Càng khuya càng đông
mà mấy bạn vẫn nướng dùm từ a-z
```
Bản sau có 12 dòng chia thành 6 câu, mỗi câu 2 dòng; 3 con số; 1 điểm trừ thật; 2 câu có trợ từ/khẩu ngữ; không câu nào cố duyên.

## 8. Video nào trong mẫu kéo tương tác cao nhất (số liệu thật, lấy 25/12/2026)

`text_corpus.py style vNN` in kèm số liệu. Khi chọn khuôn câu, **ưu tiên video lượt xem cao**: lệnh `show` đã xếp câu của video nhiều view lên trước.

| Mã | Kênh | Xem | Tim | Chia sẻ | Tương tác | Dài |
|---|---|---|---|---|---|---|
| v08 | @daitiengnoianuong | 996K | 15,7K | **19,1K** | 3,5% | 34 s |
| v06 | @dianthoii_ (Đi Ăn Thôi) | 996K | 17K | 11,3K | 2,9% | 28 s |
| v03 | @didingaichi | 738K | 7K | 8,2K | 2,1% | 45 s |
| v10 | @tuhoangdethuong | 607K | 12,8K | 9,4K | 3,7% | 24 s |
| v07 | @annievu259 | 598K | 15,5K | 11,3K | 4,5% | 127 s |
| v09 | @utcungdidau | 422K | 10,5K | 6,2K | 4,0% | 32 s |
| v01 | @diuanhlaca | 305K | 12,1K | 5,4K | 5,7% | 62 s |
| v11 | @dianthoii_ | 229K | 24,4K | 1,6K | **11,4%** | 26 s |
| v02 | @daitiengnoianuong | 105K | 2,3K | 1,3K | 3,4% | 36 s |
| v05 | @daitiengnoianuong | 59K | 3,5K | 0,7K | 7,1% | 41 s |
| v04 | @diuanhlaca | 19K | 1,4K | 0,3K | 8,7% | 71 s |

**Rút ra (áp dụng khi viết):**
1. **Video food được CHIA SẺ nhiều gần bằng (có khi hơn) lượt tim.** Người xem gửi cho bạn để rủ đi ăn. Vì vậy chữ phải có đủ thông tin để đi được: món, khu vực, rá, giờ, mẹo. Video thiếu thông tin thì ít share.
2. **Hook của cả 5 video top đều có ba phần: [món/loại quán CỤ THỂ] + [1 điểm khác biệt hoặc 1 lời khẳng định cá nhân] + [khu vực].**
   - "Tiệm lẩu Trùng Khánh của anh chủ người Trung / đang hot tại Quận 10"
   - "Hải sản sốt Cajun / ngon nhất từng ăn ở Sài Gòn"
   - "Tiệm thịt nướng như phim Hàn / dành cho người lười"
   - "Quán ăn Nhật núp hẻm / giá mềm ở Quận 3"

   Video thấp view nhất (v04, 19K) có hook chỉ "pizza & pasta / Thảo Điền": không có điểm khác biệt, lại dài 71 s.
3. **Độ dài:** 4/5 video top dài 24–45 s. Chỉ dài hơn khi có câu chuyện, như v07 có chủ quán kể.
4. **Caption đăng bài của video top** là một câu nói thật, có tò mò hoặc khẳng định:
   - "Hải sản sốt Cajun ngon nhất mình từng ăn ở Sài Gòn"
   - "Tui đã biết lý do tại sao cái quán này hot…"
   - "Tiệm lẩu Trùng Khánh mới tại Quận 10, hiện mới bán…"
5. **Tỉ lệ tương tác cao nhất (11,4%) là v11, giọng dễ thương** ("Chời ơi", >.<, !!!) cho đối tượng hẹp ("team thích ăn chay thèm cafe"). Muốn nhiều tim/lưu thì gọi đúng nhóm người xem; muốn nhiều view thì dùng hook kiểu ở ý 2.
