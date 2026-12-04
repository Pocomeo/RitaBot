# Hệ thống kiểm soát chất lượng — 3 lớp, không gửi video lỗi nữa

Mục tiêu: không bao giờ gửi video chưa chỉnh màu, chữ lệch/mất cân đối, lỗi phông (ô vuông, mất dấu),
chưa đổi phông, sai từ, review giả. Mọi thứ máy kiểm được thì máy kiểm và CHẶN; phần còn lại Claude phải nhìn.

## Lớp 1 — LINT trước khi dựng (tự chạy trong `render.py`, hoặc `python scripts/lint.py plan.json`)
FAIL = dừng, không render (chỉ vượt bằng `--force` khi sếp đồng ý rõ ràng):
| Lỗi | Bắt bằng |
|---|---|
| Lỗi phông: ký tự font không có (emoji, ký tự lạ, chữ Hàn/Trung khi chưa tải font) -> ô vuông | so từng ký tự với bảng glyph của font thật sẽ dùng |
| Font chưa cài / bị thay bằng font dự phòng / font mặc định hệ thống (Arial, DejaVu, Roboto…) | `resolve_font` |
| Chưa chỉnh màu (`grade` thiếu hoặc `none`) | plan |
| Từ cấm, số điện thoại, claim y tế/spa | regex |
| **Footage dính logo TikTok** (logo nảy góc, outro) — trừ khi đã `blur` đúng vùng logo | `tiktok_mark.py` (dò viền cyan+đỏ của logo) |
| Giọng quảng cáo (≥3 cụm sáo rỗng) | danh sách `AD_SPEAK` |
| Review toàn khen (không có ý chê nhẹ) | role `minus` / `tone: minus` / từ khoá chê |
| Chữ đè chữ, meme đè chữ, chữ ra ngoài vùng an toàn (y 200–1450, x 60–1020, tránh cột nút phải) | hộp chữ thật (không tính bóng) |
| Caption > 2 dòng, tiêu đề > 2 dòng | layout thật |
| Chữ hiện quá ngắn (< 60% thời gian cần để đọc) | 0,5 s + ký tự/22 |
| Không có chữ hook ở 0–0,3 s; thiếu end card | thời gian |
| File nguồn/meme không có, preset/role không có, meme_fx sai | plan |
WARN = sửa nếu không có lý do: sáo rỗng 1–2 cụm, "nhất" > 2 lần, "!!" > 2 câu, >1 cụm tô màu, caption ở nhiều độ cao,
dấu câu/khoảng trắng lệch, dùng lại cùng đoạn footage, quá nhiều meme, chữ hơi ngắn.

## Lớp 2 — Tự sửa trong lúc dựng (không cần ra lệnh)
- **Chữ trắng/sáng luôn có bóng đen**: quầng tối mềm rộng + bóng đậm sát chữ; font mảnh thêm viền tối 1–2 px (luật nhà).
- **Căn giữa theo mắt**: canh tâm theo nét chữ thật, không theo khung có bóng đổ -> chữ không bị lệch.
- **Cân dòng**: dòng cuối quá ngắn thì tự ngắt lại cho 2 dòng đều nhau.
- **Tiêu đề quá dài** tự thu nhỏ (tối đa -28%) để nằm 1 dòng.
- **Chữ khó đọc trên nền sáng**: đo độ sáng khung đã chỉnh màu phía sau chữ -> tự tăng bóng, nặng hơn thì thêm nền mờ (in ra log).
- Chuẩn hoá dấu tiếng Việt (NFC), tone-map HDR iPhone, loudness -14 LUFS, true peak ≤ -1 dBTP.

## Lớp 3 — QC sau khi dựng (tự chạy; `python scripts/qc.py out.mp4`)
FAIL -> file bị đổi tên `*_QC_FAILED.mp4`:
| Lỗi | Bắt bằng |
|---|---|
| Sai khung/fps/codec | ffprobe |
| Không tiếng / im lặng | ebur128 |
| **Chưa chỉnh màu thật** (khung ra gần y hệt footage gốc) | so khung output với khung nguồn cùng thời điểm |
| **Ám vàng/cam** (vùng trắng/trung tính lệch R-B > 38; mẫu viral 10–27) | vùng trung tính |
| Cháy sáng > 4% khung | histogram |
| **Video ra dính logo TikTok / outro TikTok** | `tiktok_mark.py` mỗi 0,5 s |
| Chữ lệch tâm > 6 px, chữ ngoài vùng an toàn, không hook | manifest |
WARN: loudness lệch, cảnh tối, màu lạnh, khung đen, hình đứng im, nhịp cắt lệch mẫu, thiếu end card.

## Bước Claude BẮT BUỘC tự làm (máy không thay được)
1. Mở `<out>_text_check.jpg`: từng dòng chữ có đúng font preset? đủ dấu? cân giữa? đè mặt người, đè món, đè biển hiệu?
2. Mở `<out>_qc_sheet.jpg`: màu có ngon, đồng đều giữa các cảnh? da người tự nhiên? có cảnh xấu/rung/mờ?
3. Đọc lại toàn bộ chữ một lượt như người xem: có câu nào cứng, giả, quảng cáo? Có 1 ý chê nhẹ thật?
4. Chỉ gửi khi: `QC VERDICT: PASS` + 3 bước trên ổn. Báo sếp các WARN còn lại và lý do giữ.

## Bảng sửa nhanh
| Báo lỗi | Sửa |
|---|---|
| lỗi phông ... không có ký tự '😋' | bỏ emoji; dùng `:heart:` `:star:` `:pin:` `:clock:`; chữ Hàn/Trung: `python scripts/setup_fonts.py` |
| chữ đè chữ | đổi `end` của chữ trước thành đầu clip chữ sau, hoặc đổi `y` |
| ra ngoài vùng an toàn | giảm chữ, đổi `y` vào 0.15–0.72, xuống dòng `\n` |
| chữ hiện quá ngắn | kéo `end` sang `cNe` của cảnh sau, hoặc rút câu |
| review chỉ toàn khen | thêm 1 `minus` thật (hỏi sếp nếu chưa biết điểm trừ) |
| chưa chỉnh màu / ám vàng | đặt `grade`; ám vàng -> `grade_strength` 0.5 hoặc đổi `appetite_warm` |
| cháy sáng | `exposure` -0.03 trên clip đó, hoặc `grade_strength` thấp hơn |
| chữ lệch tâm | đừng đặt `x` lẻ cho caption; để mặc định 0.5 |
