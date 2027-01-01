---
name: tiktok-food-review-edit
description: LUÔN dùng skill này cho MỌI yêu cầu edit/dựng/cắt ghép video của sếp (TikTok, Reels, Shorts, video review quán ăn, đồ ăn, nhà hàng, cafe, spa, beauty, F&B cho CY HUB và khách), kể cả khi sếp chỉ nói ngắn 'edit video này', 'dựng video', 'làm video', 'chỉnh video', 'ghép meme', 'chèn chữ', 'chỉnh màu', 'làm hàng loạt video trend'. Phong cách reviewer Sài Gòn (Đi Ăn Thôi, Đi Đi Ngại Chi, diuanhlaca). Có engine render, cắt theo beat, 74 preset chữ tiếng Việt (16 kiểu mau_* chép y mẫu CapCut sếp gửi: bút dạ vàng, giấy xé từng từ, tia truyện tranh, chữ bong bóng; 18 kiểu học từ 1.809 video TikTok Việt) + 17 chuyển động chữ (có hiện từng từ, từng chữ), chống rung, chỉnh màu ngon mắt, SFX đồ ăn + âm cute, thư viện meme, lời văn tự nhiên có chê nhẹ, dựng có cảm xúc (khoảnh khắc chính, nhịp lặng, kể chuyện), và hệ thống tự kiểm lỗi bắt buộc (font, dấu, màu chưa chỉnh, chữ lệch, từ cấm, giọng quảng cáo) trước khi gửi.
---

# TikTok food & spa review edit — engine + kiểm soát chất lượng

> Áp dụng cho MỌI video sếp nhờ edit. Không dựng video theo cách khác (CapCut tay, ffmpeg tự viết, công cụ khác)
> trừ khi sếp yêu cầu rõ. Không gửi video nào chưa qua `render.py` + `QC VERDICT: PASS`.

Mục tiêu: footage thô -> video 1080x1920 như kênh review lớn: hook frame 1, cắt theo beat 1,0–1,4 s,
chữ đẹp bám món/người, màu ngon mắt, SFX + meme đúng chỗ, lời văn tự nhiên như bạn bè kể (có khen có chê),
và **không bao giờ gửi video lỗi**: render.py tự chặn lỗi trước và sau khi dựng.

