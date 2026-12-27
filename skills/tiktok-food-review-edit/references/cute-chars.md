# Ký tự dễ thương (kaomoji + ký hiệu) để trang trí video

54 mẫu đã kiểm: mọi ký tự đều có font vẽ được (engine tự lấy font phụ cho từng ký tự: Thái, Ả Rập, Gujarati,
Georgia, Lào, Yi, Vai, ký hiệu toán…), dấu ghép (•́ •̀) dính đúng vào ký tự, không hiện ô vuông hay vòng chấm.
Xem nhanh: `assets/cute_chars_sheet.jpg`. Danh sách máy đọc: `assets/cute_chars.json`.

## Cách dùng
- Gõ thẳng ký tự vào text, hoặc gõ mã ngắn `:k_<tên>:` — vd `"Bò viên ngon nèee :k_ngon:"` -> "Bò viên ngon nèee (っ˘ڡ˘ς)".
- Mã sai -> lint chặn. Ký tự lạ ngoài danh sách vẫn dùng được nếu có font vẽ; không có -> lint báo lỗi phông.
- **Emoji màu (😋🔥❤️) vẫn KHÔNG dùng** — thay bằng kaomoji/ký hiệu ở đây.

## Luật đặt (để dễ thương chứ không rối)
- Tối đa **1 kaomoji mỗi khối chữ**, 3–5 kaomoji cả video. Ký hiệu lấp lánh nhỏ (✧ ⋆ ˚) thì rắc thoải mái quanh tiêu đề.
- Kaomoji đặt **cuối câu** hoặc **làm dòng kicker riêng trên tiêu đề** (kiểu "ฅ^•ﻌ•^ฅ / SÀI GÒN"). Không chen giữa câu.
- Hợp cảm xúc của cảnh: món ngon -> `:k_ngon:` `:k_vui2:` `:k_yeu2:`; bất ngờ phần to -> `:k_ngac_nhien:`;
  chê nhẹ / trời mưa / chờ lâu -> `:k_buon:` `:k_khoc:`; đồ nóng -> `:k_nong_hoi:`; kết video -> `:k_vay_tay:`.
- Muốn kaomoji tự chuyển động: đặt làm text riêng với `"idle": ["float"]` hoặc `["twinkle"]` (nhấp nháy), `"anim": "pop"`.
- Viền tên món: `:k_vien1:` hai bên, hoặc khung `【Mì lạnh】`; chấm điểm: `★★★★☆`; checklist: `✓ ngon ✓ rẻ ✗ chỗ ngồi`.
- Spa / cafe: ưu tiên `:k_hoa:` `:k_yeu3:` `:k_tim_canh:` `:k_hoa_set:`; quán nướng/quán Hàn: `:k_gau:` `:k_phan_khich:` `:k_chien:`.

