# Trend edit TikTok 2026: Gen Z, vlog, food (đo từ video hot thật)

**Nguồn (12/2026):**
- Số liệu của **2.729 video trend không trùng**, lấy từ bộ dữ liệu công khai trên Hugging Face. 1.285 video đăng năm 2026, 561 video về đồ ăn hoặc vlog. Có lượt xem, thích, lưu, hashtag, chữ sticker, hiệu ứng, âm thanh, công cụ dùng khi edit.
- **91 video đồ ăn/vlog/khám phá có lượt xem cao nhất** được xem trực tuyến từng khung: 36 đồ ăn, 17 vlog, 38 video trang Khám phá. Video không được lưu lại.
- Dữ liệu nghiêng về Mỹ/toàn cầu. Review quán Việt vẫn lấy 14 video mẫu của sếp làm gốc (`text-corpus.md`, `style-bible.md`). File này bổ sung **kiểu Gen Z / vlog / trend quốc tế**.

## 1. Con số chốt

| Chỉ số | Đồ ăn | Vlog | Ghi chú |
|---|---|---|---|
| Độ dài (trung vị) | **61 s** (39–79) | **39 s** (22–69) | trang Khám phá: 17 s |
| Cảnh trung bình | **3,4 s** | **2,7 s** | review VN nhanh hơn: 1,0–1,4 s |
| Cắt cảnh đầu tiên | **2,4 s** | 3,0 s | hook phải "ăn" trong 2–3 s |
| Có chữ ở giây 0 | **92%** | 94% | không có hook chữ = mất người xem |
| Âm gốc (giọng, ASMR) thay vì nhạc | 66% (video 2025–26) | | tiếng món thật là "nhạc" |
| Phụ đề tự động / chữ trên màn hình | 70% / 57% | | video có chữ được **lưu nhiều hơn 32%** (3,55 so với 2,68 lượt lưu / 1.000 view) |
| Tiếng "hit" (SFX, xung âm) | ~0,6 lần/s | ~0,5 lần/s | **thưa**, không chèn âm ở mọi cảnh |
| Độ động âm thanh | ~19 dB | ~17 dB | giữ tiếng món to–nhỏ tự nhiên, không nén bẹp |

Engagement theo độ dài, với video đồ ăn/vlog 2025–26: **30–45 s cao nhất** (5,9%), 45–60 s thấp nhất (3,9%).
- Review quán: giữ 30–45 s.
- Hướng dẫn nấu, vlog: cho phép 60–90 s, miễn có chuyện kể.

## 2. 6 kiểu chữ đang hot (đếm trên 53 video đồ ăn/vlog)

| # | Kiểu | Trông như | Preset |
|---|---|---|---|
| 1 | **Hook trong hộp đỏ bo góc** | chữ trắng đậm trong hộp đỏ TikTok + emoji, ở 1/3 trên: "Come cook dinner with a Heart Surgeon 🫀", "8 WEEKS IN A CAST" | `genz_box` |
| 2 | **Hộp trắng chữ đen** | "How to order Kopi in Singapore 🇸🇬", "Germans paying at an American restaurant 🇩🇪"; nhãn món cũng dùng hộp trắng | `genz_box` (kicker/dish) |
| 3 | **Chữ trắng đậm có bóng** | câu hook kể chuyện ở 1/3 trên: "When your girl turns you from…", "GRWM for a first date in NYC!!" | `review_bold`, `question_hook` |
| 4 | **Nhãn siêu nhỏ chữ thường** | 1–3 chữ giữa khung, cả video chỉ có vậy: "crispy beef tacos 🌮✨" (185 triệu view), "rainy days", "night out outfit idea" | `genz_minimal` |
| 5 | **Serif nghiêng thanh lịch** | "What I spend in a day as a…", "Day in My Life / As a Millionaire", "the world's best mac and cheese" | `aesthetic_serif` |
| 6 | **Tiêu đề tròn đậm + từ nhấn vàng ✨** | "6 Crispy Krispy Kreme's ✨6 Ways✨ (Part 2)", "UNBOXING LUKCHUP" | `rank_mukbang` |

Kèm theo gần như mọi kiểu là **phụ đề câu ngắn chữ thường** ở 1/4 dưới:
- nhỏ, trắng, bóng mờ, không viền dày, 3–6 chữ mỗi lần, emoji ở cuối câu ("& I'm on my way! ✈️");
- trong skill: `"karaoke": {"mode": "genz_lower"}` (y 0,72, không vượt mốc y 1450).