## Công cụ (`scripts/`, Python 3.9+ và ffmpeg; `pip install pillow numpy librosa fonttools`)
| Lệnh | Việc |
|---|---|
| `setup_fonts.py` | 42 font đủ dấu tiếng Việt đi kèm (food + spa); tải font Trung/Hàn/Nhật cho kicker |
| `analyze_clips.py footage/ --out analysis/` | đọc footage: HDR, tối/sáng, rực/phẳng, mờ, cửa sổ action tốt nhất + contact sheet |
| `render.py plan.json --lint-only` | chỉ chạy cổng kiểm tra trước khi dựng |
| `render.py plan.json --preview` | ảnh tĩnh mọi khoảnh khắc có chữ (đã chỉnh màu) |
| `render.py plan.json` | LINT -> tự sửa độ đọc -> dựng -> QC. Ra `out.mp4` (CRF 21 giao) + `out_master.mp4` (CRF 15). QC FAIL -> `*_QC_FAILED.mp4` |
| `qc.py out.mp4` | QC lại 1 file bất kỳ |
| `tiktok_mark.py file.mp4` | dò logo TikTok / outro TikTok trong footage hoặc thành phẩm (lint + QC tự gọi) |
| `lang_lib.py suggest "quán nướng Hàn"` / `check "맛있다!"` | câu ngoại ngữ đã kiểm nghĩa theo mô hình quán (Hàn, Trung, Nhật, Nga, Thái, Ý, Pháp, Mexico, Âu, Ấn) + kiểm câu tự viết |
| `copy_check.py "câu" ...` / `copy_check.py plan.json` | chấm chữ: giọng AI/văn mẫu, câu rỗng, câu cứng, thiếu giọng nói chuyện (lint tự gọi; dùng cả cho caption đăng bài + kịch bản VO; tu từ: caption-copywriting.md §13) |
| `text_corpus.py style vNN` / `show <vai trò> [từ]` / `near "câu"` / `check plan.json` | **kho 258 câu chữ THẬT chép từ 14 video mẫu sếp gửi**: tra khuôn câu theo vai trò (hook, caption, dish_desc, minus, tip…), so câu mình viết với câu mẫu gần nhất, chấm "giống mẫu" (độ dài, ngắt 2 dòng, nhồi trợ từ, văn sến, thiếu con số). copy_check + lint tự gọi |
| `karaoke.py vo.srt` | phụ đề karaoke theo voice: 2–3 tiếng/lần, chữ đang đọc tô vàng, ngắt đúng cụm nghĩa (không tách "hải sản") |
| `remix.py` (render tự gọi) | biến tấu preset theo từng video: font cùng mood, màu nhấn, kiểu tiêu đề (tô màu/viền/hộp nhãn/hoa-thường/giãn chữ), chuyển động, nghiêng, cỡ, vị trí |
| `batch.py plans/*.json` | làm hàng loạt: kiểm trùng lặp giữa các video, render, bảng bàn giao đánh số |
| `meme_lib.py list / search / add / import-folder / card / sheet` | thư viện meme (24 thẻ tự tạo + meme team sưu tầm) |
| `sfx_lib.py list / search / split / add / preview` | SFX: 11 âm thật đang trend cho đồ ăn (âm mở đầu trend, cắn giòn, nhai, húp mì, hút ống hút, chiên, xé gói snack) + thư viện team + tách SFX từ video sếp gửi |
| `make_foley.py --list` | **33 âm đồ ăn + cute mới** (lẩu sôi, rưới sốt, xèo vỉ, đảo chảo, mở xửng, dao thớt, bẻ càng cua, đập trứng, rót trà, đá vào ly, soda, khui lon, khuấy cà phê, uống ực · chít chít, hộp nhạc, xylophone, bật tim, chuông nhỏ, rung rinh flan, kéo phô mai…), mỗi âm 3 biến thể; render tự chọn theo chữ/món |
| `stabilize.py score clip.mp4` / `folder footage/` | **chống rung chuyên nghiệp**: đo rung (bỏ qua chuyển động của tay/món), clip rung tự chống 2 lượt vidstab (chế độ light/normal/smooth/tripod), không viền đen, cache lại |
| `make_sfx.py` | 23 SFX tự tổng hợp (pop, whoosh, ding, kaching, vine boom, record scratch, kèn buồn, bonk, airhorn, dế…) |

## Quy trình bắt buộc
1. **Brief**: đọc memory khách (địa chỉ, giờ, món, từ cấm). Hỏi gộp 1 lần: thiếu gì + **1 điểm trừ thật của quán**
   (chờ món giờ cao điểm, ship lâu, mưa chỉ ngồi trong…). Không có thì hỏi, không bịa.
2. **Xem footage**: `analyze_clips.py` + `stabilize.py folder footage/` (clip nào rung, chế độ gợi ý; render tự chống rung
   clip rung > 1,2% — `"stabilize": "auto"` mặc định, ép `"tripod"`/`"smooth"`/`false` theo clip), mở từng `*_sheet.jpg`. Ghi: nội dung, khoảnh khắc đắt (rưới, kéo phô mai,
   gắp, cắn, khói), chỗ có chữ/biển/số điện thoại, mặt người.
