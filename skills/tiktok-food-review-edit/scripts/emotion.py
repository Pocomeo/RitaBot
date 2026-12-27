"""Lớp cảm xúc cho video (học từ cách dựng phóng sự cưới / vlog kể chuyện).

Ý chính: người xem nhớ CẢM GIÁC chứ không nhớ danh sách món. Một video có cảm xúc cần
  1. một câu chuyện nhỏ (vì sao đến, mong đợi gì, khoảnh khắc nào làm mình "à" lên, mình thấy sao);
  2. MỘT khoảnh khắc chính được cho thời gian thở: chậm lại, im các âm trang trí, để tiếng thật
     (tiếng cười, tiếng xèo, tiếng "ngon quá") nổi lên;
  3. nhịp lặng trước cao trào: âm nền hạ xuống ~0,3 s ngay trước khoảnh khắc -> khoảnh khắc "đắt" hơn;
  4. phản ứng thật của người (mặt, tay, ánh mắt) giữ lâu hơn cảnh món;
  5. cái kết lắng xuống (mờ dần, giữ khung cuối), không cắt cụt.

Dùng trong plan:
  "emotion": {"arc": "am_ap"}                      // am_ap | bat_ngo | hoai_niem | hao_huc | cam_dong | null
  clip: "moment": true | "slow" | "breath" | "react"
     slow   = chậm 0,6–0,8x (tùy fps nguồn) + đẩy máy nhẹ + tiếng thật +4 dB + không SFX trang trí
     breath = như slow nhưng giữ tốc độ thật (cho cảnh có lời nói, tiếng cười)
     react  = cảnh phản ứng mặt người: tiếng thật +5 dB, máy đứng yên, không SFX
     true   = engine tự chọn: có người nói/cười -> breath, cảnh món -> slow
Không đổi thời lượng clip (chữ vẫn khớp thời gian), không thêm nhạc nền (luật CY HUB).
"""
import json
import subprocess

ARCS = {
    # grade nhẹ thêm, move mặc định, có mờ dần cuối không, độ thưa SFX (giây tối thiểu giữa 2 âm UI)
    "am_ap":     {"desc": "ấm áp, gia đình, quán quen, hẹn hò", "move": "push_in", "fade_end": True, "ui_gap": 3.0,
                  "grade_add": "colorbalance=rm=0.03:gm=0.01:bm=-0.03"},
    "bat_ngo":   {"desc": "bất ngờ, reveal món, giá rẻ khó tin", "move": "push_in", "fade_end": False, "ui_gap": 2.2,
                  "grade_add": None},
    "hoai_niem": {"desc": "hoài niệm, quán lâu năm, món tuổi thơ", "move": "pull_out", "fade_end": True, "ui_gap": 3.5,
                  "grade_add": "eq=saturation=0.9,colorbalance=rh=0.03:bh=-0.03,noise=alls=5:allf=t"},
    "hao_huc":   {"desc": "hào hứng, khai trương, đi chơi cùng hội bạn", "move": "push_in", "fade_end": False, "ui_gap": 2.2,
                  "grade_add": None},
    "cam_dong":  {"desc": "cảm động, câu chuyện chủ quán, khách nói thật lòng", "move": "push_in", "fade_end": True,
                  "ui_gap": 4.0, "grade_add": "eq=saturation=0.94"},
}

FEELING_WORDS = (
    "thương", "nhớ", "ấm", "vui", "thích", "mê", "thấy", "tự nhiên", "nhẹ lòng", "bất ngờ", "không ngờ", "nổi da gà",
    "cười", "xúc động", "rưng rưng", "hạnh phúc", "yên", "chill", "đã ghê", "đã quá", "sướng", "nhớ hoài", "lần đầu",
    "hồi nhỏ", "ngày xưa", "mẹ", "ba", "bà", "ông", "bạn thân", "người yêu", "cả nhà", "vì sao", "tại sao",
)


def _fps(src):
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=avg_frame_rate",
                              "-of", "json", src], capture_output=True, text=True, timeout=30).stdout
        n, d = json.loads(out)["streams"][0]["avg_frame_rate"].split("/")
        return float(n) / float(d or 1)
    except Exception:  # noqa: BLE001
        return 30.0


def _has_voice_hint(c):
    s = " ".join(str(c.get(k, "")) for k in ("tags", "action", "src")).lower()
    return any(w in s for w in ("noi", "nói", "cuoi", "cười", "talk", "react", "mat", "mặt", "face", "khach", "khách"))


