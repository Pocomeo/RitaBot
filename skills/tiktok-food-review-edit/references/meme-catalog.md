# Meme catalog — ghép meme cho video food / spa

Meme đúng chỗ = +giữ chân người xem (người ta xem lại khúc hài, share cho bạn).
Meme sai chỗ = video loãng, mất chất review. Luật: **1 meme mỗi ~8–12 giây, tối đa 3 meme/video 30–45 s**,
không meme trong 3 giây hook (hook là món ăn), không meme ở end card.

## 1. Ba cách ghép (render.py)

| Cách | Plan | Dùng khi |
|---|---|---|
| Thẻ meme phông xanh đè lên cảnh | `{"meme": "choi_oi", "start": "c4+0.3"}` trong `texts` | phản ứng nhanh ngay trên cảnh món (1,2–2 s). Không để caption nào trùng vùng giữa khung lúc này (lint chặn) |
| Cắt ngang (cutaway) toàn màn hình | `{"meme": "ten_meme", "dur": 1.6}` trong `clips` | clip meme thật (người/phim) 1–2,5 s, giữ tiếng meme, không chỉnh màu |
| Khung nhỏ (PiP) | `{"meme": "...", "mode": "pip", "x": 0.72, "y": 0.62, "scale": 0.42}` | meme reaction nhỏ góc dưới trong lúc món vẫn chạy |
| Hiệu ứng meme trên chính footage | `"meme_fx": "freeze_zoom" / "dramatic_zoom" / "shake" / "bw"` trên clip | không cần file meme, không lo bản quyền, auto kèm SFX |

`meme_fx`:
- `freeze_zoom` — chạy 45% rồi ĐỨNG HÌNH + zoom chậm + nhạt màu, tiếng record scratch ("khoan đã… chuyện là vầy"). Dùng trước khi nói điểm trừ hoặc twist.
- `dramatic_zoom` — giật zoom 1,55x vào `focus` + vine boom. Dùng cho miếng cắn đầu, phô mai kéo, giá bất ngờ (nếu có rá).
- `shake` — rung khung + boom. Món ra bàn, mở nắp lẩu, khói bốc.
- `bw` — đen trắng + kèn buồn. "Lúc nhận ra đã ăn hết" / "lúc đứng chờ món giờ cao điểm".

## 2. Thẻ meme có sẵn (tự tạo, dùng thoải mái kể cả tài khoản doanh nghiệp)
`python scripts/meme_lib.py list` — 24 thẻ, mỗi thẻ có SFX riêng:

| id | chữ | SFX | đặt ở đâu |
|---|---|---|---|
| vai_phut_sau / mot_lat_sau / mot_tieng_sau | VÀI PHÚT SAU... | swoosh | nhảy cảnh gọi món -> món ra; ăn xong |
| doi_xiu | ĐỢI XÍU... | drumroll | trước khi mở nắp / cắt bánh / kéo phô mai |
| ua_alo | ỦA ALO? | boing | phần ăn to bất ngờ |
| thoi_xong | THÔI XONG | kèn buồn | lỡ ăn hết, quên chụp hình, no căng |
| het_cuu / ngon_xiu / choi_oi | HẾT CỨU / NGON XỈUUU / CHỜI ƠI!!! | vine boom / airhorn | ngay sau miếng cắn |
| plot_twist / su_that_la / bat_ngo_chua | PLOT TWIST / SỰ THẬT LÀ... | dun dun dun / record scratch | quán nhỏ mà ngon, tưởng mắc mà không |
| diem_tru_nho / khoan_da | ĐIỂM TRỪ NHỎ / KHOAN ĐÃ... | bonk / scratch | mở ý chê nhẹ (rất hợp phong cách review khách quan) |
| muoi_tren_muoi / phai_quay_lai / nhan_vien_dinh | stamp đỏ | tada | chấm điểm, chốt video |
| loading / quen_quay / no_cang | ĐANG TẢI ĐỘ NO... | tick / dế kêu / slide | món thứ N, dĩa trống |
| ra_hat_de | RÁ HẠT DẺ | kaching | chỉ khi sếp đưa rá |
| thu_gian_max / da_cang_bong | spa | sparkle | spa: lúc nằm thư giãn / soi gương sau (không hứa hiệu quả y tế) |

