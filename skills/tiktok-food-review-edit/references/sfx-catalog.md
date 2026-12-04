# SFX — hiệu ứng âm thanh cho video đồ ăn

Thứ tự tìm âm thanh (render.py tự làm): file đường dẫn -> **SFX thật đi kèm skill** (`assets/sfx/`) ->
**thư viện team** (`~/CyHub-SFX`, biến `TFE_SFX_LIB`) -> bộ tự tổng hợp (`make_sfx.py`).
Xem tất cả: `python scripts/sfx_lib.py list` · nghe thử cả bộ: `python scripts/sfx_lib.py preview nghe_thu.wav`.

## 1. SFX thật đang trend (đi kèm skill)
Tách từ video tổng hợp "hiệu ứng âm thanh review đồ ăn" (@kieneditcuong; âm gốc từ thư viện TikTok/CapCut).
Đã cắt sạch, fade 8 ms/60 ms, 48 kHz stereo, đỉnh -1,5 dBFS. `gain_db` = mức gợi ý khi trộn.

| Tên | Âm | Dùng khi | gain |
|---|---|---|---|
| `intro_trend` | **âm mở đầu đang trend** (3,2 s, nhịp dồn) | 0 s của MỌI video food: `"intro_sfx": "intro_trend"` | -6 |
| `intro_pop` | pop chuyển cảnh | tự chèn ở lần cắt đầu tiên sau intro (~3 s); hoặc khi nhãn món bật ra | -8 |
| `bite_crunch_1` | cắn giòn ngắn | răng chạm miếng giòn: gà rán, bánh tráng, da heo quay, snack | -6 |
| `bite_crunch_2` | cắn giòn rụm dài | cắn + nhai 1 nhịp: bánh mì, chả giò, tempura | -6 |
| `slurp_noodles` | húp mì/sợi | gắp sợi, húp phở, hủ tiếu, ramen, mì cay | -3 |
| `chew` | nhai | reaction đang nhai, cận miệng | -3 |
| `drink_straw` | hút ống hút | trà sữa, nước ép, cà phê đá | -4 |
| `drink_slurp_straw` | hút cạn ly "rột rột" | cuối ly, hút trân châu (hài) | -8 |
| `deep_fry` | chiên xèo xèo | chiên, nướng, áp chảo, lẩu sôi (cảnh dài: đặt 2 lần nối nhau) | -4 |
| `snack_bag_open` | xé gói snack | xé gói, mở hộp, mở túi giao hàng | -4 |
| `snack_bag_crinkle` | sột soạt túi | lục túi, bốc snack, khui hộp | -6 |

Bản quyền: là âm của thư viện TikTok/CapCut. Dùng trong video edit bình thường; tài khoản doanh nghiệp muốn chắc chắn
thì khi đăng có thể chọn lại đúng âm đó trong thư viện Commercial của CapCut/TikTok.

## 2. Cách gắn trong plan
```jsonc
{
  "intro_sfx": "intro_trend",            // âm mở đầu trend ở 0 s (+ intro_pop tự động ở lần cắt đầu sau 2,4 s)
                                         // có intro_sfx thì bỏ whoosh+boom của title (khỏi chồng tiếng)
  "clips": [
    {"src": "ga_ran_can.mp4", "beats": 2, "food_sfx": "bite_crunch_1", "food_sfx_at": 0.35},  // giây trong clip lúc răng chạm
    {"src": "hu_tieu_gap.mp4", "beats": 3, "food_sfx": "slurp_noodles"},
    {"src": "bep_chien.mp4", "beats": 4, "food_sfx": ["deep_fry", "deep_fry"], "food_sfx_at": [0.0, 2.6]},
    {"src": "tra_sua.mp4", "beats": 2, "food_sfx": "drink_straw", "food_sfx_gain_db": -6}
  ],
  "sfx": [{"name": "snack_bag_open", "at": "c9+0.2"}]   // đặt tay bất kỳ SFX nào, gain mặc định lấy từ catalog
}
```

## 3. Luật dùng (để không bị "ồn" và giả)
- Âm thức ăn phải **khớp hình**: chỉ gắn khi trong cảnh thật sự có cắn/húp/hút/chiên. Đặt `food_sfx_at` đúng frame chạm
  (xem contact sheet của `analyze_clips.py`, hoặc preview).
- Nếu footage đã có tiếng thật rõ (xèo xèo thật, giòn thật) -> ưu tiên tiếng thật (`audio_db` -6), SFX chỉ để tăng nhẹ (gain thấp hơn 4–6 dB).
- Tối đa 1 SFX ăn uống mỗi cảnh, 4–6 cái mỗi video 30 s. Không chồng với VO đang nói câu quan trọng.
- `intro_trend` là âm 3 giây có nhịp: khi sếp gắn trending sound trong app, để intro ở -8…-10 dB cho khỏi đá nhau.
- Spa: không dùng âm ăn uống; dùng `sparkle`, `swoosh_s`, tiếng nước thật.

## 4. Thêm SFX mới từ video sếp gửi (làm mỗi khi có video tổng hợp âm thanh mới)
1. `python scripts/sfx_lib.py split video.mp4 --out sfx_cuts/` -> cắt theo khoảng lặng, ra `seg_XX_<thời gian>.wav` + `spectrum.png`.
2. Xem khung hình video tại từng mốc (tên âm thường hiện trên màn hình) để đặt tên đúng.
3. `python scripts/sfx_lib.py add sfx_cuts/seg_03_....wav --name crunch_chips --cat ăn --use "cắn snack" --gain -6`
   (hoặc `add video.mp4 --start 3.86 --end 4.20 --name ...`). Âm vào thư viện team, dùng được ngay bằng tên.
4. Âm dùng cho mọi video về sau nên đưa vào `assets/sfx/` + `catalog.json` của skill rồi đóng gói lại skill.
