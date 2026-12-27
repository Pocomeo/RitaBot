# Video spa / beauty / nail / gội đầu dưỡng sinh

Cùng engine, cùng quy trình, cùng QC; khác ở font, màu, nhịp và luật chữ.

## 1. Preset chữ spa (`style`)
| Preset | Cảm giác | Tiêu đề | Caption | Grade đi kèm |
|---|---|---|---|---|
| `spa_luxe` | cao cấp, khách sạn 5 sao (Lena Spa, King Spa) | Cormorant Garamond HOA giãn chữ + dòng script Pinyon vàng champagne | Lora 44 ngà, keyword vàng nhạt | `spa_candle` hoặc `spa_soft` |
| `spa_soft` | nhẹ nhàng kiểu Hàn: chăm sóc da, gội đầu, mi, nail | Imperial Script trắng to + Josefin Sans mảnh | Nunito Sans 44, keyword hồng phấn | `spa_soft` |
| `spa_clean` | clinic tối giản, trị liệu, massage chuyên sâu | Montserrat HOA giãn rộng | Montserrat trên pill trắng mờ, chữ xám đậm, nhấn xanh ngọc | `spa_clean` |
| `spa_vintage` | Đông Dương, thảo mộc, xông lá | Playfair Display SC + script Allura | Lora Italic | `spa_candle` |

Font spa đi kèm (đều đủ dấu tiếng Việt, đã kiểm từng ký tự): Cormorant Garamond (+Italic), Lora (+Italic),
Montserrat, Josefin Sans, Raleway, Nunito Sans, Maven Pro, Comfortaa, Prata, Playfair Display SC,
Pinyon Script, Imperial Script, Ephesis, Allura, Alex Brush, Charm, Great Vibes, Dancing Script.
Dùng thêm qua `"override": {"font": "Raleway-VF.ttf", "weight": 300}`.
KHÔNG dùng (thiếu dấu tiếng Việt): Bodoni Moda, DM Serif Display, Italiana, Marcellus, Parisienne, Sacramento, Tenor Sans, Beth Ellen, Kalam, Lilita One.

## 2. Màu spa
- `spa_soft`: nâng vùng tối, giảm contrast, glow nhẹ (bloom 12%), da hồng đào, xanh lá dịu. Nhìn "mềm, thơm".
- `spa_clean`: sáng, trắng trung tính hơi lạnh, nét. Không để da bị xanh: QC báo nếu vùng trung tính lệch lạnh quá.
- `spa_candle`: ấm hổ phách, bóng sâu nhưng mềm, vignette nhẹ — phòng massage, đá nóng, nến.
- Da người là thứ quan trọng nhất: không cam, không đỏ, không xám. Xem `_text_check.jpg` + `_qc_sheet.jpg`.

## 3. Nhịp & dựng
- Chậm hơn food: 1,6–2,5 s/cảnh (4 beat ở nhạc 100 BPM), push-in vẫn 1.00 -> 1.045.
- Thứ tự: hook (cận tay massage / nước / hơi nóng / kết quả da căng trong gương) -> không gian -> quy trình từng bước
  (nhãn "Bước 1 · Làm sạch" bằng role `dish` + `dish_desc`) -> cảm nhận -> chê nhẹ -> end card.
- SFX: `sparkle` cho kết quả, `swoosh_s` đổi bước; không airhorn/vine boom (trừ video hài).
- Meme: tiết chế, chỉ thẻ `thu_gian_max`, `da_cang_bong`, `vai_phut_sau`, hoặc `meme_fx: "freeze_zoom"` cho khoảnh khắc "ngủ quên luôn".

## 4. Luật chữ spa (lint chặn)
- Không claim y tế: "trị dứt", "chữa khỏi", "vĩnh viễn", "100% hiệu quả", "cam kết", "phẫu thuật", "giải phẫu".
- Không so sánh trước/sau kiểu hứa hẹn ("trắng lên 3 tông sau 1 lần"). Viết cảm nhận: "da mềm hơn hẳn lúc về".
- Không hiện số điện thoại; "đặt lịch" viết "giữ chỗ"; không "giá" -> "rá".
- Khách quan: 1 ý chê nhẹ thật (phải giữ chỗ trước, cuối tuần kín lịch, phòng hơi lạnh, bãi xe nhỏ).

## 5. Câu mẫu spa (giọng tự nhiên)
Hook: "Đi gội đầu dưỡng sinh 90 phút mà ngủ quên luôn" · "Spa nhỏ trong hẻm Q3 mà làm kỹ ghê"
Quy trình: "Bước 1 · Làm sạch — nước ấm vừa, không bị rát" · "Massage cổ vai gáy {lực vừa tay}, mỏi mấy cũng tan"
Cảm nhận: "Về nhà da mềm, ngủ một giấc tới sáng" · "Phòng thơm mùi sả, nhạc nhỏ nhỏ dễ chịu"
Chê nhẹ: "Cuối tuần {kín lịch}, nhớ giữ chỗ trước 1–2 ngày" · "Phòng hơi lạnh, mang áo khoác mỏng nha"
CTA: "Tuần này mệt quá thì ghé thả lỏng một bữa nha"