## Danh sách
| Mã | Ký tự | Nhóm | Dùng khi |
|---|---|---|---|
| `:k_meo:` | ฅ^•ﻌ•^ฅ | động vật | mèo giơ tay - hook dễ thương, câu hỏi |
| `:k_meo2:` | (=^･ω･^=) | động vật | mèo cười - quán dễ thương, đồ ngọt |
| `:k_meo3:` | ₍^. .^₎⟆ | động vật | mèo ngồi - góc nhỏ chill, cafe |
| `:k_meo4:` | /ᐠ｡ꞈ｡ᐟ\ | động vật | mèo lười - 'lười nấu nên đi ăn' |
| `:k_gau:` | ʕ•ᴥ•ʔ | động vật | gấu - quán Hàn, đồ ăn ngọt |
| `:k_gau_om:` | ʕっ•ᴥ•ʔっ | động vật | gấu ôm - 'ôm hết về', món ngon muốn mang về |
| `:k_tho:` | ૮ ˶ᵔ ᵕ ᵔ˶ ა | động vật | thỏ híp mắt cười - món ngon, hài lòng |
| `:k_tho2:` | ૮₍ ˶•⤙•˶ ₎ა | động vật | thỏ chu môi - đáng yêu, tiếc vì hết món |
| `:k_cun:` | ૮ ・ﻌ・ა | động vật | cún - quán thú cưng, cute |
| `:k_cun2:` | U・ᴥ・U | động vật | cún vẫy - chào, mở đầu |
| `:k_vui:` | (◕‿◕) | vui | cười nhẹ |
| `:k_vui2:` | (˶ᵔ ᵕ ᵔ˶) | vui | cười híp mắt - ngon, mãn nguyện |
| `:k_phan_khich:` | (≧▽≦) | vui | phấn khích - món ra bàn |
| `:k_hoan_ho:` | ٩(◕‿◕)۶ | vui | hoan hô - tìm được quán ngon |
| `:k_phep_thuat:` | (ﾉ◕ヮ◕)ﾉ*:･ﾟ✧ | vui | tung phép - reveal món, khui hộp |
| `:k_vay_tay:` | ヽ(•‿•)ノ | vui | vẫy tay - chào/kết video |
| `:k_hoa:` | (✿◠‿◠) | vui | dịu dàng - cafe, tráng miệng, spa |
| `:k_quyet_tam:` | (๑˃ᴗ˂)ﻭ | vui | quyết tâm - 'chiến thôi', ăn hết |
| `:k_cuoi_tit:` | (˶˃ ᵕ ˂˶) | vui | cười tít mắt |
| `:k_yeu:` | (♡˙︶˙♡) | yêu | mê món này |
| `:k_yeu2:` | (｡♥‿♥｡) | yêu | mắt tim - money shot |
| `:k_om_yeu:` | (づ｡◕‿‿◕｡)づ | yêu | ôm - quán cưng, muốn quay lại |
| `:k_yeu3:` | (*˘︶˘*).｡.:*♡ | yêu | say đắm - cảnh thưởng thức, spa thư giãn |
| `:k_ngon:` | (っ˘ڡ˘ς) | ăn uống | liếm mép - NGON, đặt cạnh tên món |
| `:k_ngon2:` | (๑´ڡ`๑) | ăn uống | thòm thèm - món sắp ăn |
| `:k_nong_hoi:` | ( ˘▽˘)っ♨ | ăn uống | đồ nóng hổi - lẩu, canh, mì |
| `:k_bay_lap_lanh:` | ଘ(੭ˊᵕˋ)੭* ✩‧₊˚ | ăn uống | bay lên vì ngon - cắn miếng đầu |
| `:k_ngac_nhien:` | (⊙_⊙) | bất ngờ | ngạc nhiên - phần ăn to |
| `:k_soc:` | Σ(°△°｜｜｜) | bất ngờ | sốc - lộ rá, hết món |
| `:k_hoang:` | (°ロ°) ! | bất ngờ | hoảng - cay quá |
| `:k_khoc:` | (╥﹏╥) | buồn/ngại | khóc - hết món, chờ lâu (chê nhẹ) |
| `:k_buon:` | (｡•́︿•̀｡) | buồn/ngại | buồn - điểm trừ nhỏ, trời mưa |
| `:k_ngai:` | (⁄ ⁄•⁄ω⁄•⁄ ⁄) | buồn/ngại | ngại ngùng - quay lén, ăn nhiều |
| `:k_manh_me:` | ᕦ(ò_óˇ)ᕤ | năng lượng | no căng sức - món nhiều đạm, gym |
| `:k_chien:` | (ง •̀_•́)ง | năng lượng | chiến - thử thách ăn cay, ăn hết |
| `:k_sao1:` | ✧˖° | lấp lánh | rắc quanh tiêu đề |
| `:k_sao2:` | ⋆｡˚ | lấp lánh | rắc quanh tiêu đề |
| `:k_vien1:` | ˚₊‧꒰ა ☆ ໒꒱ ‧₊˚ | lấp lánh | viền 2 bên tên quán / tên món |
| `:k_sao3:` | ✩°｡⋆ | lấp lánh | đuôi câu |
| `:k_sao4:` | ⋆˙⟡ | lấp lánh | đuôi câu |
| `:k_sao5:` | ･ﾟ✧ | lấp lánh | đuôi câu |
| `:k_sao6:` | ⊹ ˖ ⋆ | lấp lánh | rắc nhỏ |
| `:k_tim_canh:` | ˚ʚ♡ɞ˚ | lấp lánh | tim có cánh - quán hẹn hò |
| `:k_sao7:` | ⋆⭒˚.⋆ | lấp lánh | đuôi câu |
| `:k_hoa_set:` | ✿ ❀ ❁ ꕤ | ký hiệu | hoa - cafe, spa, tráng miệng |
| `:k_tim_set:` | ♡ ❤ ♥ ❥ | ký hiệu | tim |
| `:k_sao_set:` | ☆ ★ ✦ ✧ ✩ ✪ | ký hiệu | sao - chấm điểm ★★★★☆ |
| `:k_nhac:` | ♪ ♫ ♬ | ký hiệu | nhạc - quán có nhạc sống, chill |
| `:k_troi:` | ☁ ☀ ☾ ☼ | ký hiệu | thời tiết - 'trời mưa', 'tối nay' |
| `:k_rac:` | ⊹ ⁺ ₊ ˚ ｡ ﾟ | ký hiệu | bụi lấp lánh |
| `:k_mui_ten:` | → ⇢ ➜ ➺ | ký hiệu | chỉ vào món / địa chỉ |
| `:k_ngoac:` | 「 」 『 』 【 】 | ký hiệu | đóng khung tên món: 【Mì lạnh】 |
| `:k_tick:` | ✓ ✔ ✗ | ký hiệu | checklist: ✓ ngon ✓ rẻ ✗ chỗ ngồi |
| `:k_but:` | 𓂃 ✍ | ký hiệu | ghi chú / note |
