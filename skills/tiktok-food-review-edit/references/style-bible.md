# Style bible — học từ 10 video review food viral (TikTok VN)

Nguồn: 10 video mẫu sếp gửi (576x1024, 30 fps, 25–128 s). Số liệu đo bằng ffmpeg
(scene detect, signalstats) và librosa (tempo). Dùng file này để quyết định, không đoán.

## 1. Bảng phân tích từng video

| # | Quán / kênh | Dài | Nhịp cắt (median) | Kiểu chữ | Màu | Ghi chú đáng học |
|---|---|---|---|---|---|---|
| 1 | Hủ tíu mì gà cá Hảo Phát Q3 — @diuanhlaca | 63 s | 0,98 s | Viết tay mảnh (Pangolin) "hủ tíu mì gà cá" + 2 tag nhỏ màu bạc hà "ngon ngon" trái / "quận 3" phải | Tự nhiên, sáng (Y 135), ít bão hoà | Hook = muôi sốt đen rưới lên mì. Có VO kể chuyện. Tên món + 1 dòng mô tả giữa khung. End: biển hiệu + địa chỉ + danh sách món "(1) (2) (3)" |
| 2 | Moggumeong BBQ Hàn Q2 — Đi Đi Ngại Chi | 36 s | 1,20 s (cực đều) | Chữ ký "M" script + sans đậm "OGGUMEONG", kicker tiếng Hàn xoay -6°, pin "Quận 2" | Ấm, đỏ thịt | Logo kênh góc phải trên. Caption kết thúc bằng ".." ("đặc biệt..", "thấy lạ hen.."). CTA mùa vụ "Noel này lập kèo ghé…" |
| 3 | Thất Lý Tương (Tứ Xuyên) Q7 | 45 s | 1,23 s | Tên quán Baloo/rounded đen đậm HOA + mô tả rounded; caption trắng đậm, TÊN MÓN viết HOA ngay trong câu | Tối, ấm (Y 91) | 2,5 s đầu có riser/whoosh. Món: "CÁ NẤU CẢI CHUA chuẩn vị Hồ Nam…". End: phòng VIP + tên + địa chỉ + giờ |
| 4 | Today with you (pizza & pasta) Thảo Điền — @diuanhlaca | 71 s | 1,13 s | "pizza & pasta" italic tròn xanh ngọc + "Thảo Điền" vàng + ngôi sao doodle; tên món viết tay giữa khung + mô tả nhỏ, keyword vàng | Sáng, ấm hồng | Selfie mở đầu cầm đĩa. Reaction chu môi. Kết bằng photobooth + mặt tiền. >1 phút |
| 5 | Butoomac BBQ Hàn An Khánh | 41 s | 1,20 s (cực đều) | "BUTOOMAC" sans siêu đậm (Be Vietnam Black) + kicker Hàn + 2 dòng mô tả | Tối moody (Y 95), tủ thịt neon hồng | End card có icon 📍 ⏰. Caption "Điểm tui thích nhất là panchan ê hề nhiều cỡ này nèee" |
| 6 | The Crab Shack (hải sản sốt Cajun) | 29 s | 1,30 s (đều) | "The Crab Shack" serif vàng UỐN CONG + sparkle ✦; caption viết tay trắng, dòng 2 vàng | Rực nhất (Sat cao nhất), đỏ cam | Ghi chú nghiêng "* miễn phí" cạnh bánh. "Chời ơi xuất sắc!!!", "Thêm miếng cơm nữa xỉuuu" |
| 7 | Quán ốc Bách Khoa (Hà Nội) | 128 s | 1,20 s | HOA đậm "QUÁN ỐC NGON & ĐẦY ĐẶN" + dòng nhỏ kết thúc "~" | Đêm, vàng ấm | Mukbang có nói chuyện, nhiều cận phô mai kéo sợi, rưới sốt trứng muối, menu |
| 8 | Xiao Ge Hotpot Q10 | 35 s | 1,23 s (đều) | "XIAO GE HOTPOT" condensed đậm (Oswald) + kicker "小哥火锅" + 2 dòng mô tả | Ấm, decor đèn lồng | Caption "Nhìn đẹp lắm luônnn", "Bò viên ngon nèee". End = mặt tiền + tên + địa chỉ + giờ |
| 9 | Tiệm Nướng Trước Sân Tân Bình | 33 s | 1,00 s | Viết tay tròn (Mali) trắng, kicker Hàn màu cam, caption nghiêng nhẹ theo món | Ấm vừa | "rá siu hạt dẻ", "từ 30xu thui", "tin được khum". Tên món đặt xoay nghiêng cạnh món |
| 10 | Tròn Kitchen (cơm Nhật) Q3 — @tuhoangdethuong | 25 s | 1,48 s | "Tròn Kitchen" viết tay vàng nảy chữ (jitter) + mô tả viết tay | Ấm, rực | Cận lòng đỏ trứng + đũa, khò lửa sushi, watermark "video by …" mờ |
| 11 | Zeroism vegan (tiệm cafe chay) Thảo Điền — Đi Ăn Thôi | 27 s | 1,23 s (cực đều) | Tên quán viết tay nghiêng nhỏ + "TIỆM CAFE CHAY" Baloo HOA trắng + lá xanh + dòng phụ viết tay + hàng sparkle; nhãn món 2 tầng "• SOURDOUGH ROASTED BAGUETTE •" vàng nhỏ giãn chữ + 2 dòng mô tả viết tay; keyword xanh bạc hà | Tự nhiên sáng (Y 116, Sat thấp 19, ấm nhẹ) | **Chia đôi trên/dưới có dải đen giữa, caption nằm trên dải**; mở và kết bằng cùng cảnh người bước vào quán (bookend); cảnh thành phố về đêm làm mood; caption USP trên cảnh pha chế/nguyên liệu ("Không dùng sữa bò, trứng, mật ong…"); preset `cafe_chill`, template `cafe_chill.json` |
| 12 | Jinji Korean Food Q7 — @utcungdidau | 32 s | ~1,3 s | Hook câu hỏi lựa chọn: "Trời mưa" **gõ từng chữ có con trỏ** trên đường cong nhẹ + "mọi người sẽ chọn / đi ăn {mì lạnh} hay {canh nóng}?" (2 từ khoá vàng); caption nhỏ trắng đậm (Be Vietnam Pro) ở y≈0.24 | **Tối điện ảnh** (Y 79, vùng sáng nén ~117–138, ấm) | Kể chuyện ngôi thứ nhất, nhận xét THẬT: "giờ trưa đông, chỉ 1 cô bếp & 1 bạn nhân viên", "canh nêm nhạt, thêm muối/tiêu/ớt", "panchan đơn giản"; cảnh **hoá đơn**; end card chữ trắng nhỏ ở trên khung. Preset `story_dark`, template `story_dark.json` |
| 13 | Jang Gun BBQ Q7 — @utcungdidau | 40 s | ~1,0 s (đều) | Chữ Hàn vàng nhỏ + "QUÁN THỊT NƯỚNG" chữ tròn dày vàng viền nâu uốn cong + 2 dòng phụ giãn chữ; caption chữ tròn giãn chữ; **end card từng dòng trên hộp đen** | Tối điện ảnh, ấm | Tip thật: "Đi từ 17h–18h còn được tặng bánh hẹ", "Các bạn nhân viên sẽ nướng cho mình từ a–z"; preset `bbq_night` |

