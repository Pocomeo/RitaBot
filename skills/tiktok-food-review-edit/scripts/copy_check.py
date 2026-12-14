#!/usr/bin/env python3
"""Chấm câu chữ: có giống NGƯỜI THẬT nói không, hay nghe như quảng cáo / AI / văn mẫu.

  python copy_check.py "Hương vị tuyệt vời hòa quyện tinh tế" "Sốt sệt bám từng sợi mì"
  python copy_check.py --voice quan plan.json        (chấm mọi chữ + post_caption trong plan)
  python copy_check.py --voice reviewer -f captions.txt   (mỗi dòng 1 câu: caption đăng bài, kịch bản VO...)

voice: "reviewer" (người đi ăn kể lại: tui/mình), "quan" (quán tự review: quán mình/tụi mình/nhà mình)
       hoặc "thuyet_minh" (giọng kể chuyện/thuyết minh hậu trường, gọi người xem là "bạn").
lint.py gọi copy_issues() cho mọi video; render chặn khi chữ nghe quá giả (FAIL), nhắc khi hơi cứng (WARN).
Cách sửa: references/caption-copywriting.md §0–§3.
"""
import json, re, sys

# văn AI / văn mẫu: nghe "đẹp" nhưng không ai nói vậy ngoài đời -> FAIL từ 2 cụm
AI_SPEAK = [
    "hành trình", "khám phá", "đánh thức vị giác", "bùng nổ vị giác", "vị giác", "hòa quyện", "hoà quyện", "tinh tế",
    "tuyệt tác", "nâng tầm", "trải nghiệm ẩm thực", "điểm đến lý tưởng", "điểm đến", "thiên đường ẩm thực",
    "lựa chọn hoàn hảo", "lựa chọn lý tưởng", "sự kết hợp hoàn hảo", "kết hợp hài hòa", "kết hợp hài hoà", "hài hòa", "hài hoà",
    "xứng đáng", "chắc chắn sẽ", "hãy cùng", "cùng mình khám phá", "mang đậm", "đậm đà bản sắc", "níu chân",
    "say lòng", "làm say", "không thể cưỡng", "khó cưỡng", "một lần thử là nhớ", "nhớ mãi không quên", "tràn đầy",
    "mãn nhãn", "thực khách", "quý vị", "không gian ấm cúng", "ấm cúng và", "thưởng thức trọn vẹn", "trọn vẹn",
    "đậm chất", "tinh hoa", "nghệ thuật ẩm thực", "bản giao hưởng", "vũ điệu", "thăng hoa", "chinh phục",
    "ghi điểm", "gây ấn tượng mạnh", "để lại ấn tượng", "ấn tượng khó phai", "đỉnh của chóp", "không làm bạn thất vọng",
    "sẽ không làm", "đáng để thử", "đáng thử một lần", "một trải nghiệm", "trải nghiệm đáng nhớ", "góc nhỏ bình yên",
    "chốn bình yên", "giữa lòng sài gòn", "giữa lòng thành phố", "nhịp sống hối hả", "xua tan", "đánh thức",
    "tận hưởng", "thỏa mãn", "thoả mãn", "chiều lòng", "mọi giác quan", "từng giác quan", "đa dạng các món",
    "được chế biến từ", "được làm từ những", "nguyên liệu tươi ngon", "tươi ngon nhất", "đậm đà hương vị",
    "hương vị đặc trưng", "hương vị độc đáo", "độc đáo", "không gian thoáng đãng", "view cực chill", "decor xinh xắn",
]
# nối câu kiểu văn viết / bài báo -> WARN
STIFF = [
    "bên cạnh đó", "ngoài ra", "không chỉ", "mà còn", "đặc biệt là", "thật sự là một", "là một trong những",
    "mang lại", "mang đến", "với sự", "nhằm", "vô cùng", "hết sức", "cực kỳ hấp dẫn", "rất đáng", "vì vậy",
    "do đó", "tuy nhiên", "nhìn chung", "tóm lại", "có thể nói", "phải nói rằng", "không thể không nhắc",
    "chúng tôi", "quý khách", "bạn sẽ được", "bạn sẽ có", "đến với", "tọa lạc", "toạ lạc", "sở hữu",
]
# chữ chung chung, không có thông tin -> câu chỉ gồm toàn mấy chữ này là câu rỗng
VAGUE = {"ngon", "rất", "quá", "cực", "siêu", "đẹp", "xinh", "chất", "lượng", "chất lượng", "tuyệt", "vời", "ổn",
         "xịn", "hấp", "dẫn", "hấp dẫn", "tốt", "nhiều", "đa", "dạng", "món", "không", "gian", "không gian", "phục",
         "vụ", "là", "và", "thì", "cũng", "lắm", "nha", "nè", "luôn", "mà", "có", "rất", "đỉnh", "ok", "oke",
         "xuất", "sắc", "hoàn", "hảo", "quán", "này", "ở", "đây", "với", "cho", "của", "được", "giá", "rá", "hợp", "lý"}