2a. **Chọn kiểu chữ theo ngành**: ƯU TIÊN SỐ 1 là 16 preset `mau_*` học y chang mẫu chữ sếp gửi (`references/mau-sep.md`): 1 video = 1 preset `mau_*` cho chữ chính (tiêu đề, tên món, note, stamp), sub phụ tự dùng chữ thường trắng viền đen bóng nhẹ (đồng nhất). Sau đó mới tới ưu tiên preset `vn_*` (`references/vn-trend-text.md`). Food tour/top quán → `vn_foodtour`; review quán → `vn_yellow_stack`/`vn_star_caps`/`vn_arc_gradient`; bạn nữ, ăn vặt → `vn_scatter_note`/`vn_pink_bubble`/`vn_sparkle_blue`; vui, hài, nhóm bạn → `vn_tapky`/`vn_glitch`/`vn_chat_card`; series nhiều phần → `vn_series`; vlog → `vn_daily_vlog`. Kiểu cũ (`references/text-styles.md` §5): buffet/giá → `capcut_deal`/`capcut_3d`; review quốc tế → `tiktok_box`; ăn vặt/hẹn hò cute → `capcut_sticker`; vlog/hẹn hò → `tiktok_classic`/`travel_script`; quán đêm → `capcut_neon`; người nói → `bold_caps`. Không dùng mãi một preset cho mọi khách.
2b. **Cảm xúc trước, món sau** (`references/emotion.md`): chọn mạch `"emotion": {"arc": ...}` (am_ap · bat_ngo · hoai_niem · hao_huc · cam_dong), dàn 5 nhịp (lý do, mong đợi, khoảnh khắc, cảm nhận, lắng), đánh dấu 1–2 clip đẹp nhất bằng `"moment": "slow" | "breath" | "react"`, viết đúng 1 câu cảm giác thật lòng ngôi thứ nhất, để im chữ ở khoảnh khắc chính.
3. **Chọn preset + grade** (bảng §Preset). Khách Gen Z, vlog, ASMR, quán sang thì xem `references/trend-2026.md` §5 để chọn preset trend. Làm nhiều video: mỗi video preset khác, footage không lặp, mở/kết khác nhau.
   Xác định mô hình quán -> `lang_lib.py suggest "<mô tả quán>"` chọn 1–2 câu ngoại ngữ (nếu quán nước ngoài).
4. **Viết chữ GIỐNG MẪU THẬT** — đọc `references/text-corpus.md` trước tiên: chọn 1–2 video mẫu gần quán nhất
   (`text_corpus.py style vNN`), viết từng câu theo khuôn câu thật cùng vai trò (`text_corpus.py show dish_desc`…),
   giữ độ dài (~8 chữ, 2 dòng: ý chính / cảm nhận), trợ từ chỉ ở 30–65% câu, 1–2 câu "đắt" cả video, 2–4 con số,
   không dấu chấm cuối câu, emoji 0–3. Câu phẳng có chi tiết ("Không gian sân vườn\nthoáng mát") là ĐÚNG, đừng cố duyên mọi câu.
   Rồi theo `references/caption-copywriting.md`: chọn giọng (`"voice": "reviewer"` người đi ăn kể / `"quan"` quán tự review / `"thuyet_minh"` kể chuyện hậu trường kiểu phim tài liệu §14),
   kể như nhắn cho bạn, mỗi câu 1 chi tiết thật (vị, con số, so sánh, người thật), 1 ý chê nhẹ có mẹo.
   Không văn AI (hành trình, khám phá, hòa quyện, tinh tế, đánh thức vị giác…), không câu rỗng, không từ nối văn viết.
   Chấm bằng `copy_check.py` trước khi dựng; đọc to từng câu, nghe như đọc bản tin là viết lại.
5. **Bố cục chữ** — đọc `references/layout.md`: món ở 2/3 dưới, caption ở 1/3 trên trong khoảng trống trên món, cùng 1 độ cao
   cả video (render tự đo và đặt, `"layout": "auto"`), căn giữa, 2 dòng cân (dòng 2 ≤ dòng 1). Rồi chọn theo 10 bố cục ở `references/style-bible.md` §7 (nhãn món cố định + bình luận đổi; chữ dưới mặt;
   nhãn uốn theo vành bát; nhãn nghiêng theo khay; câu kể chia nhiều cảnh; chia đôi màn hình có dải đen chứa chữ
   `split_band`; bookend mở/kết cùng cảnh bước vào quán; nhãn món 2 tầng `:dot: TÊN :dot:`; chữ gõ từng ký tự `"anim": "type"`;
   câu hỏi lựa chọn A hay B; cảnh hoá đơn; chữ chuyển động nhẹ liên tục `"idle": ["float","breathe"]` + sao nhấp nháy `"decor": "sparkles"`…).
6. **Meme + SFX** theo `references/meme-catalog.md` và `references/sfx-catalog.md` §6–7: tối đa 1 meme/10 s, không ở hook/end card,
   chê nhẹ đi kèm `diem_tru_nho`/`khoan_da`/`freeze_zoom` rất hợp. SFX kiểu dân chuyên: âm chỉ ở khoảnh khắc có nghĩa
   (hook, động tác thật của món, meme, kết), không phải cảnh nào cũng pop; render tự lọc mật độ, xoay biến thể, đổi sang bộ âm cute với preset cute.