def apply(plan):
    """sửa plan tại chỗ trước khi dựng; in ra mọi thay đổi. Trả về danh sách cửa sổ 'khoảnh khắc' [(start, end)]."""
    emo = plan.get("emotion") or {}
    arc = ARCS.get(emo.get("arc")) if isinstance(emo, dict) else None
    clips = plan.get("clips", [])
    moments = []
    for i, c in enumerate(clips):
        m = c.get("moment")
        if not m or c.get("meme") or c.get("layout"):
            continue
        if m is True:
            m = "breath" if _has_voice_hint(c) else "slow"
        c["_moment"] = m
        if m == "slow" and "speed" not in c and c.get("src"):
            fps = _fps(c["src"])
            c["speed"] = 0.6 if fps >= 50 else 0.8          # nguồn 30 fps chậm quá 0,8x sẽ giật
            print(f"  cảm xúc: clip {i} quay chậm {c['speed']}x (nguồn {fps:.0f} fps)")
        if m in ("slow", "breath", "react"):
            c["audio_db"] = float(c.get("audio_db", 0) or 0) + (5 if m == "react" else 4)
            c.setdefault("move", "none" if m == "react" else "push_in")
        # nhịp lặng: clip ngay trước khoảnh khắc hạ âm 0,3 s cuối
        if i > 0 and not clips[i - 1].get("meme"):
            clips[i - 1].setdefault("audio_fade_out", 0.3)
        moments.append(i)
    if arc:
        plan.setdefault("default_move", arc["move"])
        if arc["fade_end"] and clips:
            clips[-1].setdefault("fade_out", True)
        if arc.get("grade_add"):
            plan["_emotion_grade_add"] = arc["grade_add"]
        plan.setdefault("_ui_gap", arc["ui_gap"])
        print(f"  cảm xúc: mạch '{emo.get('arc')}' ({arc['desc']}), {len(moments)} khoảnh khắc chính")
    return moments


def moment_windows(plan):
    return [(c["_start"], c["_start"] + c["_dur"]) for c in plan.get("clips", []) if c.get("_moment") and "_start" in c]


def quiet_sfx(plan, events):
    """trong khoảnh khắc chính: bỏ mọi âm trang trí (UI/chuyển cảnh/foley tự gắn), chỉ giữ lệnh sfx sếp ghi tay"""
    win = moment_windows(plan)
    if not win:
        return events
    keep = []
    for e in events:
        at = e.get("at", 0)
        inside = any(a - 0.25 <= at <= b for a, b in win)
        if inside and not e.get("_explicit"):
            continue
        keep.append(e)
    dropped = len(events) - len(keep)
    if dropped:
        print(f"  cảm xúc: tắt {dropped} âm trang trí trong khoảnh khắc chính (để tiếng thật nổi lên)")
    return keep


def lint(plan, joined_text, W, F):
    """cảnh báo khi video chỉ liệt kê món, không có nhịp cảm xúc"""
    if plan.get("emotion") is False or str(plan.get("style", "")).startswith("meme"):
        return
    import re
    t = joined_text.lower()
    t = re.sub(r"hai bà trưng|bà chiểu|bà hạt|bà huyện|ông lãnh|bà điểm", " ", t)   # tên đường/địa danh
    feel = [w for w in FEELING_WORDS if re.search(r"(?<!\w)" + re.escape(w) + r"(?!\w)", t)]
    has_moment = any(c.get("moment") for c in plan.get("clips", []))
    if not feel:
        W("chữ chưa có câu nào nói CẢM GIÁC (chỉ tả món/giá) -> thêm 1 câu thật lòng ngôi thứ nhất, vd "
          "'ăn miếng đầu tự nhiên nhớ đồ mẹ nấu', 'không ngờ quán nhỏ mà ấm vậy' (xem references/emotion.md)")
    if not has_moment and len(plan.get("clips", [])) >= 6:
        W("chưa có khoảnh khắc chính: đánh dấu 1 clip đẹp nhất (cắn, rưới sốt, phản ứng mặt) bằng \"moment\": true "
          "để engine cho nó thở (chậm lại, tiếng thật, tắt âm trang trí)")
    if len([c for c in plan.get("clips", []) if c.get("moment")]) > 3:
        W("quá 3 khoảnh khắc chính -> cái gì cũng 'đặc biệt' thì không còn đặc biệt, giữ 1–2")