Tổng hợp: nhịp 1,0–1,3 s/cảnh (~2 beat ở 90–120 BPM); 6/13 video cắt đều tăm tắp (template beat);
chữ luôn CĂN GIỮA; KHÔNG ai dùng hiệu ứng chuyển cảnh cầu kỳ; KHÔNG ai dùng viền chữ đen dày.

## 2. Hệ thống chữ (đã mã hoá trong `assets/styles.json`)

### Khối tiêu đề (hook, 0 → ~3,6 s, giữ qua 2–3 cảnh)
```
        호치민 2군 타오디엔          <- kicker: tiếng Hàn/Trung/Nhật hoặc tag nhỏ, 36–40 px, (có thể xoay -6°)
     XIAO GE HOTPOT                 <- title: 100–135 px, trắng, HOA, bóng mềm (0,5,14px,60%)
 Tiệm lẩu Trùng Khánh của anh chủ    <- subtitle: 42–46 px, rounded sans, 1–2 dòng, ≤ 860 px
     người Trung đang hot tại Q10
```
- Tâm khối ở y ≈ 0.28–0.33 (trên 1/3) — ngay trên món, nhìn như chữ "đặt lên" đĩa.
- Bề rộng title ≈ 75–90% khung. Không vượt 960 px.
- Chữ không viền; độ đọc được nhờ bóng đổ mềm + chọn cảnh có vùng tối/đều phía trên.
- Kiểu cute: title vàng #FFD84D có viền nâu cam 3 px + cong (arc 20–30°). Sparkle có trong mẫu gốc nhưng luật nhà tắt mặc định (`"override": {"sparkles": true}` khi sếp muốn).

