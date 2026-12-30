# plan.json — định dạng đầy đủ

Đường dẫn tương đối trong plan được tính từ thư mục chứa plan.json.

```jsonc
{
  "output": "quan_xiaoge.mp4",
  "style": "review_bold",          // preset chữ trong assets/styles.json
  "grade": "red_spicy",            // preset màu (render.py GRADES) HOẶC chuỗi filter ffmpeg tuỳ ý
  "grade_strength": 1.0,           // 0-1, trộn với bản chưa chỉnh (footage đã rực -> 0.5)
  "beat_sync": true,               // clip dùng "dur" cũng được nắn về beat gần nhất (±0.35 s)
  "max_duration": 45,              // cắt cứng (tuỳ chọn)
  "auto_sfx": "cyhub",             // "cyhub" (mặc định: whoosh+boom title, pop mỗi caption, swish đổi phần,
                                   //  pop/boing sticker, kaching "bình dân", ding end) | "light" | false
  "default_move": "push_in",       // camera move mặc định mỗi clip (push-in 1.00 -> 1.045)
  "watermark": "@cyhub.food",
  "styles_file": null,             // dùng file preset riêng cho khách (tuỳ chọn)

  "music": {
    "src": "audio/song.mp3",
    "start": 12.5,                 // bắt đầu nhạc từ giây này (chọn đoạn drop/hook của bài)
    "mix": false,                  // luật nhà: false = chỉ dò beat, không trộn nhạc vào file giao
    "gain_db": -3,
    "fade_out": 1.2,
    "bpm": null, "first_beat": null // chỉ cần khi không có librosa
  },
  "voiceover": {"src": "audio/vo.wav", "at": 0.3, "gain_db": 0},   // nhạc tự duck khi VO nói
  "clip_audio_db": -16,            // tiếng gốc của footage (ASMR) dưới nhạc
  "clip_audio_db_nomusic": -6,     // mức tiếng gốc cho bản --no-music

  "clips": [
    {
      "src": "footage/IMG_1234.MOV",
      "in": 3.4,                   // giây bắt đầu trong file gốc
      "beats": 2,                  // độ dài tính bằng beat (khuyên dùng khi có nhạc)
      // hoặc "dur": 1.2           // độ dài giây
      "speed": 1.0,                // 0.6-0.7 slow-mo cho rưới sốt / phô mai
      "move": "none",              // none | push_in | pull_out | punch | pan_left | pan_right | pan_up | pan_down
      "focus": [0.5, 0.5],         // tâm crop 9:16 (x,y 0-1) — món lệch trái thì [0.3,0.5]
      "fx": null,                  // flash | dip
      "fade_out": false,           // fade đen cuối clip (chỉ clip cuối)
      "grade": null,               // đổi preset màu riêng clip này
      "grade_strength": null,
      "exposure": 0.0,             // -0.1..+0.1
      "audio_db": null,            // mức tiếng gốc riêng clip (vd -6 cho cảnh xèo xèo)
      "section": false,            // true = mở phần mới (món mới, không gian, end) -> swish SFX
      "blur": [[0.62, 0.18, 0.30, 0.05]]   // vùng làm mờ [x,y,w,h] theo tỉ lệ khung 9:16 sau crop
                                   // (số điện thoại trên biển, mặt khách). {"box":[...],"strength":30} để mờ hơn
    },
    // lưới 2x2 / chia đôi: nhiều clip chạy cùng lúc trên nền trắng, gutter 6 px
    {"layout": "grid4", "srcs": [{"src": "a.mp4", "in": 1.2}, "b.mp4", "c.jpg", "d.mp4"], "beats": 3, "move": "none"},
    {"layout": "split_lr", "srcs": ["teamA.mp4", "teamB.mp4"], "beats": 4},  // hoặc "split_tb"
    {"layout": "split_band", "srcs": ["khach1.mp4", "khach2.mp4"], "beats": 2}  // 2 cảnh trên/dưới, dải đen giữa: caption y 0.5
    // ảnh tĩnh (.jpg/.png) cũng được: tự push_in
  ],

  "texts": [
    // khối nhiều dòng (title block / end card)
    {"block": [
        {"role": "kicker",   "text": "小哥火锅"},
        {"role": "title",    "text": "Xiao Ge Hotpot"},
        {"role": "subtitle", "text": "Tiệm lẩu Trùng Khánh của anh chủ người Trung\nđang hot tại Quận 10"}],
     "start": 0, "end": "c2e", "y": 0.31, "anim": "pop", "gap": 0},

    // 1 dòng/1 vai
    {"role": "caption", "text": "Nước lẩu cũng nhiều loại nha,\nmình gọi {Cà Chua và Trùng Khánh}", "start": "c4", "end": "c5e"},
    {"role": "dish", "text": "Bò viên", "start": "c9", "end": "c10e"},
    {"role": "dish_desc", "text": "dai giòn, {cắn là bể nước}", "start": "c9", "end": "c10e"},
    {"role": "note", "text": "* miễn phí", "start": "c6", "end": "c6e", "x": 0.3, "y": 0.52},
    {"role": "bubble", "text": "ê tối nay ăn gì?", "start": 0, "end": 1.5, "x": 0.4, "y": 0.25},   // chat POV
    {"image": "gfx/tierlist.png", "scale": 0.9, "x": 0.5, "y": 0.45, "start": "c11", "end": "c12e", "anim": "pop"},

    {"block": [
        {"role": "end_title", "text": "Xiao Ge Hotpot"},
        {"role": "end_line",  "text": ":pin: 424 Nguyễn Tri Phương, P. Vườn Lài\n:clock: 10h - 22h"}],
     "start": "c14", "end": "end"}
  ],

  "sfx": [ {"name": "riser", "at": "c7-1.5", "gain_db": -12},
           {"name": "sizzle", "at": "c8", "gain_db": -18},
           {"src": "sfx/my_custom.wav", "at": 12.3, "gain_db": -8} ]
}
```

