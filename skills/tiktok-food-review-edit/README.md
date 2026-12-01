# tiktok-food-review-edit — dựng video review food & spa chuẩn trend, có tự kiểm lỗi

## Cài đặt
- **Claude.ai / Claude Desktop (Cowork):** tải `tiktok-food-review-edit.zip` lên phần Skills (Upload skill).
  Bản này cùng tên với skill cũ: nếu thấy 2 bản thì xoá bản cũ đi.
- **Claude Code:** chép thư mục này vào `~/.claude/skills/tiktok-food-review-edit/`.
- Máy dựng cần: `ffmpeg`, Python 3.9+, `pip install pillow numpy librosa fonttools`. Lần đầu chạy `python scripts/setup_fonts.py`.
- Thư viện meme của team: mặc định `~/CyHub-Memes` (đặt biến môi trường `TFE_MEME_LIB` trỏ vào thư mục Drive dùng chung).

## Dùng thế nào
Gửi footage + thông tin quán (kèm 1 điểm trừ thật nếu có), nói: *"dựng 5 video review quán này, mỗi video 1 kiểu, có meme"*.
Claude: xem footage -> chọn preset/màu -> viết chữ tự nhiên có khen có chê -> preview -> render (tự LINT + tự sửa + QC)
-> tự xem ảnh kiểm tra -> chỉ gửi video PASS, kèm caption đăng bài + hashtag.

## Bên trong
- `SKILL.md` — quy trình, luật CY HUB, preset, kiểm soát.
- `references/` — style-bible (10 video mẫu + 10 bố cục chữ–món–người), caption-copywriting (giọng tự nhiên + kho ý chê nhẹ),
  qc-checklist (3 lớp kiểm soát), meme-catalog, spa, plan-schema.
- `scripts/` — render, lint, qc, batch, analyze_clips, meme_lib, make_sfx, textcard, setup_fonts.
- `assets/` — 19 preset chữ (`styles.json`), 4 template, 42 font đủ dấu tiếng Việt (OFL), 24 thẻ meme phông xanh tự tạo.