### Caption giữa video
- 1–2 dòng, 34–50 px, trắng + bóng mềm 70%; dòng 2 hoặc cụm keyword tô vàng #FFE066.
- Vị trí: hoặc y ≈ 0.29–0.31 (review), hoặc y ≈ 0.58–0.64 (vlog, đặt trên món). Cả video giữ 1 vị trí.
- 1 caption sống qua 2–3 cảnh (2,4–3,6 s). Đổi caption = đổi ý, không đổi theo mỗi cut.
- Tên món: dòng riêng to hơn (52–66 px) + dòng mô tả cảm giác ngay dưới (32–44 px).

### End card (2–3 s cuối)
- Nền: mặt tiền / biển hiệu / không gian về đêm (đèn ấm).
- TÊN QUÁN (font title) + `:pin:` địa chỉ ngắn + `:clock:` giờ mở cửa. Căn giữa, y ≈ 0.33–0.40.

### Watermark
@handle 26–30 px, opacity 40–60%, giữa khung y≈0.6–0.66 hoặc logo góc trên phải. Mờ, không che món.

### Font kit (Google Fonts, OFL, đủ dấu tiếng Việt — đã kiểm từng glyph)
| Vai trò | Font | Giống mẫu |
|---|---|---|
| Title condensed | Oswald 700, Anton, Barlow Condensed | Xiao Ge Hotpot |
| Title siêu đậm | Be Vietnam Pro Black / ExtraBold | Butoomac, quán ốc |
| Title tròn | Baloo 2 800, Paytone One | Thất Lý Tương |
| Subtitle / caption tròn | Quicksand 700, Baloo 2 700 | mô tả dưới title |
| Viết tay dễ thương | Mali Bold, Itim, Sriracha | Tròn Kitchen, Trước Sân, Crab Shack caption |
| Viết tay mảnh (vlog) | Pangolin, Patrick Hand | diuanhlaca |
| Display serif/script | Lobster, Pacifico, Dancing Script, Playfair Italic | The Crab Shack, chữ M của Moggumeong |
| Italic tròn | Nunito Italic 900 | pizza & pasta |
| Kicker CJK | Noto Sans SC / KR / JP (tải bằng setup_fonts.py) | 小哥火锅, 호치민 |
KHÔNG dùng Lilita One (thiếu dấu tiếng Việt).

### Animation chữ (đo từ mẫu: rất tiết chế)
- Title / tên món / end title: `pop` (scale 55%→105%→100% trong 0,24 s, easeOutBack) + whoosh/pop SFX.
- Caption: `fade` 0,18 s vào, 0,14 s ra. `slide` (trượt lên 46 px) cho list.
- Không typewriter, không chữ bay vòng, không glitch.

## 3. Màu — đo được và cách làm

Số đo mẫu (thang YUV 8-bit, median): Cr (V) 137–155 (luôn > 128 = ấm), Cb (U) 102–118 (< 128),
độ sáng trung bình 91–135, vùng sáng 10% cao nhất 148–200 (không cháy), vùng tối 35–61 (không đen kịt).

=> Công thức "ngon mắt": ấm lên (đỏ/vàng), bão hoà +15–30% chủ yếu qua vibrance (không làm cháy màu da),
contrast nhẹ dạng S, giữ highlight mềm (phô mai/đĩa trắng không cháy), nét nhẹ (unsharp 0.5).

| Preset | Dùng cho | Hiệu quả trên footage phẳng (Sat 19 → ) |
|---|---|---|
| appetite_warm | mặc định | Sat 28, V +4, U -8 |
| red_spicy | lẩu, cay, tôm hùm đất, kimchi, thịt nướng | Sat 31, đỏ cam đậm, vàng óng |
| night_glow | đêm, BBQ, neon | nâng tối, highlight ấm, bóng hơi lạnh |
| bright_cafe | cafe, brunch, bánh | sáng +, contrast -, ấm nhẹ |
| moody_film | decor Trung/Hàn cổ, quán sang | tối hơn, bóng teal, grain, vignette (giống video 3, 5) |
| fresh_clean | sushi, salad, matcha, hải sản tươi | xanh lá sạch, trắng trung tính |