Tạo thẻ mới trong 5 giây: `python scripts/meme_lib.py card "NO RỒI MÀ VẪN THÈM" --kind meme_top --sfx vine_boom`
(kind: `meme_top` chữ Anton viền đen · `pov` chữ trắng bóng mềm · `stamp` nhãn đỏ nghiêng). SFX: xem `make_sfx.py`.

## 3. Meme thật đang trend — tự sưu tầm vào thư viện
Claude KHÔNG tải sẵn clip meme thật được (là đoạn phim/video của người khác, có bản quyền và máy chạy skill
không truy cập TikTok/YouTube). Cách làm: team tải bản **green screen** của meme (tìm "<tên meme> green screen"),
rồi `python scripts/meme_lib.py add file.mp4 --id ... --tags ... --use "..."` (tự cắt, chuẩn hoá, nhận phông xanh).
Hoặc bỏ cả thư mục: `meme_lib.py import-folder ~/Downloads/memes`. Thư viện mặc định: `~/CyHub-Memes`
(đổi bằng biến môi trường `TFE_MEME_LIB`, nên để trong thư mục đồng bộ Drive để cả team dùng chung).

Bản quyền: meme từ phim/show/người khác chỉ nên dùng cho kênh cá nhân/KOL. Tài khoản doanh nghiệp (khách F&B, spa)
-> ưu tiên thẻ tự tạo + `meme_fx`. Đặt `"account": "business"` trong plan để lint nhắc.

Danh sách format đáng sưu tầm (thay đổi theo mùa — hỏi team đang trend gì tuần này rồi bổ sung):

| Format | Ý nghĩa dùng trong review | Tự dựng thay thế |
|---|---|---|
| Vine boom + zoom mặt | "khoảnh khắc nhận ra món ngon" | `dramatic_zoom` |
| Record scratch + freeze "chắc bạn đang thắc mắc…" | mở chuyện / twist | `freeze_zoom` + thẻ `su_that_la` |
| "Vài phút sau…" kiểu hoạt hình | nhảy thời gian | thẻ `vai_phut_sau` |
| Kèn buồn wah-wah | thất bại hài: ăn hết, chờ lâu | `bw` + thẻ `thoi_xong` |
| Mèo/chó ngơ ngác, người ngơ ngác nhìn camera | "ủa?", phần ăn quá to | thẻ `ua_alo` |
| Dế kêu (im lặng ngượng) | quên quay, đĩa trống | thẻ `quen_quay` |
| Chạy slow-motion kịch tính | lao vào bàn khi món ra | `speed` 0.5 + `dun_dun_dun` |
| "POV: …" chữ đầu video | đặt người xem vào tình huống | role `pov` (vd "POV: bạn rủ đứa kén ăn đi ăn lẩu") |
| Chat bubble "ê tối nay ăn gì?" | mở đầu dạng tin nhắn | role `bubble` |
| Tier list / bảng chấm điểm | xếp hạng các món | `image` PNG tự vẽ |
| Câu cửa miệng Việt đang hot (ví dụ: "ét o ét", "còn cái nịt", "ối dồi ôi"…) | phản ứng nhanh | thẻ tự tạo bằng `meme_lib.py card "..."` thay vì clip gốc |

## 4. Kiểm soát
- lint chặn: meme không có trong thư viện, meme phông xanh dùng làm clip, meme đè chữ, `meme_fx` sai tên.
- lint cảnh báo: quá nhiều meme; meme chưa rõ bản quyền trên tài khoản doanh nghiệp.
- QC cho phép đứng hình ở clip `freeze_zoom` (không báo lỗi "hình đứng im").