7. **plan.json** từ `assets/templates/` (review_bold, vlog_diary_vo, thuyet_minh, cute_hand, cafe_chill, story_dark, spa_soft). Chữ bám cảnh bằng
   `"c3"`/`"c5e"`, clip đo bằng `beats`. Schema: `references/plan-schema.md`.
8. `render.py --preview` -> xem ảnh -> sửa. Rồi `render.py` (tự lint + QC). Sửa hết `[FAIL]`, xử lý `[WARN]`.
9. **Tự nhìn trước khi gửi** (bắt buộc, xem `references/qc-checklist.md`): mở `*_text_check.jpg` và `*_qc_sheet.jpg`,
   đọc lại toàn bộ chữ như người xem. Chỉ gửi khi `QC VERDICT: PASS`.
10. **Bàn giao**: đánh số video; gửi file trong chat (Drive connector giới hạn ~3 MB/lần); kèm caption đăng bài + 3–5 hashtag
    + giây làm cover + WARN còn lại + giả định cần duyệt. Giữ `*_master.mp4`.

## Kiểm soát tự động (không tắt khi chưa được sếp cho phép)
- **LINT trước dựng — chặn**: lỗi phông (emoji/ký tự font không có -> ô vuông, font chưa cài, font mặc định hệ thống),
  chưa chỉnh màu, từ cấm/số điện thoại/claim spa, giọng quảng cáo, review toàn khen, chữ đè chữ/meme đè chữ, chữ ngoài
  vùng an toàn, caption > 2 dòng, chữ hiện quá ngắn, không hook 0,3 s, thiếu end card, file thiếu.
- **Tự sửa khi dựng**: căn giữa theo nét chữ thật, cân dòng, thu tiêu đề cho vừa 1 dòng, tăng bóng/nền mờ khi nền sáng
  (đo trên khung đã chỉnh màu), chuẩn hoá dấu NFC, tone-map HDR, -14 LUFS.
- **QC sau dựng — chặn**: sai định dạng, im tiếng, màu chưa thật sự được chỉnh (so với footage gốc), ám vàng/cam
  (vùng trắng lệch R-B > 38; mẫu viral 10–27), cháy sáng > 4%, chữ lệch tâm > 6 px, chữ ngoài vùng an toàn, không hook.
- `--force` chỉ dùng khi sếp nói rõ chấp nhận lỗi cụ thể.

## Preset (`style`) — chữ
Food (học từ video mẫu + preset cũ của CY HUB): `A_condensed` (Xiao Ge) · `B_script` (Moggumeong) · `C_cute_arc` (Tròn Kitchen) ·
`D_vibe_hand` (Tiệm Nướng) · `E_bold_geo` (Butoomac) · `F_serif` (Thất Lý Tương) · `G_trend_city` ("X in my city") ·
`H_kol_fast` (KOL nhanh) · `I_doodle` · `review_bold` · `brand_script` · `cute_hand` · `vlog_diary` (diuanhlaca) ·
`pastel_pop` · `street_night` · `cafe_chill` (cafe chay/healthy/hẹn hò — Đi Ăn Thôi Zeroism) · `korean_pop` (quán Hàn/chủ nước ngoài: logo chữ Hàn trong oval vẽ tay, tên quán chữ tròn dày vàng kem, dòng 2 có sao trong lòng chữ — dùng role `title2`) · `story_dark` (@utcungdidau: hook câu hỏi lựa chọn có chữ gõ từng ký tự, caption nhỏ, nhận xét thật, màu cine_dark) ·
`bbq_night` (quán nướng đêm: tên quán vàng viền nâu uốn cong, end card từng dòng trên hộp đen) · `brand_bold` (nhà hàng sang: hàng ngang [:pin: Quận 2] [Korean BBQ] [감동] + tên quán chữ siêu đậm trắng + 2 dòng chữ hoa hẹp) · `korean_yellow` (khối chữ ở 1/3 dưới đè vỉ nướng: tên Hàn chữ khối vàng rất to + tên Latin vàng + 2 dòng mô tả trắng) · `sparkle_float` (Đi Ăn Thôi: chữ Hàn viết tay ~ ~, QUÁN NƯỚNG HÀN trắng có sao viền nhấp nháy, cả khối lơ lửng/thở nhẹ) · `date_night` (hẹn hò quán nướng: kicker viết tay nghiêng đung đưa `"idle": ["swing"]` + tiêu đề trắng siêu đậm + 2 dòng mô tả; end card tên quán + địa chỉ ở trên) · `question_hook` (hook câu hỏi theo địa điểm: kaomoji ฅ^•ﻌ•^ฅ + "SÀI GÒN" chữ tròn dày kem + "Quán ăn healthy ở đâu ngon ?").
**MẪU CHỮ SẾP GỬI (mau_*) — dùng trước tiên** (chi tiết, lúc nào dùng: `references/mau-sep.md`): `mau_ech_burst` · `mau_paper_sticker` · `mau_marker` · `mau_red_glow` · `mau_red_pop` · `mau_type_cream` · `mau_chef_3d` · `mau_new_story` · `mau_thank_you` · `mau_ransom` · `mau_kraft_hand` · `mau_chill_label` · `mau_kraft_serif` · `mau_carry_on` · `mau_spoke` · `mau_thanks_pink`. Không trộn 2 preset mau_* trong 1 video (trừ end card có thể dùng `mau_thank_you`/`mau_thanks_pink`).