Mẹo thực chiến:
- Footage quay chế độ Vivid / đã có filter: `grade_strength` 0.4–0.6.
- Cảnh tối (bright < 70): `exposure` +0.04…+0.08 trên clip đó, hoặc `night_glow`.
- Da người trong khung (reaction) bị đỏ: hạ preset clip đó xuống `appetite_warm` + strength 0.6.
- Đồng nhất: cùng 1 preset cả video; chỉ đổi preset ở end card ban đêm.

## 4. Nhịp & dựng

- Tempo nhạc mẫu: 80–123 BPM (đa số 90–117). Mỗi cảnh = 2 beat. Money shot = 3–4 beat.
- Cắt TRÊN beat (render.py tự khớp `beats`). Không cắt giữa động tác: chọn `in` sao cho động tác
  (rưới, gắp, cắn) bắt đầu ngay đầu cảnh — người xem phải thấy chuyển động ở frame đầu.
- Trình tự món: toàn cảnh bàn (overhead) → cận món → action (gắp/kéo/rưới) → reaction/cắn.
- Lặp cảnh hook: cảnh đẹp nhất có thể xuất hiện lại ở giữa video (mẫu 6, 10 làm vậy).
- Camera move nhân tạo: ít. `punch` (zoom hit 13% → 0 trong 0,3 s) khi mở món mới,
  `push_in` 7% cho cảnh tĩnh/ảnh chụp. Slow-mo 0.6–0.7x cho rưới sốt, phô mai kéo, khói.
- Flash trắng 0,13 s (`fx: flash`): mặc định KHÔNG dùng (luật nhà: không zoom-blur/flash). Chỉ khi sếp yêu cầu.
- Push-in 1.00 → 1.045 mỗi cảnh là mặc định (cảm giác máy quay "sống" dù footage tĩnh).

## 5. Âm thanh (lớp)

> Luật nhà CY HUB: file giao KHÔNG có nhạc nền (sếp gắn sound trong TikTok). Nhạc chỉ dùng để dò beat
> (`"mix": false`). Các lớp 2–4 bên dưới luôn có; lớp 1 chỉ khi sếp yêu cầu.

1. Nhạc nền: trending sound tươi, vocal nhẹ hoặc lo-fi/pop K/C-pop vui; gain -2…-4 dB khi không VO.
2. Voice-over (nếu có): giọng tự nhiên kể như nói với bạn; nhạc tự duck ~10 dB khi có tiếng.
   Làm VO bằng skill `voice-work-vieneu-voicestudio`.
3. Âm thanh thật của món (ASMR): xèo xèo, sôi, giòn — giữ -14…-18 dB dưới nhạc; cảnh đắt -6 dB.
   Nếu footage không có tiếng, lót `sizzle` SFX -18 dB dưới cảnh nướng/lẩu.
4. SFX: whoosh lúc title vào (hoặc riser 1,5 s trước money shot), pop cho tên món, ding cho end card, kaching cho "bình dân"/"hạt dẻ",
   sparkle cho preset cute, boom nhẹ cho punch zoom. KHÔNG gắn SFX mọi caption.
5. Loudness -14 LUFS, true peak ≤ -1 dBTP (render.py tự làm).
- Tài khoản doanh nghiệp (khách F&B) chỉ được dùng Commercial Music Library → xuất thêm `--no-music`
  rồi chọn nhạc CML trong app. Tài khoản cá nhân/KOL: gắn trending sound trong app ở 5–15% để ăn
  traffic từ trang âm thanh.

## 6. Checklist "đạt chuẩn mẫu"
- [ ] Frame 1 đã có món đẹp nhất + khối tiêu đề.
- [ ] Không cảnh nào > 3 s trừ reaction/money shot.
- [ ] Mọi chữ trong vùng an toàn, có bóng, đọc được trên nền.
- [ ] Keyword vàng mỗi caption tối đa 1 cụm.
- [ ] Màu ấm, không cháy, da người tự nhiên.
- [ ] Có tiếng món ăn thật nghe được.
- [ ] End card đủ tên + địa chỉ + giờ.
- [ ] qc.py không còn WARN chưa giải thích.

