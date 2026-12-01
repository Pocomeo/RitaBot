---
name: tiktok-food-review-edit
description: Edit/dựng video TikTok, Reels, Shorts review quán ăn, đồ ăn, nhà hàng, cafe, F&B chuẩn trend cho CY HUB và khách (phong cách reviewer Sài Gòn - Đi Ăn Thôi, Đi Đi Ngại Chi, diuanhlaca). Dùng khi sếp nói edit video, dựng video, cắt ghép, làm video TikTok, review quán, video món ăn, chèn chữ, chèn SFX, chỉnh màu đồ ăn, làm video viral/xu hướng, hoặc gửi footage/ảnh thô cần thành phẩm 9:16. Có engine render: cắt theo beat, 15 preset chữ tiếng Việt, chỉnh màu ngon mắt, SFX, lưới 2x2, làm mờ số điện thoại, tự QC.
---

# TikTok food-review edit — bản nâng cấp (engine + style bible)

Mục tiêu: footage thô của quán -> video 1080x1920 nhìn như của các kênh review food lớn:
hook ở frame 1, cắt theo beat ~1,0–1,4 s/cảnh, chữ đẹp đặt đúng chỗ, màu ấm ngon mắt, âm thanh có lớp.
Mọi con số ở đây đo từ video mẫu thật (`references/style-bible.md`). Có số thì không đoán.

## Bộ công cụ (`scripts/`, chạy bằng Python 3.9+ và ffmpeg)

| Lệnh | Việc |
|---|---|
| `setup_fonts.py` | 24 font có dấu tiếng Việt đi kèm; tải thêm font Trung/Hàn/Nhật cho dòng kicker |
| `analyze_clips.py <thư mục> --out analysis/` | Đọc footage: HDR, tối/sáng, rực/phẳng, nét/mờ, không phải 9:16, cửa sổ "action" tốt nhất + contact sheet có timestamp |
| `render.py plan.json --preview` | Ảnh tĩnh ở mọi khoảnh khắc có chữ (vài giây). LUÔN chạy trước |
| `render.py plan.json --draft` | Render nhanh để xem timing |
| `render.py plan.json` | Bản cuối: master CRF 15 (`*_master.mp4`) + bản giao CRF 21 veryfast |
| `render.py plan.json --no-music` | Bản không nhạc (vẫn cắt theo beat) |
| `qc.py out.mp4` | Định dạng, loudness, nhịp cắt, hook, thời gian đọc chữ, vùng an toàn + contact sheet |
| `make_sfx.py` | Bộ SFX tự tổng hợp, không bản quyền: whoosh, swoosh_s, pop, boing, ding, kaching, sparkle, boom, riser, click, tick, sizzle |

Cài: `pip install pillow numpy librosa` (librosa để dò beat; thiếu thì ghi `music.bpm`).
Plan: `references/plan-schema.md`. Template: `assets/templates/`. Preset chữ: `assets/styles.json`.

## 1. Trước khi dựng
- Đọc file memory của khách (địa chỉ, giờ, món, từ cấm, thông tin chủ quán). Thiếu thì hỏi gộp 1 lần;
  thông tin nào tự giả định thì ghi rõ khi bàn giao.
- `analyze_clips.py` rồi MỞ từng `*_sheet.jpg`. Ghi cho mỗi clip: nội dung, khoảng thời gian dùng được,
  chỗ có chữ/biển hiệu/số điện thoại sẵn trong hình, chỗ có mặt người.
- Khoảnh khắc đắt giá cần tìm: rưới sốt, kéo phô mai, gắp đũa nhấc sợi mì, chấm sốt, cắn, khói nướng, xèo xèo, khò lửa.
  Dùng `best_windows` làm gợi ý điểm `in`. Clip `SOFT/BLURRY` chỉ dùng ≤ 0,8 s hoặc bỏ.