**TikTok VIỆT 2026: ưu tiên dùng** (học từ 1.809 video food review, tạp kỹ, vlog Việt; chi tiết `references/vn-trend-text.md`):
- **Food review:**
  - `vn_foodtour`: nhãn trắng nghiêng "24H FOOD TOUR" + TÊN TỈNH to, kiểu ninhtito;
  - `vn_yellow_stack`: dòng nhỏ / TÊN QUÁN VÀNG / dòng phụ, phổ biến nhất;
  - `vn_arc_gradient`: chữ uốn vòng cung cam vàng;
  - `vn_pink_bubble`: viền hồng dày;
  - `vn_sparkle_blue`: viền xanh + ★, giá to;
  - `vn_star_caps`: ★★★ + TÊN MÓN;
  - `vn_scatter_note`: chữ viết tay rải lệch kiểu diuanhlaca;
  - `vn_serif_date`: hẹn hò, quán decor;
  - `vn_meme_serif`: "CHÚNG TÔI SẼ ĂN VÀ ĐÁNH GIÁ";
  - `vn_typewriter`: POV gõ chữ;
  - `vn_cinema_sub`: dải đen chữ vàng;
  - `vn_lime_hype`: sự kiện, giá sốc.
- **Tạp kỹ / vui:**
  - `vn_tapky`: thẻ kem viền cam kiểu 2 Ngày 1 Đêm + phụ đề tròn viền tím;
  - `vn_series`: thẻ kính lúp "PHẦN 3";
  - `vn_chat_card`: cửa sổ chat;
  - `vn_glitch`: plot twist.
- **Vlog:** `vn_daily_vlog`, `vn_script_wish`.
- **Nhịp cắt đo được:** food review ~1,2–1,5 s/cảnh; tạp kỹ ~4 s; vlog đời thường 5 s trở lên.

