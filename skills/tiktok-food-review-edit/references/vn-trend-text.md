# Chữ + nhịp dựng học từ TikTok Việt (food review · vlog đời thường · tạp kỹ) — 12/2026

**Nguồn:**
- **1.809 video TikTok Việt** (chọn 2.000, 191 video đã xoá hoặc không mở được), từ **41 kênh**:
  - food review: ninhtito, diuanhlaca, utcungdidau, dianthoii_, hanoiangi, tuhoangdethuong, toiladansaigon, didingaichi, daitiengnoianuong, thienduong.amthuc.64…;
  - tạp kỹ / hài: 2ngay1demvietnam, anhthamtu, anhtraivuotnganchonggai, vtvgo, runningmanvietnam, gameshowvn…;
  - vlog: khoailangthang, minhtrang.vlog, vlogdoisong, nhatkycuame, chloenguyen__…
- **Cách xem:** phát luồng trực tiếp 12 giây đầu trên TikTok, cắt 8 khung vào bộ nhớ, không lưu video. Mỗi video được:
  - đọc chữ (OCR) trên 3 khung;
  - đo điểm cắt cảnh;
  - xem bằng mắt khoảng 500 khung.



## 1. Kiểu chữ food review Việt → preset

| Thấy trên TikTok Việt | Preset |
|---|---|
| Nhãn trắng nghiêng chữ đen **"24H FOOD TOUR"**, dưới là **TÊN TỈNH** chữ hoa trắng đứng hẹp viền đen thật to (ninhtito) | `vn_foodtour` |
| Dòng ngữ cảnh trắng nhỏ / **TÊN QUÁN chữ hoa vàng viền nâu** / dòng phụ ("Trải nghiệm lẩu mắm tại / TIỆM LẨU NHÀ BÁ HỘ", "GHIỀN / Địa điểm lai rai…"): **kiểu phổ biến nhất** | `vn_yellow_stack` |
| Tiêu đề **uốn vòng cung**, chữ hoa chuyển cam→vàng viền trắng + nâu ("FOOD TOUR NGÕ CHỢ / ĐỒNG XUÂN", "MÌ CAY - ĂN VẶT") | `vn_arc_gradient` |
| Chữ tròn béo trắng **viền hồng dày** uốn cong ("FOOD TOUR ĐÊM HÀ NỘI") | `vn_pink_bubble` |
| Chữ tròn trắng **viền xanh dương**, nghiêng, giá to + ★ ✦ ("169k buffet pizza & pasta thoả thíchhh") | `vn_sparkle_blue` |
| Serif trắng thanh lịch ("SÀI GÒN / Hẹn hò tối lãng mạn ở đâu? / chỉ từ 45xu") | `vn_serif_date` |
| Chữ meme serif đậm chữ hoa ("CHÚNG TÔI SẼ ĂN VÀ ĐÁNH GIÁ") | `vn_meme_serif` |
| Chữ đánh máy + con trỏ ("POV: Đi hơn chục km qua Q12 để▌", "NẾU CÓ PHẢI BẠN ĐẶT LÊN▌") | `vn_typewriter` (anim `type`) |
| Dải đen chữ hoa vàng + dòng tiếng Anh/Hàn nhỏ ("NGƯỜI HÀN QUỐC / How much Koreans love Kim Chi") | `vn_cinema_sub` |
| Chữ hoa **xanh chuối** viền đen ("THƯỞNG THỨC ĐỒ ĂN MICHELIN NGAY GIỮA CONCERT!!") | `vn_lime_hype` |
| Chữ viết tay nhỏ trắng/vàng **rải lệch trái phải**, sao ★ viền trắng (diuanhlaca: "4 chỗ ăn vặt" bên trái, "dưới 40k" bên phải) | `vn_scatter_note` (+ `x`) |
| ★ ★ ★ vàng trên **TÊN MÓN chữ hoa đứng** trắng + dòng nhỏ ("BÚN BÒ CAY CAY / ngon độc lạ đầu tiên ở Sài Gòn") | `vn_star_caps` |

## 2. Kiểu chữ tạp kỹ / hài / vlog → preset

| Thấy | Preset |
|---|---|
| 2 Ngày 1 Đêm: tiêu đề trong **thẻ kem viền cam có tab**, chữ hoa xanh dương tròn, từ khoá "trong ngoặc" màu cam. Phụ đề là chữ tròn béo trắng/cam **viền xanh tím** chạy ngang, nét vẽ tay, dấu **"!" to** trên đầu người | `vn_tapky` |
| Anh Thám Tử: **thẻ trắng viền đen có kính lúp**, chữ hoa đen, "PHẦN 3"; phụ đề song ngữ trắng bóng mềm | `vn_series` |
| **Cửa sổ chat** trắng có 3 chấm màu, chữ đen, từ nhấn đỏ cam | `vn_chat_card` |
| Chữ **glitch** tách màu, giật hình ("TAO HIỀN ZẬY", "THÔI…") | `vn_glitch` |
| Vlog: tag "EPISODE" vàng, **"V L O G"** serif giãn rộng, "DAILY VLOG!" viết tay nâu trên giấy kem | `vn_daily_vlog` |
| Chữ viết tay đỏ viền trắng ("chúc cả nhà đón Noel vui vẻ", "Kỷ niệm năm 2026") | `vn_script_wish` |

## 3. Hiệu ứng mới (khoá style)

