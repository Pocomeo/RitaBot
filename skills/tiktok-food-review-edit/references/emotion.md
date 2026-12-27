# Cảm xúc trong video: học từ cách dựng phóng sự cưới

Sếp xem "Mình đã dành 30 tiếng để tự dựng phóng sự cưới ♡" (Meichan) và rút ra: **cảm xúc là thứ giữ người xem**.
- Phóng sự cưới không kể "có những gì". Nó kể **khoảnh khắc nào làm người ta rưng rưng**.
- Video quán ăn/spa cũng vậy. Người xem nhớ CẢM GIÁC ("quán này ấm ghê"), không nhớ danh sách món.

## 1. Khung kể chuyện 5 nhịp (thay cho "liệt kê món")

| Nhịp | Thời điểm | Làm gì | Ví dụ chữ/lời |
|---|---|---|---|
| 1. Lý do | 0–3 s | vì sao mình đến, đang cảm thấy gì | "Trời mưa, thèm một nồi gì đó nóng nóng" |
| 2. Mong đợi | 3–10 s | không gian, đường đi, chờ món | "Quán nhỏ xíu trong hẻm, tưởng đi lạc" |
| 3. **Khoảnh khắc** | ~40–60% video | 1 cảnh đẹp nhất được cho thời gian thở | (để im chữ, chỉ tiếng xèo, tiếng cười) |
| 4. Cảm nhận | sau khoảnh khắc | nói thật lòng, có cả điểm trừ | "Miếng đầu tự nhiên nhớ đồ mẹ nấu, chỉ tiếc hơi mặn" |
| 5. Lắng | 2–3 s cuối | mờ dần, giữ khung, lời nhắn nhẹ | "Lần sau dẫn mẹ đi" |

## 2. Kỹ thuật dựng (engine làm tự động)

```jsonc
"emotion": {"arc": "am_ap"},          // mạch cảm xúc của cả video
"clips": [ ..., {"src": "rot_sot.mp4", "dur": 2.6, "moment": "slow"}, {"src": "khach_cuoi.mp4", "dur": 2.4, "moment": "react"} ]
```

| `moment` | Engine làm |
|---|---|
| `slow` | Quay chậm 0,6x (nguồn ≥ 50 fps) hoặc 0,8x (nguồn 30 fps, chậm hơn sẽ giật). Đẩy máy nhẹ. Tiếng thật +4 dB. Tắt âm trang trí. |
| `breath` | Giữ tốc độ thật, tiếng thật +4 dB, tắt âm trang trí. Dùng cho cảnh có lời nói hoặc tiếng cười. |
| `react` | Cảnh mặt người phản ứng: máy đứng yên, tiếng thật +5 dB, tắt âm trang trí. |
| `true` | Engine tự chọn: tên file hoặc `tags` có "nói/cười/mặt/khách" thì dùng `breath`, còn lại dùng `slow`. |

**Nhịp lặng:** clip ngay trước khoảnh khắc chính tự hạ âm trong 0,3 s cuối. Khoảng lặng ngắn làm khoảnh khắc "đắt" hơn (phóng sự cưới hay dùng trước câu "I do").

| `arc` | Khi nào | Engine thêm |
|---|---|---|
| `am_ap` | gia đình, quán quen, hẹn hò | ấm nhẹ, mờ dần cuối, âm trang trí thưa (≥ 3 s) |
| `bat_ngo` | reveal món, giá rẻ khó tin | giữ nhịp nhanh, không mờ cuối |
| `hoai_niem` | quán lâu năm, món tuổi thơ | màu nhạt nhẹ + hạt phim, máy lùi ra, mờ cuối |
| `hao_huc` | khai trương, đi cùng hội bạn | nhịp nhanh, âm trang trí bình thường |
| `cam_dong` | chuyện chủ quán, khách nói thật lòng | rất ít âm trang trí (≥ 4 s), mờ cuối |

QC chấp nhận cảnh dài 1,2–4,5 s với `am_ap` / `hoai_niem` / `cam_dong`, vì video cảm xúc cần chậm hơn video viral.

Engine không đổi thời lượng clip (chữ vẫn khớp) và **không thêm nhạc nền** (luật CY HUB). Cảm xúc đến từ tiếng thật và nhịp dựng.

## 3. Viết chữ có cảm xúc (mà không sến, không giả)

- **Ngôi thứ nhất, chuyện nhỏ có thật**:
  - Nên: "Lần đầu dẫn mẹ đi ăn mà mẹ khen".
  - Không nên: "Trải nghiệm ẩm thực tuyệt vời".
- **Cụ thể hơn tính từ**:
  - Nên: "chủ quán nhớ tên mình sau 2 lần ghé".
  - Không nên: "phục vụ chu đáo".
- **Một câu cảm giác là đủ**. Câu nào cũng "xúc động" thì thành giả. Phần còn lại vẫn là thông tin: món, rá, giờ.
- **Điểm trừ thật vẫn giữ**. Nói thật làm người xem tin cảm xúc của mình.
- **Để im chữ ở khoảnh khắc chính**. Đừng che khoảnh khắc đẹp nhất bằng chữ, cho nó thở 1–2 s.
- Câu kết là **lời nhắn nhẹ**, không phải lời kêu gọi mua: "Hôm nào mưa ghé thử", "Lần sau rủ đứa bạn thân".

Từ cảm giác hay dùng (lint đếm các từ này):
- cảm giác: thương, nhớ, ấm, vui, mê, tự nhiên, nhẹ lòng, không ngờ, nổi da gà, rưng rưng, nhớ hoài, sướng;
- kỷ niệm: lần đầu, hồi nhỏ, ngày xưa;
- người thân: mẹ, ba, bà, bạn thân, người yêu, cả nhà.

**Spa:** cảm xúc là sự thả lỏng.
- Chữ: "Nằm 5 phút là ngủ quên", "Lâu lắm mới thấy vai nhẹ vậy".
- Cảnh `breath`: tay KTV, hơi nước, khách nhắm mắt.

## 4. Lint nhắc gì

- Chưa có câu cảm giác nào → nhắc thêm 1 câu thật lòng.
- Video ≥ 6 clip chưa có `moment` → nhắc đánh dấu 1 cảnh đẹp nhất.
- Hơn 3 `moment` → cái gì cũng đặc biệt thì không còn đặc biệt, giữ 1–2.
- Tắt cả phần này bằng `"emotion": false`, ví dụ khi làm video meme thuần.
