# Kiểu chữ, hiệu ứng chữ, chuyển động chữ (CapCut + TikTok 2026)

**Nguồn (12/2026):**
- **1.919 ảnh bìa video trend** (khung hook có chữ) của bộ dữ liệu công khai 2.986 video: 230 food, 85 vlog, 42 hẹn hò, 1.562 trang Khám phá. Chỉ lấy ảnh bìa, không tải video.
- Trên 1.919 ảnh đó: OCR đo vị trí, cỡ chữ, chữ hoa/thường, số dòng, số chữ. Xem bằng mắt ~500 ảnh để nhận font, màu, viền, hộp nền.
- Mẫu CapCut Việt sếp gửi: "CHỈ TỪ 155K / #Buffet bbq & lẩu / dải giấy KFOOD".
- Dữ liệu nghiêng về TikTok quốc tế. Kiểu CapCut Việt (chữ béo chấm bi, nhãn giấy, 3D) lấy từ mẫu sếp gửi.
- Đo màu chữ tự động còn nhiễu. Kết luận về màu và hộp nền lấy từ việc xem trực tiếp.

## 1. Số liệu đo được (OCR trên ảnh bìa)

| | Food | Vlog | Hẹn hò | Tất cả |
|---|---|---|---|---|
| Có chữ trên khung hook | **70%** | 64% | **79%** | 59% |
| Chữ chính nằm ở 1/3 trên | **72%** | 46% | 61% | 52% |
| Tâm chữ chính (trung vị, theo chiều cao khung) | **y 0,20** | y 0,45 | y 0,22 | y 0,29 |
| Canh giữa | 81% | 89% | 76% | 78% |
| Cao dòng chữ (trung vị, ở khung 1920) | ~64 px (cỡ font ~50–56) | ~62 px | ~66 px | ~66 px |
| Chữ thường / IN HOA | 57% / **36%** | 74% / 11% | 79% / 12% | 70% / 21% |
| Số dòng / số chữ (trung vị) | 2 / 3 | 2 / 4 | 3 / 5 | 2 / 4 |

**Kết luận:**
- Hook food: **ngắn (3 chữ), 1/5 trên khung**. Food dùng IN HOA nhiều gấp 3 lần vlog/hẹn hò.
- Vlog và hẹn hò: **chữ thường, câu kể 4–5 chữ**. Vlog hay đặt chữ giữa khung.
- Chữ không cần to: ~50–56 px là chuẩn trend quốc tế. Chữ to + hiệu ứng mạnh là đặc trưng CapCut Việt (deal, buffet, khai trương).

## 2. 12 kiểu chữ đang dùng nhiều nhất → preset

| # | Kiểu (thấy trên ảnh bìa) | Dùng cho | Preset |
|---|---|---|---|
| 1 | Chữ đen trong **hộp trắng bo theo từng dòng** ("Living with my entrepreneur wife (Pt 3)") | phổ biến nhất trang Khám phá; review, POV, "cách gọi món" | `tiktok_box` |
| 2 | **📍 ĐỊA ĐIỂM** chữ hoa trắng có bóng ("📍 LONG ISLAND", "📍 QUEENS NY") | food tour, review quán | kicker của `tiktok_box` |
| 3 | **Classic trắng chữ thường** nhỏ + emoji cuối câu | vlog, hẹn hò, GRWM | `tiktok_classic`, `genz_minimal` |
| 4 | Hộp **đỏ** / **đen** chữ trắng ("My husband stink so bad", "POV: Girls When dating") | câu sốc, điểm trừ, POV | role `minus` / `label` của `tiktok_box` |
| 5 | **Chữ hoa đứng siêu đậm**, từ khoá vàng/xanh lá ("COMEDIAN CHECKS IN", "MY DIVORCE WAS FINALIZED") | người nói vào camera, chủ quán kể chuyện | `bold_caps`, phụ đề `word_pop` |
| 6 | Dòng nhỏ chữ hoa giãn + **tên script to** ("MY 9 DAYS TRAVEL ITINERARY TO / Yunnan") | vlog du lịch, hẹn hò, cafe | `travel_script` |
| 7 | **Serif nghiêng** trắng ("seeing if my husband notices…") | kể chuyện, hẹn hò, quán sang | `aesthetic_serif` |
| 8 | Hộp đỏ TikTok chữ trắng + emoji | hook Gen Z | `genz_box` |
| 9 | **CapCut deal**: chữ béo đỏ chấm bi, viền trắng + viền đỏ đậm, chữ viết tay nghiêng, dải giấy kem có ghim | buffet, combo, giá rẻ, "đã đổi chủ" | `capcut_deal` |
| 10 | **CapCut sticker**: chữ tròn màu kẹo, viền trắng dày như cắt dán | ăn vặt, trà sữa, hẹn hò dễ thương | `capcut_sticker` |
| 11 | **CapCut 3D**: vàng kim có vệt sáng, khối đổ nâu | khai trương, giá sốc, sale | `capcut_3d` |
| 12 | **Neon** phát sáng hồng/xanh | quán đêm, cafe tối, hẹn hò tối | `capcut_neon` |