**CapCut + TikTok 2026** (đo 1.919 ảnh bìa video trend + mẫu CapCut sếp gửi, chi tiết `references/text-styles.md`): `capcut_deal` (chữ béo đỏ chấm bi viền trắng/đỏ đậm, viết tay nghiêng, dải giấy có ghim: buffet, combo, giá) · `capcut_3d` (vàng kim nổi khối: khai trương, giá sốc) · `capcut_sticker` (chữ tròn màu kẹo viền trắng cắt dán: ăn vặt, trà sữa, hẹn hò cute) · `capcut_neon` (neon phát sáng: quán đêm, date night) · `tiktok_box` (chữ đen hộp trắng theo dòng + kicker :pin: ĐỊA ĐIỂM: kiểu phổ biến nhất trang Khám phá) · `tiktok_classic` (trắng chữ thường nhỏ: vlog, hẹn hò) · `bold_caps` (chữ hoa đứng siêu đậm từ khoá vàng: người nói vào camera) · `travel_script` (chữ hoa nhỏ giãn + tên script to: vlog du lịch, cafe, hẹn hò).
Hiệu ứng chữ (`fill` chấm bi/chuyển màu/vàng kim · `strokes` viền nhiều lớp · `extrude` 3D · `glow` neon · `paper` giấy xé · `line_bg` hộp theo dòng) và 15 chuyển động (`stamp` `bounce` `zoom_in` `slide_left/right` `rise` `wipe` `shake` `flicker` `spin_in` `type`…, idle `pulse` `jiggle`). **Mặc định engine xoay vòng chuyển động theo từng chữ** để video không "một màu". Hook food: 3 chữ, ở 1/5 trên (y≈0,20); vlog/hẹn hò: chữ thường 4–5 chữ.
**Trend Gen Z / vlog 2026** (đo từ 2.729 video trend + xem 91 video đồ ăn/vlog hot, chi tiết `references/trend-2026.md`): `genz_box` (hook chữ trắng trong hộp đỏ bo góc, nhãn món hộp trắng, phụ đề nhỏ 1/4 dưới) · `genz_minimal` (1 nhãn chữ thường siêu nhỏ giữa khung, ASMR/cozy) · `aesthetic_serif` (serif nghiêng sang, nhãn giá "Món: 45k" mỗi cảnh) · `rank_mukbang` (tiêu đề tròn đậm, từ nhấn vàng, chấm điểm 7/10 theo series).
Phụ đề theo giọng: `"karaoke": {"mode": "karaoke" | "word_pop" | "genz_lower"}` (thuyết minh 2–3 chữ tô vàng / 1 từ IN HOA bật nảy / cụm chữ thường nhỏ kiểu vlog).
Spa: `spa_luxe` · `spa_soft` · `spa_clean` · `spa_vintage` (chi tiết `references/spa.md`).
Mỗi preset có role: kicker, title, subtitle, caption, dish, dish_desc, minus, note, end_title, end_line, watermark,
bubble (chat POV), label, pov, stamp, meme_top, meme_bottom. Markup: `{keyword}` tô màu · `\n` · `:pin: :clock: :star: :heart: :spark:`.
Trang trí dễ thương: 54 kaomoji/ký hiệu đã kiểm font (mèo ฅ^•ﻌ•^ฅ, gấu ʕ•ᴥ•ʔ, thỏ ૮ ˶ᵔ ᵕ ᵔ˶ ა, ngon (っ˘ڡ˘ς), ✧˖° ♡ ★…),
gõ thẳng hoặc mã `:k_ngon:` — xem `references/cute-chars.md`. KHÔNG dùng emoji màu trong chữ (font không vẽ được -> lint chặn); dùng icon `:pin:` v.v. Kaomoji và ký tự ✧ ♡ ★ thì dùng được
(engine tự lấy font phụ cho từng ký tự).

## Grade — màu
Food: `appetite_warm` (mặc định) · `red_spicy` · `night_glow` · `bright_cafe` · `moody_film` · `fresh_clean` · `cine_dark` (tối điện ảnh, vùng sáng nén).
Spa: `spa_soft` · `spa_clean` · `spa_candle`. `grade_strength` 0.6–0.85 thường dùng; footage rực -> 0.4–0.5.
Màu ngon nhưng KHÔNG ngả vàng; da người tự nhiên.

## Luật cứng CY HUB (lint thực thi)
- **Chữ trên video phải GIỐNG CHỮ TRONG VIDEO MẪU SẾP GỬI** (`references/text-corpus.md`, kho `assets/text_corpus.json`):
  viết theo khuôn câu thật cùng vai trò, không viết theo cảm hứng. Văn cảm xúc sến (chữa lành, thanh xuân, tâm hồn,
  tan chảy, ấm lòng…) ≥2 cụm -> FAIL; câu quá 16 chữ, 1 dòng quá 11 chữ, >75% câu có trợ từ, cả video không con số,
  chép gần nguyên câu mẫu -> WARN. Áp dụng cả lời quán tự review (đổi ngôi) và spa (giọng v11/v12).
