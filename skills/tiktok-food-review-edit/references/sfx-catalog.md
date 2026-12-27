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

## 6. Foley đồ ăn + bộ âm CUTE (tự tổng hợp, `make_foley.py`, mỗi âm 3 biến thể)
Âm tổng hợp theo mô hình vật lý: bọt nước Minnaert, va chạm mode, chuỗi nứt. Không bản quyền, tự sinh lần đầu.
Danh sách đầy đủ kèm từ khoá tự chọn: `python scripts/make_foley.py --list` · `python scripts/sfx_lib.py list --cat cute`.

| Nhóm | Âm |
|---|---|
| Nấu | `boil` lẩu sôi · `sauce` rưới sốt sệt/phô mai · `sizzle_pour` thả thịt lên vỉ xèo bùng · `wok_toss` đảo chảo · `steam` mở nắp xửng · `chop` / `chop_fast` dao thớt · `egg_crack` đập trứng |
| Ăn | `crack` bẻ càng cua, tách vỏ tôm/ốc · `crispy` cắn giòn (dự phòng) · `clink` muỗng chạm chén · `chopsticks` đũa |
| Uống | `pour` rót trà · `ice` đá rơi vào ly · `fizz` soda xì · `can_open` khui lon nước ngọt · `stir_cup` khuấy cà phê · `gulp` uống ực |
| Cute | `cute_pop` `squeak` (chít chít) `twinkle` (hộp nhạc) `xylo_up` / `xylo_down` `heart_pop` `bell_cute` `boing_cute` `ting` `nom_nom` `pew_tiny` `yay_chime` `wobble` (flan, thạch rung rinh) `bubble_trail` `stretch` (kéo phô mai, mochi) |

**Tự chọn foley theo món** (`"auto_food_sfx": "auto"`, mặc định; preset spa thì tắt): render đọc chữ đang hiện trên clip, cùng `tags` / `action` / tên file của clip, rồi gắn âm khớp.
- Ví dụ: "lẩu" → `boil`, "sốt / phô mai" → `sauce`, "cua / ốc / tôm" → `crack`, "trà sữa / cà phê" → `ice`, "nướng / ba chỉ" → `sizzle_pour`, "flan / mochi" → `wobble`.
- Giới hạn: tối đa 1 âm cho mỗi 2 clip, 1 âm không quá 2 lần, ưu tiên âm chưa dùng.
- Clip có `food_sfx` riêng thì giữ nguyên; muốn tắt cho 1 clip thì đặt `"food_sfx": false`.

**Preset cute** (`cute_hand`, `C_cute_arc`, `pastel_pop`, `sparkle_float`, `I_doodle`, `D_vibe_hand`, hoặc đặt `"sfx_theme": "cute"`): âm UI tự đổi sang bộ cute.
- pop → `cute_pop`, whoosh → `pew_tiny`, chuyển đoạn → `bubble_trail`, boom ở hook → `heart_pop`, ding / kaching → `bell_cute`.
- Muốn tắt thì đặt `"sfx_theme": "normal"`.

## 7. Ghép SFX + meme kiểu dân edit chuyên (`"sfx_style": "pro"`, mặc định)
Đo trên 14 video mẫu (tách phần âm xung kích bằng HPSS, so với điểm cắt cảnh và lúc chữ hiện):
- **Không phải cảnh nào cũng có âm.** Chỉ 5–47% điểm cắt có tiếng "hit" trong ±90 ms, nhiều video gần bằng mức ngẫu nhiên. Người làm chuyên chỉ đặt âm ở **khoảnh khắc có nghĩa**: hook, món đầu tiên xuất hiện, động tác thật (rưới, bẻ, cắn, rót), meme, khung cuối.
- **Âm chữ (pop) thưa:** chỉ 6–45% lần chữ hiện có pop. Video top (v03) có khoảng 1 pop trên 2 caption.
- **Video càng nhiều view càng ít âm UI,** nhường chỗ cho tiếng món thật và giọng.

Render tự áp các luật này:
1. **Tầng ưu tiên:** `sfx` viết tay trong plan > meme / foley món / hook / ding cuối > whoosh chuyển đoạn > pop / ting của chữ.
2. **Mật độ:**
   - âm UI cách nhau ≥ 2,2 s;
   - mọi âm cách nhau ≥ 0,35 s (trừ combo whoosh + boom ở hook);
   - trung bình ≤ 1 âm mỗi 1,4 s;
   - cùng 1 âm cách nhau ≥ 0,6 s.
3. **Meme phải "đắt":**
   - trong 4 s quanh âm meme hoặc clip meme video thì không có pop/ting;
   - 2 âm meme cách nhau ≥ 6 s;
   - clip meme video giữ âm gốc của nó.
4. **Không lặp y chang:** mỗi lần dùng lại 1 âm sẽ xoay biến thể (`~2`, `~3`) và lệch cao độ ±4%.
5. Manifest ghi danh sách âm cuối cùng (`sfx`) để soát. Muốn tự đặt hết thì để `"sfx_style": "manual"`.

Ghép meme đúng nhịp:
- âm meme vào **đúng frame punchline** (chữ chê, giá bất ngờ, vẻ mặt), không đặt trước;
- whoosh chuyển cảnh đặt **0,05–0,1 s trước** điểm cắt;
- foley món đặt **0,1–0,2 s sau** khi cảnh bắt đầu, lúc động tác thật xảy ra (`food_sfx_at`).