## 7. Chữ + món + người: 10 bố cục học từ video mẫu (xem kỹ từng khung)

| # | Bố cục | Thấy ở | Cách làm trong plan |
|---|---|---|---|
| 1 | **Nhãn món cố định + dòng bình luận đổi theo cảnh**: tên món giữ 3–5 cảnh, dòng dưới đổi mỗi 1–2 cảnh | diuanhlaca (Gamberoni Pasta, hủ tiếu khô, mì cá cay) | 1 text `dish` từ `c6` tới `c10e`; nhiều text `dish_desc` nối tiếp `c6–c7e`, `c8–c8e`, `c9–c10e` |
| 2 | **Chữ ngang ngực/cằm khi có người**: chữ nằm dưới mặt, trên món, không bao giờ che mặt | diuanhlaca, quán ốc | preset `vlog_diary` (y≈0.58–0.64) hoặc `y` riêng; kiểm `--preview` mặt có bị che không |
| 3 | **Người giơ món lên trước mặt -> chữ ngay dưới món** | Gamberoni Pasta (con tôm che mặt) | `dish` y≈0.58, `dish_desc` y≈0.62 |
| 4 | **Nhãn uốn theo vành bát/đĩa** | Tròn Kitchen ("cơm cá hồi cay", "cơm lươn") | `"override": {"arc": 18}` + đặt `y` ngay trên mép bát |
| 5 | **Nhãn nghiêng theo cạnh khay** | Tiệm Nướng Trước Sân ("Mandu Chiên") | `"override": {"rotate": -14}` + `x`,`y` cạnh món |
| 6 | **2 nhãn cho 2 món trong 1 khung**, mỗi nhãn sát món của nó | Trước Sân ("Canh Rong Biển" / "Canh Sườn Bò") | 2 text `label`/`dish` cùng thời gian, `x`,`y` khác nhau (lint kiểm không đè) |
| 7 | **Tiêu đề nằm ở khoảng trống giữa muôi và bát** khi rưới sốt | hủ tiếu Hảo Phát | `y` của block = vùng trống (xem preview), không đè dòng sốt |
| 8 | **Header phần chạy nhiều cảnh + dòng phụ đổi** ("QUÁN ỐC NGON & ĐẦY ĐẶN" / "Các món sốt ở đây siêu đỉnh ~") | quán ốc | block kicker/title giữ `c8–c12e`, caption phụ đổi theo cảnh |
| 9 | **Câu kể chuyện chia qua nhiều cảnh** (1 vế/cảnh, cùng chỗ) | diuanhlaca | các `caption` liền nhau, cùng `y`, mỗi cái 1 cảnh |
| 10 | **Danh sách đánh số** "(1) mì cá cay (1) hủ tiếu cá cật khô (1) sủi cảo" trên tô súp | Hảo Phát | `caption` nhiều dòng `\n` (≤3 dòng ngắn, `override` max_w nhỏ) |

### Bố cục học thêm từ video 11 (Zeroism vegan — Đi Ăn Thôi)
| # | Bố cục | Cách làm trong plan |
|---|---|---|
| 11 | **Chia đôi trên/dưới có dải đen ở giữa, chữ nằm trên dải đen** (2 cảnh khách/không gian chạy cùng lúc) | clip `{"layout": "split_band", "srcs": [a, b]}` + caption cùng thời gian `"y": 0.5` |
| 12 | **Caption chạy tiếp qua cảnh sau và đổi chỗ** (cảnh đêm ở y 0.30 -> xuống dải đen ở y 0.50, cùng một câu) | 2 text cùng nội dung, cảnh 1 bình thường, cảnh 2 `"y": 0.5, "anim": "none"` (lint tính chung thời gian đọc, không pop lần 2) |
| 13 | **Bookend**: cảnh người bước vào quán xuất hiện ngay sau hook, rồi quay lại làm nền end card | dùng 2 đoạn khác nhau của cùng file (đầu & cuối), end card đặt trên đoạn cuối |
| 14 | **Cảnh mood không phải món** (thành phố về đêm, đường phố) chèn 1 cảnh để kể "chân ái của team…" | 1 clip 2 beat + caption có câu trích `{"…"}` tô màu |
| 15 | **Caption USP trên cảnh quy trình** (barista pha, lò nướng, tủ bánh): nói điều khác biệt của quán | caption 2 dòng kéo qua 2 cảnh quy trình liền nhau |
| 16 | **Nhãn món 2 tầng**: tên món tiếng Anh/tiếng gốc nhỏ, HOA, giãn chữ, màu vàng, có chấm hai bên + 2 dòng mô tả to hơn | `dish` = `":dot: Tên món :dot:"` + `dish_desc` (preset `cafe_chill`) |
| 17 | **Tiêu đề có sticker lá + hàng ornament nhỏ** dưới dòng phụ | `"Tiệm cafe chay :leaf:"` + subtitle `":spark: :heart: :spark:"` size nhỏ |