- Chọn MỘT preset cho mỗi video. Làm nhiều video một lúc: mỗi video một preset khác nhau, chia footage đều,
  không lặp lại cùng 1–3 clip giữa các video, cảnh mở và cảnh kết phải khác nhau.

## 2. Preset (chữ + màu + nhịp)
Tất cả preset: cắt thẳng, push-in chậm 1.00 -> 1.045 mỗi cảnh (mặc định của render.py), không zoom-blur,
không sparkle/particle (chỉ bật khi sếp yêu cầu), chữ căn giữa trong vùng an toàn y 280–1450, x 80–1000.

| Preset (`style`) | Tiêu đề | Caption | `grade` gợi ý | Nhịp |
|---|---|---|---|---|
| `A_condensed` (Xiao Ge) | dòng nhỏ tiếng nước ngoài + TÊN Anton 150 trắng + 2 sub Nunito 700 44 | Nunito 800 46 trắng, bóng mềm, y≈300, fade | appetite_warm | 1,2–1,4 s |
| `B_script` (Moggumeong) | pill địa điểm có :pin: + tên Great Vibes 170 + sub Itim 46 + watermark script góc phải | Itim 50 trắng, y≈330 | moody_film | 1,3–1,4 s |
| `C_cute_arc` (Tròn Kitchen) | tên Mali vàng (255,214,80) uốn cong + sub Mali viền tối | Mali 42 trắng viền 3 px; tên món uốn cong ngay trên món | bright_cafe | 1,4–1,5 s |
| `D_vibe_hand` (Tiệm Nướng) | dòng nhỏ cam + headline Mali trắng 2 dòng, không logo to | Mali 44 viền; tên món viết cạnh món, xoay nhẹ | appetite_warm | 1,3–1,5 s |
| `E_bold_geo` (Butoomac) | dòng trên HOA giãn chữ + TÊN Nunito 800 130 + sub | Nunito 800 44 trắng, y≈330 | moody_film | 1,3–1,6 s |
| `F_serif` (Thất Lý Tương) | TÊN Playfair Display 800 ~116 trên mặt tiền + sub Nunito | Nunito 800 44 trắng | appetite_warm | 1,4 s |
| `G_trend_city` ("X in my city") | sticker Baloo 800 vàng viền đen "DINNER in my city" + "ăn theo trend"; màn hình tìm kiếm TikTok giả + lưới 2x2 ảnh thật | nhãn địa điểm vàng + trắng có viền, y≈300 | appetite_warm | 1,1–1,4 s |
| `H_kol_fast` (KOL review nhanh) | heading Oswald vàng giữa màn hình + sub trắng | Nunito 42 trắng thấp-giữa (y≈1150), 1 câu chốt viết HOA | none / appetite_warm 0.5 | 0,9–1,0 s |
| `I_doodle` (Cy Hub) | tiêu đề Paytone uốn cong | dòng 1 vàng pastel (bọc `{}`) + dòng 2 trắng; doodle vẽ tay làm `image` overlay | bright_cafe | cảnh 3 s |
| `review_bold` | kicker + TÊN Oswald 700 132 + sub Quicksand | Baloo 2 700 50, keyword vàng, y≈0.30 | appetite_warm | 1,1–1,3 s |
| `brand_script` | kicker Hàn xoay -6° + chữ cái đầu script + Be Vietnam Pro Black | Be Vietnam Pro Bold 46 | moody_film | 1,2 s |
| `cute_hand` | Lobster vàng uốn cong | Mali, dòng 2 vàng, chữ nảy nhẹ | red_spicy | 1,0–1,3 s |
| `vlog_diary` (diuanhlaca) | Pangolin mảnh + 2 tag nhỏ bạc hà | tên món Pangolin + mô tả Be Vietnam Pro nhỏ giữa khung (y≈0.6) | appetite_warm 0.8 | 1,0 s |
| `pastel_pop` (pizza & pasta) | Nunito Italic 900 xanh ngọc + địa điểm vàng | italic trắng nhỏ, keyword vàng | bright_cafe | 1,1 s |
| `street_night` (quán ốc) | Be Vietnam Pro Black HOA | ExtraBold 50 thấp-giữa | night_glow | 1,2 s |