## Thời gian (start / end / at)
- số giây: `2.4`
- `"c3"` = đầu clip số 3 (đếm từ 0), `"c3e"` = cuối clip 3, `"c3+0.4"`, `"c5e-0.2"`, `"end"`.
Dùng tham chiếu clip để chữ luôn đổi đúng lúc cắt dù beat thay đổi.

## Vai chữ (role) và tuỳ biến
Role: `kicker`, `title`, `subtitle`, `caption`, `dish`, `dish_desc`, `note`, `end_title`, `end_line`, `watermark`, `bubble` (bong bóng chat nền trắng), `label` (nhãn có viền).
`image`: PNG bất kỳ (sticker, doodle, tier list, checklist, màn hình tìm kiếm giả) — tự vẽ bằng Pillow, nền trong suốt, kích thước theo khung 1080x1920.
Mỗi text có thể thêm: `"style": "cute_hand"` (đổi preset riêng dòng đó), `"x"`, `"y"` (0–1, tâm),
`"anim"`: `pop | fade | slide | none`, `"override": {...}` (bất kỳ khoá style nào: `size`, `color`,
`hl`, `font`, `weight`, `rotate`, `arc`, `jitter`, `sparkles`, `upper`, `bg`: ["#000000", 0.35, 18, 22] để có nền pill mờ).

Markup trong text: `{từ khoá}` tô màu hl · `\n` xuống dòng · `:pin: :clock: :star: :heart: :spark: :leaf: :dot:` icon vector.

## Lệnh
```
python scripts/render.py plan.json --preview     # ảnh tĩnh mỗi khoảnh khắc có chữ
python scripts/render.py plan.json --draft       # render nhanh để xem timing
python scripts/render.py plan.json               # bản cuối: out.mp4 (CRF 21 giao) + out_master.mp4 (CRF 15)
python scripts/render.py plan.json --no-music    # bản không nhạc (vẫn theo beat)
python scripts/qc.py quan_xiaoge.mp4
```
Cảnh báo cần xử lý: `! texts overlap` (2 chữ đè nhau), `! ... leaves the safe zone`,
`! clip N ... is shorter than needed` (giảm beats hoặc lùi `in`).