### Khối tiêu đề kiểu quán Hàn (SEEAT Korean Food) — preset `korean_pop`
| # | Bố cục | Cách làm |
|---|---|---|
| 18 | **Logo chữ Hàn trong vòng oval vẽ tay** ở trên cùng (씨앗) | role `kicker` có `"badge": "oval"` (chữ Hàn cần `setup_fonts.py`) |
| 19 | **TÊN QUÁN chữ tròn siêu dày màu vàng kem** (Coiny), to ~85% bề ngang | role `title` |
| 20 | **Dòng 2 cùng màu, ngôi sao tối nằm trong lòng chữ o/a/e/d** ("Korean Food") | role `title2` (`"counter_stars": "#2A1A0E"` — engine tự tìm lòng chữ, tô kín rồi đặt sao) |
| 21 | **Mô tả Nunito nghiêng đậm trắng, 2 dòng**, bóng tối đậm | role `subtitle` |
Cả khối căn giữa, tâm y≈0.41 (thấp hơn sẽ đụng cột nút TikTok bên phải), đè lên cảnh bàn đầy món (tay đặt đĩa xuống). Dùng được `badge`/`counter_stars` cho preset khác qua `override`.

### Hook câu hỏi theo địa điểm (Băng Nhi Ăn Gì Thế) — preset `question_hook`
| # | Bố cục | Cách làm |
|---|---|---|
| 22 | **Kaomoji dễ thương trên cùng** ฅ^•ﻌ•^ฅ (mèo giơ tay) — thay emoji, vẫn hiển thị đúng | role `kicker` gõ thẳng kaomoji; engine tự lấy font phụ (Thái/Ả Rập/Symbols) cho ký tự lạ |
| 23 | **TÊN THÀNH PHỐ/KHU VỰC chữ tròn siêu dày màu kem** ("SÀI GÒN", "QUẬN 3", "ĐÀ LẠT") | role `title` |
| 24 | **Câu hỏi đúng nỗi băn khoăn của người xem, 1 dòng** ("Quán ăn healthy ở đâu ngon ?") | role `subtitle` (tự thu nhỏ để nằm 1 dòng) |
Cả khối căn giữa, tâm y≈0.29, đè cảnh bàn đầy món nhìn từ trên. Kaomoji gợi ý: ฅ^•ﻌ•^ฅ · (˶ᵔ ᵕ ᵔ˶) · ʕ•ᴥ•ʔ · (◕‿◕) · ✧˖°.
Ký tự kaomoji nào không có font nào vẽ được thì lint báo lỗi phông như emoji -> đổi kaomoji khác.

### Học thêm từ @utcungdidau (video 12–13) — dễ lên xu hướng
| # | Bố cục / kỹ thuật | Cách làm |
|---|---|---|
| 25 | **Chữ gõ từng ký tự có con trỏ** ("Trời mưa\|") làm hook, dòng câu hỏi đứng yên bên dưới | text `"anim": "type"` (engine tự tạo từng bước, giữ nguyên vị trí chữ, kèm tiếng tick nhẹ) |
| 26 | **Câu hỏi lựa chọn A hay B theo hoàn cảnh** ("Trời mưa… đi ăn {mì lạnh} hay {canh nóng}?") — người xem tự trả lời trong đầu, giữ chân tới cuối | 2 cụm `{}` được phép khi câu có "hay" |
| 27 | **Nhận xét thật, có số liệu nhỏ** (đông khách mà ít nhân viên; nêm nhạt -> tự thêm gia vị) | role `minus` + caption thường — xem caption-copywriting §4 |
| 28 | **Cảnh hoá đơn** để nói về rá ("Rá okilah") — không ghi con số khi sếp chưa đưa rá | 1 clip 2 beat cận hoá đơn |
| 29 | **End card chữ nhỏ trắng ở trên khung** (story_dark) hoặc **từng dòng trên hộp đen** (bbq_night) | `end_title`/`end_line` của preset; `"line_bg": ["#000000", 0.88, 14, 6]` dùng cho preset khác |
| 30 | **Màu tối điện ảnh**: sáng thấp, vùng sáng nén (không trắng loá), ấm | `"grade": "cine_dark"` |