PRAISE = re.compile(r"(?<!\w)(ngon|đẹp|xịn|chất lượng|tuyệt|hấp dẫn|ấm cúng|đa dạng|phong phú|sang|chill|ổn áp|đỉnh|xuất sắc)(?!\w)", re.I)
# dấu hiệu "người thật nói": trợ từ, khẩu ngữ, ngôi kể
SPOKEN = ["nha", "nè", "á", "hen", "luôn", "thiệt", "xỉu", "khum", "thui", "nhen", "ha", "đó", "nhé", "nghen", "ta",
          "trời", "chời", "ê", "ủa", "à", "nhỉ", "hông", "hổng", "nữa", "xíu", "tui", "mình", "tụi mình", "quán mình",
          "nhà mình", "2 đứa", "đứa bạn", "mấy bà", "mọi người", ":))", "..", "~", "?"]
# dấu hiệu cụ thể: giác quan, con số, so sánh, thời gian, người thật
CONCRETE = re.compile(r"\d|giòn|béo|ngậy|thấm|sệt|dai|mềm|mọng|cay|chua|ngọt|mặn|đậm|nhạt|thơm|nóng|lạnh|tan|"
                      r"sần sật|rộp|húp|cắn|nhai|chấm|cuốn|gắp|bóc|nướng|xèo|kéo|chảy|tô|chén|đĩa|miếng|sợi|lát|"
                      r"to bằng|cỡ|như|kiểu|tưởng|ai dè|đứa|anh|chị|cô|chú|bé|bàn|ghế|hẻm|tầng|cửa sổ|đèn|"
                      r"sáng|trưa|chiều|tối|đêm|cuối tuần|mưa|nắng|phút|tiếng|giờ|h\b|lần|no|đói|thèm|"
                      r"chờ|đợi|refill|free|tặng|xu\b|k\b|\{", re.I)


def _norm(t):
    t = re.sub(r":[a-z_0-9]+:", " ", t or "")
    return re.sub(r"\s+", " ", t.replace("{", "").replace("}", "").replace("\n", " ")).strip()