## Trường mới (kiểm soát, meme, review khách quan)
```jsonc
{
  "account": "business",          // tài khoản doanh nghiệp: lint nhắc meme chưa rõ bản quyền
  "honest_review": true,          // mặc định true: BẮT BUỘC có 1 ý chê nhẹ (role "minus" hoặc "tone": "minus")
  "client_rules": true,           // từ cấm CY HUB (rá, me nu, giữ chỗ, dép lào, số điện thoại...)
  "autofix": true,                // tự tăng bóng/nền mờ cho chữ trên nền sáng
  "grade_ok_none": false,         // chỉ true khi sếp muốn KHÔNG chỉnh màu
  "no_end_card": false,
  "clips": [
    {"src": "a.mp4", "beats": 3, "meme_fx": "freeze_zoom"},     // freeze_zoom | dramatic_zoom | shake | bw (+ SFX tự gắn)
    {"meme": "id_trong_thu_vien", "dur": 1.6, "audio_db": 0}      // meme cắt ngang toàn màn hình (không dùng meme phông xanh ở đây)
  ],
  "texts": [
    {"role": "minus", "text": "Điểm trừ nhỏ: giờ trưa lên món {hơi lâu}", "start": "c12", "end": "c13e"},
    {"meme": "choi_oi", "start": "c6+0.2"},                                  // thẻ phông xanh đè lên cảnh
    {"meme": "id", "mode": "pip", "x": 0.72, "y": 0.62, "scale": 0.42, "start": 8.0},
    {"role": "pov", "text": "POV: rủ đứa bạn kén ăn đi ăn lẩu", "start": 0, "end": "c1e"},
    {"role": "stamp", "text": "10/10", "start": "c9", "end": "c9e", "x": 0.7, "y": 0.45},
    {"role": "meme_top", "text": "KHI MÓN RA BÀN", "start": "c3", "end": "c3e"}
  ]
}
```
Lệnh: `--lint-only` (chỉ kiểm), `--force` (render dù lint FAIL — chỉ khi sếp chấp nhận), `--no-autofix`.
Làm hàng loạt: `python scripts/batch.py plans/*.json --lint-only` rồi `python scripts/batch.py plans/*.json`.

## Âm thanh đồ ăn (xem references/sfx-catalog.md)
```jsonc
{"intro_sfx": "intro_trend", "intro_gain_db": -6, "intro_pop": true,
 "clips": [{"src": "a.mp4", "beats": 2, "food_sfx": "bite_crunch_1", "food_sfx_at": 0.35, "food_sfx_gain_db": -6}]}
```
`food_sfx` nhận 1 tên hoặc danh sách; `food_sfx_at` (giây tính từ đầu clip) 1 số hoặc danh sách. Gain mặc định theo catalog.
Tên SFX sai -> lint FAIL.

## Hiệu ứng chữ đặc biệt (dùng qua preset hoặc `override`)
- `"badge": "oval"` — vòng oval vẽ tay bao quanh chữ (`badge_color` đổi màu vòng).
- `"counter_stars": "#2A1A0E"` — tô kín lòng chữ (o, a, e, d, A…) và đặt ngôi sao màu này vào giữa.
- `:leaf:` `:dot:` — icon lá xanh, chấm tròn (nhãn món `:dot: TÊN :dot:`).
Ví dụ khối tiêu đề quán Hàn:
```jsonc
{"style": "korean_pop", "block": [{"role": "kicker", "text": "씨앗"}, {"role": "title", "text": "Seeat"},
  {"role": "title2", "text": "Korean Food"}, {"role": "subtitle", "text": "Quán ăn của anh chủ người Hàn\ncó món gà sốt và tokbokki siu ngon"}],
 "start": 0, "end": "c2e", "y": 0.41}
```
- Kaomoji / ký tự đặc biệt (ฅ^•ﻌ•^ฅ, ✧, ♡, ★, chữ Thái…): gõ thẳng vào text, engine tự dùng font phụ cho ký tự font chính không có.
  Emoji màu (😋🔥) vẫn KHÔNG được — lint chặn.
