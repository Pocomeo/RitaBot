# tiktok-food-review-edit — skill dựng video review đồ ăn chuẩn TikTok

## Cài đặt
- **Claude.ai / Claude Desktop (Cowork):** tải file `tiktok-food-review-edit.zip`, vào phần cài đặt Skills và chọn tải skill lên (Upload skill).
- **Claude Code:** chép thư mục này vào `~/.claude/skills/tiktok-food-review-edit/` (hoặc `.claude/skills/` của dự án).
- Máy dựng cần: `ffmpeg`, Python 3.9+, `pip install pillow numpy librosa`. Lần đầu chạy `python scripts/setup_fonts.py`.

## Dùng thế nào
Gửi footage thô + thông tin quán, rồi nói kiểu: *"dựng video review quán này kiểu Đi Ăn Thôi, 30 giây, nhạc này"*.
Claude sẽ: xem footage → chọn preset chữ/màu → viết caption → preview → render → QC → bàn giao kèm caption đăng bài + hashtag.

## Bên trong
- `SKILL.md` — quy trình 8 bước và các lỗi cấm.
- `references/style-bible.md` — phân tích 10 video mẫu (chữ, vị trí, màu, nhịp, âm thanh).
- `references/caption-copywriting.md` — công thức hook, kho từ Gen Z, hashtag.
- `references/plan-schema.md` — định dạng plan.json.
- `scripts/` — render, phân tích footage, QC, tạo SFX, font.
- `assets/styles.json` — 15 preset chữ (A–I của CY HUB + 6 preset đo từ video mẫu); `assets/templates/` — 3 plan mẫu; `assets/fonts/` — 24 font có dấu tiếng Việt (OFL).