Ngoài ra trên ảnh bìa hay gặp:
- sticker "Trả lời bình luận" (dùng role `bubble`);
- chữ gạch ngang đỏ;
- chữ có ✅/❌;
- tiêu đề "Part 2".

## 3. Hiệu ứng chữ (khoá style mới, phối thoải mái)

```jsonc
"fill":    {"type": "halftone", "colors": ["#F24A4A", "#A8121E"], "dot": "#FFB3B3", "dot_size": 9, "dot_op": 0.55}
           {"type": "gradient", "colors": ["#FF8FC7", "#FF3E8A"], "angle": 90}
           {"type": "shine", "colors": ["#FFF7B0", "#FFD000", "#FF9500"]}      // vàng kim
"strokes": [[8, "#FFFFFF"], [8, "#4A0A0E"]]   // viền nhiều lớp từ trong ra ngoài
"extrude": [12, "#3A1A00", 1, 1.2]            // chữ nổi 3D
"glow":    ["#FF2E9A", 22, 1.0]               // neon
"paper":   {"color": "#F3EAD3", "pad": [30, 14], "pin": true}   // dải giấy mép xé + ghim
"line_bg": ["#FFFFFF", 1.0, 14, 12]           // hộp theo từng dòng (kiểu TikTok gốc)
"rotate": -4, "arc": -10                      // nghiêng, uốn cong
```

Dùng trong `override` của từng chữ trong plan: `{"role": "title", "text": "...", "override": {"fill": {...}}}`.

## 4. Chuyển động chữ (`anim` khi hiện, `idle` khi đứng yên)

| anim | Trông như (tên CapCut gần nhất) | Hợp với |
|---|---|---|
| `stamp` | đóng dấu: 190% đập xuống 100% | tiêu đề, giá, điểm số |
| `bounce` | rơi từ trên, nảy 2 lần | tiêu đề, end card |
| `zoom_in` | phóng từ nhỏ ra | tiêu đề, tên món |
| `slide_left` / `slide_right` | trượt vào từ phải / trái | tên món, nhãn |
| `rise` | trồi lên + hiện dần | câu chú thích |
| `wipe` | quét lộ chữ trái → phải | kicker, phụ đề |
| `shake` | rung mạnh rồi tắt | câu sốc, điểm trừ, "giá rẻ khó tin" |
| `flicker` | nhấp nháy như đèn neon bật | preset neon |
| `spin_in` | xoay vào + phóng to | sticker, ghi chú |
| `type` | gõ từng chữ có con trỏ | hook câu hỏi |
| `pop` / `fade` / `slide` | cũ | |

| idle | | |
|---|---|---|
| `pulse` | nhịp tim mỗi 0,8 s | giá, deal |
| `jiggle` | rung nhẹ liên tục | sticker cute |
| `breathe` / `float` / `wiggle` / `swing` / `twinkle` | cũ | |

**Chống "một màu":**
- Mặc định mỗi role có một bộ chuyển động. Engine **xoay vòng theo từng chữ**:
  - tiêu đề: stamp / bounce / zoom_in / pop;
  - tên món: slide_left / pop / slide_right / stamp;
  - chú thích: rise / fade / wipe;
  - điểm trừ: shake / rise.
- Mỗi video khác nhau theo seed. Tắt bằng `"anim_mix": false`.
- Remix không đè lên preset đã có hiệu ứng CapCut (fill/strokes/extrude/glow/paper/sticker): giữ đúng thiết kế.

## 5. Chọn nhanh theo ngành

| Nội dung | Preset gợi ý |
|---|---|
| Buffet, combo, giá rẻ, quán đổi chủ, khai trương | `capcut_deal`, `capcut_3d` |
| Review quán kiểu TikTok quốc tế, "cách gọi món", POV | `tiktok_box` (+ kicker :pin:) |
| Ăn vặt, trà sữa, tiệm bánh, hẹn hò dễ thương | `capcut_sticker`, `cute_hand` |
| Vlog, day in my life, GRWM, hẹn hò kể chuyện | `tiktok_classic`, `travel_script`, `aesthetic_serif` |
| Quán đêm, lẩu đêm, cafe tối, date night | `capcut_neon`, `date_night` |
| Chủ quán / bác sĩ spa nói vào camera | `bold_caps` + phụ đề `word_pop` |

Luật CY HUB vẫn giữ nguyên:
- chữ không xuống dưới y 1450;
- chữ trắng phải có bóng tối hoặc viền tối;
- không che chữ có sẵn trong footage;
- không logo TikTok.