Màu (`grade`): `appetite_warm` mặc định · `red_spicy` lẩu/cay/tôm hùm đất · `night_glow` đêm/nướng/neon ·
`bright_cafe` cafe/bánh · `moody_film` decor cổ/sang · `fresh_clean` sushi/salad/matcha · `none`.
Chỉ chỉnh màu nhẹ: đồ ăn ngon mắt nhưng KHÔNG ngả vàng. Mặc định nên `grade_strength` 0.6–0.8;
footage cờ VIVID -> 0.4–0.5; da người trong reaction phải tự nhiên.

Thiết bị "lạ mắt" có sẵn: lưới 2x2 4 clip cùng chạy (`"layout": "grid4"`, gutter trắng 6 px),
chia trái/phải "team A vs team B" (`split_lr`) hoặc trên/dưới (`split_tb`), bong bóng chat POV mở đầu
(role `bubble`), nhãn/sticker (`label`, hoặc PNG bất kỳ qua `image`: tier list, checklist có dấu tick,
đồng hồ bấm giờ, màn hình tìm kiếm TikTok giả, "đoán món" zoom-reveal). Tự vẽ PNG bằng Pillow khi cần.

## 3. Cấu trúc (30–45 s; 40–90 s khi có voice)
```
0–3 s     HOOK    title block trên cảnh NGON NHẤT hoặc ĐÔNG KHÁCH NHẤT (không mở bằng mặt tiền/logo/màn đen)
3–8 s     VIBE    2–3 cảnh không gian, 1 caption kéo qua 2–3 cảnh
giữa      MÓN     mỗi món: toàn cảnh -> cận -> action (rưới/gắp/chấm/kéo) -> (cắn/reaction)
                  tên món + 1 dòng cảm giác; keyword tô vàng; money shot 3–4 beat hoặc slow 0.6–0.7x
cuối-4 s  CTA     mềm, đời thường ("Cuối tuần này lập kèo ghé nha")
2–4 s     END     tên + :pin: địa chỉ + :clock: giờ trên mặt tiền/bàn, KHÔNG che biển hiệu
```
- 1 nhóm caption mỗi 2–3 cảnh; caption tự nhiên, ngôi thứ nhất, Gen Z, như trải nghiệm thật, không slogan
  (`references/caption-copywriting.md`). Tối đa 2 dòng, ≤ ~45 ký tự, 1 cụm `{keyword}`.
- Cảnh mở món mới: `"section": true` (tự có swish) và có thể `"move": "punch"`.

## 4. Luật cứng (khách + chính sách TikTok) — không ngoại lệ
- KHÔNG đè chữ lên chữ có sẵn trong footage (biển hiệu, caption KOL, bảng giá): dời chữ của mình hoặc chọn đoạn khác.
  Kiểm bằng `--preview`.
- Làm mờ số điện thoại trên biển (`"blur": [[x,y,w,h]]` theo tỉ lệ khung); không bao giờ hiện hotline; không ghi "đặt bàn".
- Từ ngữ: viết "rá" không viết "giá", "me nu", "giữ chỗ", "chỉ còn", "dép lào" (không ghi Zalo);
  không bao giờ ghi "rượu", "soju", "giải phẫu". Không ghi giá nếu sếp không đưa giá hiện tại.
  (Nếu từ cấm có trong template/ví dụ, thay trước khi render.)
- Chỉ làm mờ nhẹ mặt KHÁCH (nhân viên/KOL giữ rõ) để quán vẫn trông đông.
- Âm thanh: tắt hoặc duck tiếng gốc ồn; KHÔNG chèn nhạc nền vào file giao (sếp tự gắn nhạc trong TikTok).
  Nếu có file nhạc thì chỉ dùng để dò beat: `"music": {"src": ..., "mix": false}`. Chỉ trộn nhạc khi sếp yêu cầu.