### Chữ chuyển động nhẹ để giữ mắt (Đi Ăn Thôi "QUÁN NƯỚNG HÀN") — preset `sparkle_float`
| # | Bố cục / chuyển động | Cách làm |
|---|---|---|
| 31 | **Chữ Hàn viết tay kẹp giữa 2 dấu ~**, uốn cong nhẹ, trên cùng | kicker `"~ 사랑해요 ~"` (font Gaegu — chỉ cho chữ Hàn/Latin, không có dấu tiếng Việt) |
| 32 | **TIÊU ĐỀ chữ tròn đậm HOA trắng + 4 ngôi sao viền trắng quanh chữ, sao bật ra rồi nhấp nháy** | `"decor": "sparkles"` (preset đã bật cho title) |
| 33 | **Cả khối lơ lửng lên xuống + "thở" phóng to thu nhỏ rất nhẹ suốt thời gian hiện** — chữ không đứng im nên mắt người xem bám theo | `"idle": ["float", "breathe"]`; thêm `"wiggle"` (lắc ±1,7°) cho sticker/nhãn |
| 34 | **Dòng phụ viết tay nét nảy nhẹ**, kết bằng dấu chấm ("rẻ xịn giống phim Hàn •") | subtitle Mali + `jitter`; dấu "•" tự đổi sang chấm vector (font Mali vẽ "•" thành ô vuông) |
Đặt khối ở tâm y≈0.37 trên cảnh mặt tiền/người bước vào quán. Chuyển động phải NHẸ (±7 px, ±3%): mạnh hơn sẽ thành rẻ tiền.

### Khối chữ ở 1/3 DƯỚI đè lên vỉ nướng (Moggumung — @phomai ăn ramen) — preset `korean_yellow`
| # | Bố cục | Cách làm |
|---|---|---|
| 35 | **Tên Hàn chữ khối rất to màu vàng** (목구멍) ngay trên tên Latin | kicker Black Han Sans 200 px, vàng #F5D71E |
| 36 | **Tên Latin vàng chữ tròn đậm** (Moggumung) | title Baloo 800 |
| 37 | **2 dòng mô tả trắng giãn chữ, bóng đậm** | subtitle Mali Bold `tracking` 2 |
| 38 | Khối đặt **thấp (tâm y≈0.59)**, đè lên đồ ăn đang nướng ở nửa dưới; nửa trên để kẹp gắp thịt chạy tự do | block `"y": 0.59` |
Bản gốc đè lên cột nút TikTok và vùng caption; bản của skill giữ trong vùng an toàn (đáy ≤ 1450 px, mép phải < 950 px khi thấp hơn y 920),
nên chữ hơi nhỏ hơn bản gốc. Dòng tự xuống `\n` mà quá dài thì engine tự thu nhỏ (không để rớt 1 chữ mồ côi).

### Thương hiệu nhà hàng sang (Đi Đi Ngại Chi — GamDong Korean BBQ) — preset `brand_bold`
| # | Bố cục | Cách làm |
|---|---|---|
| 39 | **Hàng ngang 3 mục trên cùng**: [nhãn địa điểm :pin: Quận 2] [Korean BBQ chữ mảnh] [chữ Hàn mảnh] | phần tử `{"row": [{"role":"kicker",...},{"role":"kicker2",...},{"role":"kicker3",...}]}` trong block |
| 40 | **TÊN QUÁN chữ siêu đậm (Montserrat 900) trắng, rất to**, gần hết bề ngang | role `title` |
| 41 | **2 dòng CHỮ HOA hẹp** (Barlow Condensed) trắng — câu định vị quán | role `subtitle` |
| 42 | Logo kênh góc trên phải (nếu khách có logo PNG) | text `{"image": "logo.png", "x": 0.88, "y": 0.13, "scale": 0.5, "anim": "none"}` |
Khối ở y≈0.28, nền là vỉ than/thịt đang nướng, màu `night_glow`. Hợp nhà hàng sang, chuỗi, khách muốn nhìn "brand".