- `"fit": true` — ép 1 dòng: tự thu nhỏ chữ (tối đa -28%) thay vì xuống dòng.
- `"anim": "type"` — chữ hiện từng ký tự kèm con trỏ `|` (chỉ cho text đơn, không cho block). Gõ trong ~0,07 s/ký tự (tối đa 1,1 s), có tiếng tick nhẹ.
- `"line_bg": ["#000000", 0.88, 14, 6]` — hộp màu sau TỪNG dòng chữ (màu, độ đậm, đệm, bo góc).
- `"check_tiktok_logo": true` (mặc định) — lint dò logo TikTok trong mọi đoạn footage sẽ dùng.
- Grade `cine_dark` — tối điện ảnh, vùng sáng nén, ấm.
- `"idle"` — chuyển động nhẹ LIÊN TỤC sau khi chữ xuất hiện (giữ mắt người xem): `"float"` (trôi lên xuống ±7 px, chu kỳ 2,4 s),
  `"breathe"` (phóng to/thu nhỏ ±2,8 %), `"wiggle"` (lắc ±1,7°), `"twinkle"` (nhấp nháy, cho sticker/sao). Một chuỗi hoặc danh sách; đặt trên text/block
  `"swing"` (đung đưa như con lắc ±5°, chu kỳ 1,4 s — hợp kicker viết tay nghiêng),
  hoặc trong preset (role có `"idle"`). Không dùng `breathe` chung với `"anim": "type"`.
- `"decor": "sparkles"` — 4 ngôi sao viền trắng quanh khối chữ, bật ra lần lượt rồi nhấp nháy, có tiếng sparkle.
- Dấu "•" trong chữ luôn được vẽ thành chấm tròn vector (tránh font vẽ thành ô vuông).
- Hàng ngang trong block: `{"block": [{"row": [{"role": "kicker", "text": ":pin: Quận 2"}, {"role": "kicker2", "text": "Korean BBQ"},
  {"role": "kicker3", "text": "감동"}], "gap": 36}, {"role": "title", "text": "GamDong"}, ...]}` (role kicker2/kicker3 có trong `brand_bold`;
  preset khác dùng `override`).
- Kaomoji dễ thương: gõ mã `:k_<tên>:` trong mọi text (vd `:k_meo:` -> ฅ^•ﻌ•^ฅ). Danh sách: `references/cute-chars.md`.


## Emoji
Emoji màu trong `text` được tự đổi (bảng `EMOJI_MAP` trong `textcard.py`): 😋→(っ˘ڡ˘ς), ✨→✧˖°, 📍→`:pin:`, ❤️→`:heart:`… Emoji không có trong bảng thì lint chặn (font không vẽ được).

## Biến thể và ngoại ngữ
- `"variant"`: `"auto"` (mặc định, mỗi video tự khác mẫu) · số nguyên (chọn biến thể) · `false` (giữ preset gốc 1:1). Xem `multilang.md` §5.
- `"cuisine"`: `korean` · `chinese` · `japanese` · `russian` · `thai` · `italian` · `french` · `spanish` · `western` · `indian` — lint bắt câu ngoại ngữ sai mô hình quán.
- Role `"accent"` (mọi preset): câu ngoại ngữ điểm nhấn, cỡ nhỏ màu nhấn. Chữ Hàn/Trung/Nhật/Nga/Thái tự dùng font hiển thị hợp mood;
  ép font bằng `"override": {"script_fonts": {"hangul": "Jua-Regular.ttf"}}` (khóa: hangul, han, kana, cyrillic, thai).
- Role preset có thể có `"anim"` mặc định (biến thể tự đặt); `"anim"` trong text vẫn thắng.

## Giọng viết
- `"voice"`: `"reviewer"` (mặc định, người đi ăn kể: tui/mình) · `"quan"` (quán tự review: quán mình/tụi mình/nhà mình).
- `"post_caption"`: caption đăng bài kèm video. Lint chấm chung với chữ trên video (giọng AI, câu rỗng, từ cấm).

