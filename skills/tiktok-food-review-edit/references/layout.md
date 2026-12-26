# Bố cục đẹp, cân đối (đo từ 14 video mẫu, ưu tiên 6 video nhiều view nhất)

## 1. Bố cục khung (đo pixel trên khung hình thật, 251 khối chữ)

| Thành phần | Vị trí dọc (tâm, theo chiều cao khung) | Độ rộng khối chữ | Ghi chú |
|---|---|---|---|
| Caption / mẹo / rá | **0,19–0,30**, trung vị **0,24** | 55–80% khung, trung vị 71% | luôn căn giữa ngang (tâm x = 0,50) |
| Khối hook | 0,18–0,45, trung vị 0,33 | 85% | đè lên cảnh rộng (quán, bàn), không đè lên món cận |
| Tên món (nhãn) | ngay trên hoặc cạnh món nó gọi tên (0,14–0,68) | 15–65% | uốn theo vành tô / đặt nghiêng theo khay |
| Mô tả món | dưới tên món, hoặc 0,6–0,67 khi là phụ đề lời nói | 66% | |
| Khung cuối (end card) | 0,18–0,60, trung vị 0,32 | 79% | |

**Quy luật chung của video top:**
1. **Món chiếm 2/3 dưới khung, chữ nằm ở 1/3 trên, trong khoảng trống phía trên món.** Gặp các khoảng trống như tường, bàn, khói, góc tối, chữ không che phần đắt của món.
2. **Cùng một độ cao suốt video.** Mắt người xem quen chỗ đọc. Kênh @utcungdidau đặt mọi caption ở ~0,22; @didingaichi ở ~0,23.
3. **Căn giữa, 2 dòng, khối chữ rộng ~70% khung.** Không để chữ sát mép.
4. **Chữ to vừa**, nhỏ hơn hook nhiều. Chữ chỉ là phụ đề cho món, không đè món.
5. **Nhãn món gắn vào món:** đặt ngay trên nồi, uốn theo vành đĩa (v09 "Canh Sườn Bò", v10 "cơm lươn"). Khi đó caption vẫn ở chỗ cũ, không nhảy theo nhãn.

## 2. Tự động trong render (`"layout": "auto"`, mặc định, trừ preset spa)

`render.py` lấy khung giữa của từng clip, đo độ "bận" của từng dải ngang (cạnh + độ bão hoà màu, tức là món ăn), rồi:
- **Chọn 1 độ cao chung** cho mọi caption, mẹo, rá, điểm trừ: dải trống nhất trong vùng 0,13–0,39, ưu tiên gần 0,23 như mẫu.
- **Dời nhẹ (tối đa ±0,1)** riêng cảnh nào bận đúng ở độ cao đó.
- Không đụng hook, khung cuối, nhãn món, và chữ đã đặt `"y"` riêng. `"layout": "fixed"` thì dùng y của preset.
- Log ghi: `bố cục: caption đặt ở y=0.19 (khoảng trống phía trên món); 1 cảnh bận ... -> dời nhẹ`. Manifest có `_layout`.

**Quay footage hợp bố cục:** đặt món ở nửa dưới khung, chừa khoảng trống phía trên. Nếu món chiếm kín khung thì dùng `"focus": [0.5, 0.65]` để cắt lệch xuống.

## 3. Ngắt dòng cân (lint kiểm)

- Mẫu thật: dòng 2 / dòng 1 = **0,5–1,45** (80% câu); **60% câu có dòng 2 ngắn hơn**. Khối chữ trông như hình thang ngược, chắc và gọn.
- Ngắt theo **cụm nghĩa**, không cắt giữa cụm. Ví dụ: "Da heo chấm với / bột đậu nành & tương đậu", không phải "Da heo chấm với bột / đậu nành".
- Lint cảnh báo khi 2 dòng lệch quá xa (tỉ lệ < 0,35 hoặc > 2,2) mà câu dài hơn 24 ký tự.
  Ví dụ: "Mình vừa tìm được một quán Hàn này / ở Quận 7" → "Mình vừa tìm được / một quán Hàn ở Quận 7".

## 4. Cân đối trong khung (tự soát khi xem `*_text_check.jpg`)
- Tâm khối chữ nằm trên trục giữa. Nếu món lệch hẳn 1 bên thì món bên trái, chữ vẫn giữa; không dồn cả hai về một phía.
- Khoảng cách chữ tới mép trên ≥ 9% (vùng ứng dụng TikTok).
- Hai chữ cùng lúc (tên món + mô tả) cách nhau ≥ 1/2 chiều cao chữ; collision check của render sẽ báo.
- Một lúc tối đa 2 khối chữ, cộng watermark.