### Hẹn hò quán nướng (@toiladansaigon — BBQ Ông Mập) — preset `date_night`
Video gốc tải thẳng từ TikTok: **dính logo TikTok 48/73 khung + outro logo từ 32,75 s → chỉ học bố cục, KHÔNG dùng làm footage.**
Màu tối điện ảnh (Y≈79, bão hoà thấp) → grade `cine_dark` / `night_glow`. Vệt nhoè ở 25,7 s là máy quay lia, không phải hiệu ứng chuyển.
| # | Bố cục | Cách làm |
|---|---|---|
| 43 | **Kicker viết tay nghiêng ~8°, đung đưa như con lắc** ("Hẹn hò người iu") nằm trên tiêu đề | text riêng role `kicker`, `"idle": ["swing"]` (±5°, chu kỳ 1,4 s) |
| 44 | **THỊT NƯỚNG HÀN QUỐC** trắng siêu đậm + 2 dòng mô tả nhỏ trắng bóng đen | block `title` + `subtitle`, y≈0.26 |
| 45 | Caption trắng đậm ở y≈0.24, cuối câu có emoji 😋 | engine tự đổi emoji → kaomoji (っ˘ڡ˘ς) để không ra ô vuông; lint báo cảnh báo khi đổi |
| 46 | **End card tên quán + :pin: địa chỉ ở PHẦN TRÊN** khung (không để dưới, tránh caption TikTok) | block y≈0.26 |
Ảnh chụp SEEAT thứ 2 (kênh "xoài ăn quoài") cùng kiểu `korean_pop`, chỉ đặt khối cao hơn (y≈0.22) → dùng `korean_pop` + chỉnh `"y"` của block.

### Thuyết minh kể chuyện (@thienduong.amthuc.64 — mì hải sản Busan, 102 s) — `"voice": "thuyet_minh"` + `letterbox_blur` + `karaoke`
| # | Bố cục | Cách làm |
|---|---|---|
| 47 | Footage NGANG giữ nguyên, nằm giữa (y≈0.26–0.63) trên nền là chính nó phóng to làm mờ tối | `"fit": "letterbox_blur"`, `"frame_y": 0.40` |
| 48 | Phụ đề karaoke 2–3 tiếng IN HOA, trắng viền đen dày, tiếng đang đọc màu vàng, sát mép dưới khung hình | `"karaoke": {"srt": ...}` y≈0.655; engine ngắt đúng cụm nghĩa |
| 49 | Handle kênh nhỏ trên khung hình, không tiêu đề to; phụ đề gốc tiếng Hàn bị làm mờ | `watermark` / kicker nhỏ; `blur` vùng chữ gốc |
| 50 | Cắt theo câu thuyết minh (1,5–3 s), cảnh hậu trường liên tục (sơ chế, máy rửa, nấu) | không beat_sync; QC dùng nhịp thuyết minh |
Lời và 12 công thức tu từ: `caption-copywriting.md` §14. Video mẫu là video Hàn lồng tiếng lại: chỉ học lời + bố cục.

Thêm: tên quán đặt **cạnh** biển hiệu, không đè chữ trên biển; ảnh me nu thì chữ ở trên/dưới, không che món;
watermark mờ 40–60% đặt giữa khung dưới (y≈0.62–0.66) hoặc logo góc trên phải.

## 8. Kiểm soát chất lượng (tự động, không cần nhớ)

**Logo TikTok: tuyệt đối không có trong video giao.** Video mẫu tải từ app TikTok có logo nảy góc + outro logo cuối — chỉ để học,
không dùng làm footage. lint chặn footage dính logo, QC chặn video ra có logo (`scripts/tiktok_mark.py`).

Xem `references/qc-checklist.md`. Tóm tắt: `render.py` tự chạy LINT trước khi dựng (chặn lỗi font, dấu, từ cấm,
chưa chỉnh màu, chữ đè/lệch/ra ngoài, review toàn khen…), tự tăng độ đọc cho chữ trên nền sáng, rồi chạy QC
sau khi dựng (chặn màu chưa chỉnh/ám vàng/cháy sáng, chữ lệch tâm, sai định dạng, im tiếng). File lỗi bị đổi tên `_QC_FAILED`.