- **Lời voice / kịch bản phải CUỐN theo `references/voice-script-writing.md`** (học từ kịch bản mì hải sản Busan), áp dụng cho
  mọi video có voice, mọi giọng (reviewer, quán, thuyết minh): không khen mà cho thấy; mở bằng nghịch lý có số thật;
  có chuẩn thông thường để tương phản; mỗi đoạn một vòng tò mò (mở -> "chẳng trách" -> "nhưng điểm đặc biệt không chỉ…");
  dạy người xem 1 điều ("Muốn… trước hết phải…", "tưởng chừng… thực ra…"); động từ chính xác + 1 so sánh đời thường;
  nhịp dài-dài-ngắn; nối cảnh không chỗ thoát. Chấm `copy_check.py --cuon -f kichban.txt` trước khi thu VieNeu
  (≥8/12 cho 60 s, ≥5/12 cho 30 s). Số liệu phải thật, không bịa.
- **Chữ phải như người thật nói** (reviewer hoặc chính quán kể), lôi cuốn bằng chi tiết thật chứ không bằng tính từ.
  Văn AI/văn mẫu ≥2 cụm -> FAIL; câu rỗng, câu cứng, cả video không có câu giọng nói chuyện -> WARN (sửa trước khi giao).
  Áp dụng cả caption đăng bài (`"post_caption"` trong plan) và kịch bản voice-over.
- **Mỗi video phải KHÁC mẫu, không video nào giống hệt video nào.** Preset/template chỉ là điểm xuất phát:
  - engine tự biến tấu (`"variant": "auto"` mặc định): mỗi video ≥3 thay đổi nhìn thấy được (font, màu nhấn, kiểu tiêu đề,
    chuyển động, nghiêng) + cỡ/vị trí; biến thể nào làm chữ đè/ra ngoài thì tự thử biến thể khác. Chỉ tắt (`"variant": false`)
    khi khách bắt theo brand guide 1:1.
  - tự mình cũng đổi: kiểu hook (câu hỏi / POV / con số / phản ứng), thứ tự phần, bố cục chữ (style-bible §7), meme, SFX.
  - lint chặn chép nguyên câu của template; batch chặn 2 video cùng preset + cùng biến thể, cùng cảnh mở/kết, cùng đoạn footage.
- **Ngoại ngữ theo mô hình quán** (`references/multilang.md`): quán Hàn chen tiếng Hàn, lẩu Tứ Xuyên/dimsum tiếng Trung,
  sushi/ramen tiếng Nhật, nhà hàng Nga tiếng Nga, lẩu Thái tiếng Thái, pizza/pasta tiếng Ý, tiệm bánh tiếng Pháp… Quán Việt thì không cần.
  1–2 câu điểm nhấn/video (role `accent`, kicker, nhãn món, end card), luôn có nghĩa tiếng Việt cùng lúc, lấy từ
  `lang_lib.py suggest` (câu đã kiểm nghĩa). Đặt `"cuisine": "korean"` trong plan để lint bắt sai ngôn ngữ.
  Chữ nước ngoài tự dùng font hiển thị hợp mood (Hàn: Black Han Sans/Jua/Gaegu; Trung: ZCOOL KuaiLe/Ma Shan Zheng;
  Nhật: Dela Gothic/Yusei Magic; Nga: Russo One/Neucha/Lobster; Thái: Itim/Sriracha). Không rượu/bia ở mọi ngôn ngữ.
- **Chữ trắng / chữ sáng LUÔN có bóng đen phía sau** để nổi trên video: engine tự thêm quầng tối mềm + bóng đậm sát chữ
  (+ viền tối mảnh cho font mảnh), bất kể preset ghi gì. Chỉ bỏ khi chữ nằm trên hộp/pill nền tối riêng. Không được tắt (`no_shadow` -> lint chặn).
- **KHÔNG BAO GIỜ để dính logo TikTok** (logo nảy ở góc + @username, outro màn đen logo cuối video) trong video giao.
  Video tải từ app TikTok chỉ để học phong cách, không làm footage. Footage có logo: lấy bản không watermark,
  hoặc `blur` đúng vùng logo, cắt outro. lint chặn footage dính logo; QC chặn video ra có logo (`tiktok_mark.py`).