## Thuyết minh: khung ngang + phụ đề karaoke
- `"fit": "letterbox_blur"` (plan hoặc từng clip): footage ngang giữ nguyên, đặt giữa trên nền chính nó làm mờ tối; `"frame_y": 0.40` = tâm khung.
- `"voice": "thuyet_minh"`: giọng kể chuyện (cho phép từ nối kể chuyện; lint nhắc thiếu con số / thiếu so sánh).
- `"karaoke": {"srt": "audio/vo.srt"}` (VoiceStudio) hoặc `{"script": "...", "start": 0.3, "end": 95}` hoặc `{"lines": [...]}`;
  `"words": 3`, `"y": 0.655`, `"max_w": 760`, `"style": {...}` (mặc định Be Vietnam Pro Black 62, trắng viền đen, chữ đang đọc #FFE600).

## Chống rung, bố cục, SFX chuyên (mới)
```jsonc
{
 "stabilize": "auto",          // mặc định: tự đo, chỉ chống rung clip rung > 1,2%; false = tắt cả video
 "layout": "auto",             // caption tự đặt ở khoảng trống 1/3 trên, cùng độ cao cả video; "fixed" = y của preset
 "auto_food_sfx": "auto",      // tự gắn foley theo chữ/món (false = tắt)
 "sfx_style": "pro",           // lọc mật độ + ưu tiên + biến thể; "manual" = giữ nguyên mọi âm
 "sfx_theme": null,            // null = theo preset (preset cute -> âm cute) | "cute" | "normal"
 "clips": [
   {"src": "rung.mp4", "stabilize": "tripod"},   // "light" | "normal" | "smooth" (đi bộ/lia) | "tripod" (cảnh đứng yên bị rung tay) | false
   {"src": "lau.mp4", "tags": "lẩu sôi"},          // tags/action giúp tự chọn foley (boil)
   {"src": "x.mp4", "food_sfx": false}             // clip này không gắn foley tự động
 ]
}
```
Clip có `meme_fx: "shake"` không bao giờ bị chống rung. Kết quả chống rung (rung %, chế độ) và danh sách SFX cuối cùng đều ghi trong manifest.

## Phụ đề trend (karaoke.mode)
```jsonc
"karaoke": {"srt": "audio/vo.srt", "mode": "genz_lower"}   // "karaoke" (mặc định) | "word_pop" | "genz_lower"
```
- `word_pop`: 1 từ (≤ 2 tiếng) mỗi lần, IN HOA vàng viền đen, bật nảy 118%→100%, y 0,6. Hợp video nấu có giọng đọc, chủ quán nói nhanh.
- `genz_lower`: cụm 3–5 chữ thường, trắng nhỏ, bóng mờ, y 0,72. Hợp vlog, GRWM, day in my life, người nói vào camera.
- `words`, `y`, `style` vẫn ghi đè được.

## Cảm xúc (emotion / moment), chi tiết ở `emotion.md`
```jsonc
"emotion": {"arc": "am_ap"},      // am_ap | bat_ngo | hoai_niem | hao_huc | cam_dong ; false = tắt nhắc nhở
// trong clip:
"moment": "slow"                  // slow | breath | react | true  (1–2 clip/video)
"audio_fade_out": 0.3             // hạ âm cuối clip (engine tự đặt cho clip trước khoảnh khắc)
```

## Hiệu ứng + chuyển động chữ (chi tiết `text-styles.md`)
```jsonc
{"role": "title", "text": "Chỉ từ 155K", "anim": "stamp", "idle": ["pulse"],
 "override": {"fill": {"type": "halftone", "colors": ["#F24A4A", "#A8121E"]}, "strokes": [[8, "#FFFFFF"], [8, "#4A0A0E"]]}}
// anim: stamp bounce zoom_in slide_left slide_right rise wipe shake flicker spin_in type pop fade slide
// idle: pulse jiggle breathe float wiggle swing twinkle
"anim_mix": true   // mặc định: chữ không ghi anim thì engine tự xoay vòng theo role
```