- SFX trend (mặc định `"auto_sfx": "cyhub"`): pop nhẹ mỗi caption, swish khi đổi phần, whoosh + boom ở title,
  pop/boing cho sticker/nhãn, kaching khi có "bình dân"/"hạt dẻ", ding ở end card.
- Chất lượng: render CRF 15, giao CRF 21 veryfast (render.py tự làm); không nén thêm lần nào nữa.
- Cắt bỏ đoạn lỗi (rung, mất nét, che ống kính). Tự kiểm bằng contact sheet trước khi gửi;
  kiểm từng dòng chữ so với biển hiệu, khuôn mặt, vùng an toàn.

## 5. Quy trình
1. Brief + memory khách -> 2. `analyze_clips.py` + xem sheet -> 3. chọn preset/grade -> 4. viết caption
-> 5. viết `plan.json` từ template (chữ bám cảnh bằng `"c3"`/`"c5e"`, clip đo bằng `beats`)
-> 6. `--preview`, sửa tới khi đẹp (chữ đọc rõ, không đè món/biển, màu không vàng)
-> 7. render -> 8. `qc.py` + mở `*_qc_sheet.jpg` + xem vài frame lúc chữ pop -> 9. bàn giao.
Xử lý mọi cảnh báo `!` của render.py (`texts overlap`, `leaves the safe zone`, `clip shorter than needed`).

## 6. Video có voice
- Viết kịch bản trước (Gen Z, trải nghiệm thật, có hook, số đọc thành chữ, xưng hô "anh chị").
  Sếp thu bằng VieNeu / VoiceStudio (theo skill `voice-work-vieneu-voicestudio`; không dùng TTS khác).
- Một file chứa nhiều kịch bản: tách tại các khoảng lặng dài ~1 s quanh câu đọc tiêu đề.
- Căn cảnh theo tỉ lệ số chữ của từng đoạn kịch bản, nắn về khoảng lặng gần nhất; bong bóng chat,
  tier list, nhãn xuất hiện đúng câu nói về nó. VO đưa vào `voiceover` (nhạc tự duck nếu có).
- Chữ trên màn hình không chép lại VO: chỉ tên món + điểm nhấn.

## 7. Bàn giao
- Đánh số từng video trong danh sách; gửi trong chat dạng file đính kèm; chỉ lưu vào thư mục PC khi sếp yêu cầu
  (mỗi khách/mỗi việc một thư mục). Giữ `*_master.mp4` để sửa lại.
- Drive connector giới hạn ~3 MB mỗi lần tải lên: video lớn gửi qua thư mục PC hoặc chat.
- Kèm caption đăng bài + 3–5 hashtag + giây làm cover (`references/caption-copywriting.md` §6),
  và danh sách giả định cần sếp duyệt.

## Cấm (nhìn là thấy nghiệp dư)
Mở bằng mặt tiền/logo/"Hello mọi người" · chữ trắng không bóng trên nền sáng · viền meme dày (trừ preset G) ·
font mặc định · phụ đề chạy từng từ cho video review · hiệu ứng chuyển cảnh xoay/lật · màu cam lè, da đỏ,
phô mai cháy sáng, LUT xanh lạnh · chữ dưới y 1450 hoặc sát mép phải · footage iPhone HDR tự convert
(render.py tự tone-map).

## Tài liệu
- `references/style-bible.md` — phân tích 10 video mẫu: chữ, vị trí, màu (số đo), nhịp, âm thanh, checklist.
- `references/caption-copywriting.md` — công thức hook, kho từ Gen Z, mẫu caption, hashtag, cover.
- `references/plan-schema.md` — mọi trường của plan.json.