- Không đè chữ lên chữ có sẵn trong footage (biển, caption KOL, bảng rá) — kiểm bằng `--preview`.
- Làm mờ số điện thoại trên biển (`"blur": [[x,y,w,h]]`); không hotline; không "đặt bàn" (-> giữ chỗ).
- "rá" không "giá", "me nu", "dép lào" (không Zalo); không "rượu", "soju", "giải phẫu"; không ghi rá khi chưa có rá hiện tại.
- Làm mờ nhẹ mặt KHÁCH (nhân viên/KOL giữ rõ).
- File giao KHÔNG có nhạc nền (sếp gắn sound trong TikTok): `"music": {"src": ..., "mix": false}` chỉ để dò beat.
- Video food: LUÔN mở đầu bằng âm trend `"intro_sfx": "intro_trend"` (tự kèm `intro_pop` ở lần cắt đầu). Gắn âm ăn uống thật
  theo cảnh bằng `food_sfx` (cắn/nhai/húp/hút/chiên/xé gói) khớp đúng frame (`references/sfx-catalog.md`).
- Sếp gửi video tổng hợp âm thanh mới -> `sfx_lib.py split` + `add` để lưu vào thư viện (sfx-catalog.md §4).
- SFX mặc định `"auto_sfx": "cyhub"`: pop mỗi caption, swish đổi phần, whoosh+boom title, pop/boing sticker, kaching "bình dân", ding end card.
  Spa dùng `"light"`.
- Push-in 1.00 -> 1.045 mỗi cảnh; cắt thẳng; không zoom-blur/flash/sparkle trừ khi sếp yêu cầu.
- Render CRF 15, giao CRF 21 veryfast, không nén thêm.
- Voice-over: kịch bản trước (Gen Z, trải nghiệm thật, số đọc thành chữ, "anh chị"), sếp thu bằng VieNeu/VoiceStudio
  (skill `voice-work-vieneu-voicestudio`). Nhiều kịch bản trong 1 file: tách ở khoảng lặng ~1 s; căn cảnh theo tỉ lệ chữ.

## Cấu trúc video (30–45 s; spa/voice 40–90 s)
`0–3 s HOOK` món ngon nhất/đông nhất + khối tiêu đề -> `VIBE` 2–3 cảnh -> `MÓN` toàn cảnh -> cận -> action -> cắn/reaction
(money shot 3–4 beat hoặc slow 0.6–0.7x, có thể `dramatic_zoom`) -> `CHÊ NHẸ` ở 55–80% thời lượng, kèm mẹo
-> `CTA mềm` -> `END` tên + :pin: + :clock: trên mặt tiền (không che biển).

## Cấm (nhìn là thấy nghiệp dư / giả)
Mở bằng mặt tiền/logo/"Hello mọi người" · chữ trắng không bóng trên nền sáng · font mặc định · emoji trong chữ ·
câu sáo rỗng kiểu quảng cáo · khen tuyệt đối không có ý chê nào · bịa điểm trừ · meme dồn dập · meme ở hook ·
chuyển cảnh xoay/lật · màu cam lè, da đỏ, phô mai cháy sáng · chữ dưới y 1450 hoặc sát cột nút phải · tự convert HDR trước.

## Tài liệu
`references/text-corpus.md` (CHỮ THẬT 14 video mẫu + khuôn câu — đọc trước khi viết) · `references/layout.md` (bố cục cân đối đo từ video top) · `references/trend-2026.md` (trend Gen Z/vlog/food 2026: 6 kiểu chữ, format, nhịp, âm thanh) · `references/mau-sep.md` (**16 mẫu chữ sếp gửi — chép y chang**) · `references/vn-trend-text.md` (**chữ + nhịp dựng TikTok Việt**: food review, tạp kỹ, vlog) · `references/text-styles.md` (**kiểu chữ/hiệu ứng/chuyển động CapCut + TikTok**, chọn theo ngành) · `references/emotion.md` (**cảm xúc**: kể chuyện 5 nhịp, khoảnh khắc chính, nhịp lặng, viết chữ thật lòng) · `references/style-bible.md` (10 video mẫu + 10 bố cục chữ–món–người) · `references/caption-copywriting.md` ·
`references/voice-script-writing.md` · `references/qc-checklist.md` · `references/multilang.md` · `references/cute-chars.md` · `references/sfx-catalog.md` · `references/meme-catalog.md` · `references/spa.md` · `references/plan-schema.md`.

- Emoji màu (😋✨📍…) tự được đổi sang kaomoji/biểu tượng vẽ để không lỗi ô vuông.