def copy_issues(lines, voice="reviewer", roles=None):
    """lines: list of str (or (role, text)). -> (fails, warns) in Vietnamese"""
    fails, warns = [], []
    items = [x if isinstance(x, tuple) else ("caption", x) for x in lines]
    texts = [(r or "caption", _norm(t)) for r, t in items if _norm(t)]
    low_all = "\n".join(t.lower() for _, t in texts)
    ai = sorted({p for p in AI_SPEAK if re.search(r"(?<!\w)" + re.escape(p) + r"(?!\w)", low_all)})
    if ai:
        msg = (f"nghe như văn AI/văn mẫu: {', '.join(ai[:6])} -> viết như nhắn cho bạn: nói chi tiết thật "
               f"(miếng thịt dày cỡ nào, sốt sệt ra sao, ai ngồi cùng) thay vì tính từ đẹp (caption-copywriting.md §0b)")
        (fails if len(ai) >= 2 else warns).append(msg)
    stiff = sorted({p for p in STIFF if re.search(r"(?<!\w)" + re.escape(p) + r"(?!\w)", low_all)})
    if voice == "thuyet_minh":  # narrator voice: story connectors are part of the style, only the ad words stay banned
        stiff = [p for p in stiff if p in ("chúng tôi", "quý khách", "bạn sẽ được", "bạn sẽ có", "tọa lạc", "toạ lạc", "sở hữu")]
        vo = " ".join(t for r, t in texts if r in ("karaoke", "vo"))
        if len(vo) > 200:
            if not re.search(r"\d|một|hai|ba|mười|trăm|nghìn|ngàn|chục|cân|ký", vo.lower()):
                warns.append("thuyết minh thiếu con số cụ thể (giá, cân, giờ, số tô/ngày) -> thêm 1–2 con số làm điểm tựa")
            if not re.search(r"(?<!\w)(như|giống như|giống|tưởng|tưởng chừng|ngược lại|trong khi|còn ở đây)(?!\w)", vo.lower()):
                warns.append("thuyết minh thiếu minh hoạ/so sánh/tương phản (như, giống như, tưởng chừng… thực ra, trong khi… thì) "
                             "-> xem caption-copywriting.md §13–§14")
    if stiff:
        warns.append(f"nối câu kiểu văn viết: {', '.join(stiff[:5])} -> bỏ từ nối, tách câu ngắn, nói như người thật")
    if voice == "quan" and re.search(r"(?<!\w)(tui|tớ)(?!\w)", low_all):
        warns.append("giọng quán tự review mà xưng 'tui' -> dùng 'quán mình', 'tụi mình', 'nhà mình'")
    if voice == "reviewer" and re.search(r"quán (chúng )?(tôi|mình) (xin|hân hạnh|rất vui)", low_all):
        warns.append("giọng người review mà nói như chủ quán -> kể trải nghiệm của mình")
    read = [(r, t) for r, t in texts if r in ("caption", "dish_desc", "minus", "subtitle", "pov", "bubble", "post")
            or (r in ("karaoke", "vo") and voice != "thuyet_minh")]
    for r, t in read:
        words = re.findall(r"[^\W\d_]+", t.lower())
        if 2 <= len(words) and all(w in VAGUE for w in words):
            warns.append(f"câu rỗng, không có thông tin: '{t[:40]}' -> thêm 1 chi tiết thật (vị, con số, so sánh, ai ăn cùng)")
        elif len(words) >= 4 and PRAISE.search(t) and not CONCRETE.search(t) and \
                not any(re.search(r"(?<![\w])" + re.escape(x) + r"(?![\w])", t.lower()) for x in SPOKEN):
            warns.append(f"câu chung chung: '{t[:40]}' -> thêm chi tiết giác quan/con số/so sánh đời thường")
        if len(t) > 70 and r in ("caption", "dish_desc", "minus", "pov", "bubble"):
            warns.append(f"câu dài như văn viết ({len(t)} ký tự): '{t[:40]}' -> cắt còn 1 ý")
        if t.count(",") >= 3:
            warns.append(f"liệt kê dồn dập: '{t[:40]}' -> chọn 1 điểm đắt nhất")
    if len(read) >= 4 and voice != "thuyet_minh":
        spoken = sum(1 for _, t in read if any((s in t) if not s[0].isalnum() else
                                               re.search(r"(?<![\w])" + re.escape(s) + r"(?![\w])", t.lower()) for s in SPOKEN))
        if spoken == 0:
            warns.append("cả video không có câu nào giọng nói chuyện (nha, nè, á, luôn, tui/mình, câu hỏi…) -> nghe cứng như thông báo")
        heads = [t.split()[0].lower() for _, t in read if t.split()]
        for h in set(heads):
            if heads.count(h) >= 3 and h not in ("tui", "mình") and not h.startswith("{") and h != "tên":
                warns.append(f"{heads.count(h)} câu cùng mở đầu bằng '{h}' -> đổi nhịp câu cho tự nhiên")
        adj = re.findall(r"(?<!\w)(ngon|đẹp|xịn|chất lượng|tuyệt)(?!\w)", low_all)
        if len(adj) >= 5:
            warns.append(f"khen chung {len(adj)} lần (ngon/đẹp/xịn...) -> đổi bớt thành chi tiết cụ thể")
    return fails, warns


def _from_plan(p):
    out = []
    for t in p.get("texts", []):
        for q in (t.get("block") or [t]):
            for r in (q.get("row") or [q]):
                if r.get("text") and r.get("role") not in ("watermark",):
                    out.append((r.get("role", "caption"), r["text"]))
    if p.get("post_caption"):
        out.append(("post", p["post_caption"]))
    return out


def main():
    args = sys.argv[1:]
    voice = "reviewer"
    if "--voice" in args:
        i = args.index("--voice"); voice = args[i + 1]; del args[i:i + 2]
    lines = []
    if "-f" in args:
        i = args.index("-f"); lines = [l.strip() for l in open(args[i + 1], encoding="utf-8") if l.strip()]; del args[i:i + 2]
    for a in args:
        if a.endswith(".json"):
            p = json.load(open(a, encoding="utf-8"))
            voice = p.get("voice", voice)
            lines += _from_plan(p)
        else:
            lines.append(a)
    if not lines:
        raise SystemExit(__doc__)
    f, w = copy_issues(lines, voice)
    for m in f:
        print("  [FAIL]", m)
    for m in w:
        print("  [WARN]", m)
    print("  KẾT QUẢ:", "FAIL - viết lại" if f else ("ổn, xem lại các WARN" if w else "PASS - nghe như người thật"))
    raise SystemExit(1 if f else 0)


if __name__ == "__main__":
    main()