Video hướng dẫn nấu có giọng đọc hay dùng **1 từ mỗi lần, IN HOA, vàng, bật nảy** ("STICKY · SUN-DRIED · SEASONED · DIJON"): `"karaoke": {"mode": "word_pop"}`.

## 3. Định dạng (format) đang chạy tốt, áp dụng cho F&B / spa Việt

1. **"Một ngày ăn/tiêu bao nhiêu"**: mỗi cảnh 1 nhãn giá nhỏ: "Bánh mì: 25k", "Cà phê muối: 35k", cuối video ghi tổng. Preset `aesthetic_serif`, role `dish` làm nhãn giá.
2. **Series chấm điểm**: "6 cách ăn bánh tráng ✨Part 2✨", mỗi món kết bằng điểm `stamp` "7/10". Preset `rank_mukbang`.
3. **"Cách gọi món ở…"**: hook hộp trắng, tên món hộp vàng/đen ngay cạnh món, đánh dấu ✅ / ❌, có thể kèm phụ đề song ngữ nhỏ (tên gốc + nghĩa). Preset `genz_box`.
4. **Tối giản ASMR**: không giọng, không nhạc, chỉ tiếng món + 1 nhãn nhỏ. Quay cận tay, từ trên xuống, ánh sáng đẹp. Preset `genz_minimal`, `auto_food_sfx` để tự gắn foley.
5. **Người nói thẳng vào camera** (talking head) + hook hộp đỏ ở trên đầu + phụ đề dưới. Đây là dạng phổ biến nhất của video "mẹo", "chuyên gia nói". Hợp với spa (bác sĩ, KTV nói).
6. **Chồng khung mặt phản ứng (PiP)**: ô mặt nhỏ ở góc hoặc giữa trên, phản ứng với cảnh chính (Kopi Singapore). Dùng `layout` chia khung hoặc `meme` video nhỏ.
7. **POV / "wait for it…" / "Part 4"**: ít khi đứng một mình. "Part N" giúp giữ người xem theo series.

## 4. Âm thanh

- **Âm gốc thắng nhạc**: 66% video đồ ăn/vlog 2025–26 dùng giọng thật hoặc ASMR. Luật CY HUB không chèn nhạc nền khi xuất cũng hợp trend.
- SFX **thưa và đúng khoảnh khắc**, khoảng 0,5–0,7 tiếng/s, tính cả tiếng món. `pro_sfx` trong render đã giới hạn đúng mức này.
- Âm hay gặp:
  - tiếng gõ bàn phím khi chữ hiện kiểu gõ (`"anim": "type"` + âm `tick`);
  - "ding" khi lộ giá hoặc điểm;
  - pop nhẹ khi nhãn món bật ra;
  - whoosh ở cảnh chuyển đầu.
- Giữ độ động: tiếng cắn giòn, tiếng rót phải nổi rõ trên giọng. Không nén bẹp.

## 5. Ứng dụng nhanh

| Khách / nội dung | Gợi ý |
|---|---|
| Quán ăn Gen Z, trà sữa, ăn vặt | `genz_box` + `karaoke.mode = genz_lower`, 30–45 s, hook hộp đỏ có emoji |
| Món đẹp, ASMR, bếp mở | `genz_minimal`, không giọng, foley tự gắn |
| Quán sang, cafe concept, spa cao cấp | `aesthetic_serif`, nhãn giá nhỏ, grade ấm dịu |
| Nhiều món, combo, buffet | `rank_mukbang`, chấm điểm từng món, "Part 1/2" |
| Chủ quán hoặc bác sĩ spa nói | `genz_box` + `word_pop` hoặc `genz_lower` |

**Emoji:** video trend dùng emoji màu. Trong skill, emoji màu không vẽ được bằng font: engine tự đổi sang ký hiệu vẽ, hoặc gõ thẳng `:spark:` `:heart:` `:pin:` `:star:`, ✧ ♡ ★, kaomoji (`cute-chars.md`). Cờ quốc gia thì thay bằng chữ, ví dụ "(Hàn)".

Mọi luật CY HUB vẫn giữ nguyên:
- không logo TikTok;
- chữ trắng luôn có bóng tối;
- không chữ dưới y 1450;
- có 1 điểm trừ thật;
- không nhạc nền khi xuất;
- dùng các từ đã quy định thay cho từ cấm.

QC với preset trend chấp nhận cảnh 1,2–4,2 s, vì đo thực tế là 2,7–3,4 s.
