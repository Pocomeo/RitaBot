# 16 mẫu chữ sếp gửi (bộ mẫu CapCut "Ếch 68", 01/2027) — preset `mau_*`

Sếp dặn: chữ, phông, hiệu ứng, màu **giống y chang mẫu**; làm được cả sub chính, sub phụ, chữ trong video; **trong 1 video phải đồng nhất**; kết hợp chữ thường viền đen bóng nhẹ.

## Quy tắc đồng nhất (bắt buộc)
- 1 video chọn **1** preset `mau_*` → tiêu đề, kicker, tên món (dish), note, label, stamp, end_title cùng hiệu ứng mẫu đó.
- **Sub phụ** (subtitle, caption, dish_desc, minus, end_line) luôn là chữ thường: Be Vietnam Pro Bold trắng, viền đen 4 px, bóng nhẹ `[0,3,8,0.55]`; từ nhấn `{}` vàng #FFE14D (minus: đỏ nhạt #FF6B6B).
- Preset `mau_*` KHÔNG bị remix đổi màu/chuyển động (giữ y mẫu). Muốn khác → đổi preset, không tự chỉnh.
- End card được phép đổi sang `mau_thank_you` / `mau_thanks_pink` qua `override` nếu video vui/cute.

## Bảng mẫu
| Preset | Mẫu gốc | Phông | Hiệu ứng / màu | Chuyển động | Dùng cho |
|---|---|---|---|---|---|
| mau_ech_burst | Ếch 68 vàng + tia | Baloo 2 ExtraBold | fill giấy nhàu vàng #FFD84A→#F2B705, viền nâu đen 7 + viền trắng 9, tia trắng (burst) | stamp | hook quán mới, món hot |
| mau_paper_sticker | Ếch 68 giấy trắng | Baloo 2 | chữ navy #1E2F4F trên giấy trắng nhàu | letters (từng chữ) | vlog, cafe nhẹ |
| mau_marker | Have A Creative Week | Mali Bold | chữ đen, vệt bút dạ vàng #FFD21F nham nhở sau TỪNG TỪ | words (từng từ) | list, tip, thông tin |
| mau_red_glow | Ếch 68 đỏ phát sáng | Nunito Black | trắng, viền đỏ đậm #6A0000 + đỏ #E0141E, quầng vàng #FFE000 | zoom_in | deal, giá sốc, khai trương |
| mau_red_pop | Ếch 68 đỏ viền cam | Baloo 2 | đỏ #C8102E, viền trắng + cam vàng #F6B73C, bóng đổ | letters | cay, lẩu, nướng |
| mau_type_cream | Ếch 68 gõ chữ | Baloo 2 Bold | kem #FFF3C4 viền nâu mảnh, giãn chữ | type (có con trỏ) | hook câu hỏi, POV |
| mau_chef_3d | Ếch 68 + emoji đầu bếp | Baloo 2 | trắng→xám, viền cam mảnh, khối 3D xám | bounce | "chef kiss", món ngon |
| mau_new_story | NEW STORY | Baloo 2, IN HOA | vàng→cam, viền cam + tím than #1B1446, tia nổ | letters | mở series, tin mới |
| mau_thank_you | Thank you for watching! | Gluten | trắng vân gạch chéo, viền đen + trắng, quầng trắng, nét chớp 2 góc, rung nhẹ | pop + jiggle | kết video |
| mau_ransom | Chegando / Em breve | EB Garamond | serif đen, MỖI TỪ 1 mảnh giấy trắng xé nhàu lệch | words | teaser, sắp khai trương |
| mau_kraft_hand | Brain Dump And Coffee Stains | Shantell Sans | chữ tay nâu trên dải giấy kraft #D9B98A | letters | vlog, cafe, nhật ký |
| mau_chill_label | Chill day with me | Baloo 2 | navy #1F4E8C trên nhãn giấy kem từng từ, nét chớp navy | pop | vlog chill, hẹn hò |
| mau_kraft_serif | I keep it moving | Source Serif 4 ExtraBold | serif đen, mỗi từ trên giấy kraft xé | words | câu chốt, quote |
| mau_carry_on | WE WILL CARRY ON | Gluten Black, IN HOA | đen chấm trắng li ti, viền trắng, khối 3D vàng nhạt | words | câu hài, chốt mạnh |
| mau_spoke | SPOKE | Nunito Black, IN HOA | trắng, viền đen 7 + vàng 12, quầng vàng | stamp | từ nhấn: NGON, giá |
| mau_thanks_pink | Thanks for Watching hồng | Coiny | hồng #FF6FBF→#C2185B, viền trắng + mận | letters | kết video cute |

Mẫu gốc có sticker (emoji đầu bếp, mèo, bướm): thêm bằng `{"image": "...png"}` cạnh chữ nếu sếp có sticker; không tự lấy ảnh có bản quyền.

## Khoá hiệu ứng mới (textfx)
`marker` (bút dạ sau từng từ) · `burst` (tia truyện tranh) · `sparks` (nét chớp góc) · `paper.per_word` (giấy xé từng từ) · fill `hatch` / `speckle` / `crumple`.
## Chuyển động mới
`anim: "words"` hiện từng từ (0.16–0.32 s/từ) · `anim: "letters"` hiện từng chữ rồi nảy · `"type"` gõ chữ có con trỏ.