```jsonc
"card":   {"bg": "#FFF7E6", "border": "#F26B1D", "bw": 6, "radius": 30, "pad": [44, 26],
           "tab": "#F26B1D",   // tab trên đầu kiểu thẻ tạp kỹ
           "dots": true,       // 3 chấm cửa sổ chat
           "search": true}     // kính lúp (thẻ series)
"glitch": [5, "#00E5FF", "#FF2D55"]   // tách màu giật hình
"arc": 30                             // uốn vòng cung (dương = cầu vồng; nên dùng 20–36 cho 1 dòng)
"width": 75                           // font biến thiên có trục độ rộng: chữ đứng hẹp
"x": 0.3                              // đặt lệch trái/phải (ghi chú rải kiểu diuanhlaca)
```

Font mới hỗ trợ tiếng Việt:
- chữ đứng hẹp: Kanit ExtraBold / Black Italic, Barlow Semi Condensed Black, Big Shoulders;
- chữ tròn: Baloo Bhai 2, Dosis, Playpen Sans (viết tay);
- serif: Judson, Noto Serif Display;
- mono: Space Mono, IBM Plex Mono;
- comic: Bangers, Bungee;
- khác: Chakra Petch, Lexend, Saira, Mitr, K2D, Srisakdi, Yeseva One, Montserrat Alternates.

## 4. Nhịp dựng (đo điểm cắt cảnh trong 12 giây đầu)

| Loại | Thời lượng 1 cảnh (trung vị) | Cắt cảnh đầu tiên |
|---|---|---|
| **Food review Việt** | **~1,2–1,3 s** (ninhtito, diuanhlaca, utcungdidau ~1,2 s; didingaichi 1,1 s) | ~1,3 s |
| **Tạp kỹ** (2 Ngày 1 Đêm, vtvgo) | **~4 s**: giữ cảnh lâu, chữ/phụ đề kể chuyện | ~3,9 s |
| Anh Thám Tử (phim ngắn) | ~2,4 s | |
| **Vlog đời thường** | **6–12 s**: quay liền mạch, ít cắt, chữ thường nhỏ | |

**Kết luận dựng:**
- **Food review:** cắt nhanh 1,2–1,5 s/cảnh trong hook. Chữ hook hiện ngay khung đầu, giữ suốt 3–5 cảnh đầu. Tên món mỗi cảnh một dòng.
- **Tạp kỹ / vui:**
  - cảnh 3–4 s;
  - phụ đề to nhiều màu, trượt vào;
  - thẻ tiêu đề cố định trên khung;
  - nhấn hài bằng icon "!" / "?" và SFX;
  - chuyển cảnh lóe sáng màu.
- **Vlog đời thường:** cảnh 5 s trở lên, chữ thường nhỏ ở dưới hoặc giữa. Không nhồi hiệu ứng.

## 5. Chuyển động chữ thấy nhiều

- **Gõ từng chữ** (con trỏ ▌): hook POV, câu hỏi. Dùng `anim: "type"`.
- **Hiện dần theo từng từ** ("24H "DU LỊCH" HÈ / TẠI HÀ NỘI" hiện từng cụm). Dùng karaoke `word_pop` hoặc tách 2 chữ start lệch 0,3 s.
- **Đóng dấu / zoom** tên tỉnh, tên quán (`stamp`, `zoom_in`).
- **Trượt ngang** phụ đề tạp kỹ (`slide_left`).
- **Rung** câu sốc, điểm trừ (`shake`).
- **Glitch** khi plot twist (`vn_glitch` + `shake`).

## 6. Số liệu chữ trên 1.809 video (OCR)

| | Food review | Tạp kỹ / hài | Vlog |
|---|---|---|---|
| Số video đọc chữ | 950 | 533 | 326 |
| **Có chữ ngay ở 0,7 s** | **93%** | 83% | 42% |
| Có chữ trong 8 s đầu | 96% | 89% | 48% |
| Chữ to nhất nằm ở 1/3 trên | 42% | 32% | 23% |
| Tâm chữ to nhất (trung vị, theo chiều cao) | y 0,38 | y 0,58 | y 0,56 |
| Canh giữa | 80% | 55% | 63% |
| Cao chữ to nhất (px ở khung 1920) | ~74 (cỡ font ~60–64) | ~64 | ~90 |
| IN HOA | 41% | **67%** | 39% |
| Có chữ ở nửa dưới (phụ đề) | 34% | **55%** | 48% |
| Màu chữ chính | trắng 74%, **vàng 12%**, cam 5% | trắng 78%, **cam 12%** | trắng 56%, **vàng 20%** |
| Có viền/bóng/nền tối | 83% | 81% | 93% |

**Đọc số liệu:**
- **Food review Việt gần như luôn có chữ ngay khung đầu** (93%), chữ trắng hoặc vàng có viền tối. Tên quán/tỉnh to hơn quốc tế (~74 px so với ~66 px).
- **Tạp kỹ** dùng chữ IN HOA nhiều nhất (67%) và phụ đề nửa dưới nhiều nhất. Màu nhấn **cam**.
- **Vlog** ít chữ hơn (chỉ ~½ video có chữ). Khi có thì chữ to, giữa khung, hay dùng **vàng**.
- Màu chữ chính là trắng, nhưng hơn 80% có viền/bóng tối, đúng luật "chữ trắng phải có bóng" của CY HUB.
