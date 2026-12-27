# Ngoại ngữ điểm nhấn theo mô hình quán + mỗi video khác mẫu

## 1. Khi nào chen ngoại ngữ
| Mô hình quán | Ngôn ngữ | Ví dụ câu (nghĩa) |
|---|---|---|
| BBQ Hàn, lẩu bộ đội, gà rán Hàn, tokbokki, spa Hàn | Hàn | 맛있다! (ngon quá) · 잘 먹겠습니다 (mời mọi người ăn) · 삼겹살 (ba chỉ nướng) · 힐링 (chữa lành) |
| Lẩu Tứ Xuyên/mala, dimsum, Hồng Kông, vịt quay, trà sữa | Trung (giản thể) | 好吃! (ngon) · 麻辣 (cay tê) · 火锅 (lẩu) · 点心 (dimsum) · 养生 (dưỡng sinh) |
| Sushi, ramen, wagyu, matcha, onsen/spa Nhật | Nhật | いただきます · おいしい! · ラーメン · 和牛 · 癒し (thư giãn) |
| Nhà hàng Nga/Đông Âu, bánh Medovik | Nga | Вкусно! (ngon) · Приятного аппетита (chúc ngon miệng) · Борщ · Пельмени |
| Lẩu Thái, pad thai, massage Thái | Thái | อร่อย! (ngon) · แซ่บ (đậm cay) · ต้มยำ · นวดไทย |
| Pizza/pasta | Ý | Buonissimo! · Mamma mia! · Buon appetito |
| Tiệm bánh, bistro | Pháp | Bon appétit! · Boulangerie · Merci! |
| Taco, churros | Mexico | ¡Qué rico! · ¡Buen provecho! |
| Steak, brunch, cafe | Anh | Hidden gem · Comfort food · Coffee break |

Đủ danh sách (kèm cách đọc): `python scripts/lang_lib.py suggest "<mô tả quán>"` hoặc `lang_lib.py list`.
Quán Việt: không chen ngoại ngữ cho có.

## 2. Cách đặt trên video
- **1–2 câu mỗi video**, làm ĐIỂM NHẤN, không thay lời tiếng Việt. Mỗi video của cùng khách chọn câu khác.
- Chỗ đẹp nhất: (a) kicker nhỏ trên tiêu đề hook (`role: "accent"` hoặc `kicker`), (b) sticker phản ứng lúc cắn
  ("맛있다!", "好吃!"), (c) nhãn món song ngữ (`삼겹살` + "Ba chỉ nướng"), (d) end card ("또 올게요", "Спасибо").
- **Luôn có nghĩa tiếng Việt cùng lúc**: dòng dưới trong cùng block, hoặc caption đang hiện. Lint cảnh báo câu ngoại ngữ đứng một mình.
- Có thể trộn trong một dòng: `"맛있다! ngon xỉu"`, `"火锅 Lẩu Tứ Xuyên"`: chữ nước ngoài tự sang font của nước đó,
  chữ Việt giữ font preset.
- Role `accent` có sẵn trong mọi preset (cỡ nhỏ, màu nhấn của preset, vị trí kicker). Ví dụ block:
  ```json
  {"block": [{"role": "accent", "text": "잘 먹겠습니다"}, {"role": "title", "text": "BBQ Hàn"}, {"role": "subtitle", "text": "..."}]}
  ```
- Đặt `"cuisine": "korean"` (chinese, japanese, russian, thai, italian, french, spanish, western, indian) để lint bắt nhầm ngôn ngữ.

## 3. Font tự chọn theo mood của font preset
| Chữ | đậm (bold) | tròn (round) | viết tay (hand) | thư pháp (script) | serif | hẹp |
|---|---|---|---|---|---|---|
| Hàn | Black Han Sans | Jua | Gaegu | Gaegu | Do Hyeon | Do Hyeon |
| Trung | ZCOOL KuaiLe | ZCOOL KuaiLe | Ma Shan Zheng (bút lông) | Ma Shan Zheng | Ma Shan Zheng | ZCOOL KuaiLe |
| Nhật | Dela Gothic One | Yusei Magic | Yusei Magic | Yusei Magic | Yusei Magic | Dela Gothic One |
| Nga | Russo One | Comfortaa | Neucha | Lobster | Playfair Display | Oswald |
| Thái | Itim | Mali | Sriracha | Charm | Charm | Itim |
Ép font khác: `"override": {"script_fonts": {"han": "MaShanZheng-Regular.ttf"}}`. Font CJK đã cắt gọn còn chữ thông dụng
(Trung GB2312 cấp 1, Nhật JIS cấp 1, Hàn KS X 1001); chữ hiếm tự rơi về Noto, lint báo nếu thành ô vuông.
Chữ Trung phồn thể (點心, 小籠包) có thể rơi về Noto: quán HK/Đài vẫn ưu tiên câu giản thể trong thư viện, trừ khi khách yêu cầu.

## 4. Kiểm tra tự động
- Câu ngoài thư viện -> WARN "kiểm chắc nghĩa" (`lang_lib.py check "<câu>"`). Không tự dịch khi chưa chắc.
- Từ rượu/bia ở bất kỳ ngôn ngữ nào (술, 소주, 酒, водка, вино, beer, wine, sake…) -> FAIL.
- Hơn 3 câu ngoại ngữ -> WARN. Sai ngôn ngữ so với `cuisine` -> WARN. Câu ngoại ngữ không kèm nghĩa Việt -> WARN.

## 5. Mỗi video khác mẫu (`scripts/remix.py`)
- `"variant": "auto"` (mặc định): mỗi video một biến thể riêng, ổn định khi dựng lại cùng video. Ít nhất 3 thay đổi nhìn thấy được trong:
  font tiêu đề (cùng mood hoặc mood gần: đậm ↔ hẹp ↔ tròn), màu nhấn, kiểu tiêu đề (tô màu + viền đậm / trắng viền màu /
  hộp nhãn đen hoặc màu / đổi hoa-thường / giãn chữ), chuyển động vào + nhún, nghiêng kicker; cộng cỡ ±6 % và dời khối hook ±40 px.
- Spa: chỉ đổi nhẹ (màu pastel, hoa-thường, giãn chữ, font cùng họ serif/thư pháp), không viền đậm, không hộp.
- Biến thể nào làm lỗi bố cục (đè chữ, ra ngoài vùng an toàn, rớt dòng) -> render tự thử biến thể khác (5 lần) rồi mới về preset gốc.
- `"variant": 12` chọn biến thể cụ thể (thử số khác để ra kiểu khác); `"variant": false` giữ preset gốc 1:1.
- Biến thể ghi trong `out.mp4.manifest.json` (`variant.seed`, `variant.notes`) và in ra khi dựng.
- Lint chặn chép nguyên câu từ `assets/templates/`; batch chặn 2 video giống hệt kiểu chữ (cùng preset + cùng biến thể).
- Phần engine không tự đổi được thì người dựng phải đổi: kiểu hook, thứ tự phần, bố cục chữ–món–người, meme, SFX, cảnh mở/kết.
