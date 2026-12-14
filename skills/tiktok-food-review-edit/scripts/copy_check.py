#!/usr/bin/env python3
"""Chấm câu chữ: có giống NGƯỜI THẬT nói không, hay nghe như quảng cáo / AI / văn mẫu.

  python copy_check.py "Hương vị tuyệt vời hòa quyện tinh tế" "Sốt sệt bám từng sợi mì"
  python copy_check.py --voice quan plan.json        (chấm mọi chữ + post_caption trong plan)
  python copy_check.py --voice reviewer -f captions.txt   (mỗi dòng 1 câu: caption đăng bài, kịch bản VO...)
  python copy_check.py --cuon -f kichban.txt              (chấm ĐỘ CUỐN lời voice: 12 kỹ thuật, voice-script-writing.md)

voice: "reviewer" (người đi ăn kể lại: tui/mình), "quan" (quán tự review: quán mình/tụi mình/nhà mình)
       hoặc "thuyet_minh" (giọng kể chuyện/thuyết minh hậu trường, gọi người xem là "bạn").
lint.py gọi copy_issues() cho mọi video; render chặn khi chữ nghe quá giả (FAIL), nhắc khi hơi cứng (WARN).
Cách sửa: references/caption-copywriting.md §0–§3.
"""
import json, re, sys

# văn AI / văn mẫu: nghe "đẹp" nhưng không ai nói vậy ngoài đời -> FAIL từ 2 cụm
AI_SPEAK = [
    "hành trình", "khám phá", "đánh thức vị giác", "bùng nổ vị giác", "hòa quyện", "hoà quyện", "tinh tế",
    "tuyệt tác", "nâng tầm", "trải nghiệm ẩm thực", "điểm đến lý tưởng", "điểm đến", "thiên đường ẩm thực",
    "lựa chọn hoàn hảo", "lựa chọn lý tưởng", "sự kết hợp hoàn hảo", "kết hợp hài hòa", "kết hợp hài hoà", "hài hòa", "hài hoà",
    "xứng đáng", "chắc chắn sẽ", "hãy cùng", "cùng mình khám phá", "đậm đà bản sắc", "níu chân",
    "say lòng", "làm say", "không thể cưỡng", "khó cưỡng", "một lần thử là nhớ", "nhớ mãi không quên", "tràn đầy",
    "mãn nhãn", "thực khách", "quý vị", "ấm cúng và", "thưởng thức trọn vẹn", "trọn vẹn",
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
          "nhà mình", "2 đứa", "đứa bạn", "mấy bà", "mọi người", ":))", "..", "~", "?",
          "lắm", "lun", "siu", "thoi", "okela", "chời", "kkk", "dzô", ">.<", "!!!", "@@"]
ELONG = re.compile(r"([^\W\d_])\1+(?!\w)")   # nèee, luônnn, xỉuuu = giọng nói thật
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
    texts_raw = [(r or "caption", re.sub(r":[a-z_0-9]+:", " ", t or "").replace("{", "").replace("}", "")) for r, t in items]
    low_all = "\n".join(t.lower() for _, t in texts)
    ai = sorted({p for p in AI_SPEAK if re.search(r"(?<!\w)" + re.escape(p) + r"(?!\w)", low_all)})
    if ai:
        msg = (f"nghe như văn AI/văn mẫu: {', '.join(ai[:6])} -> viết như nhắn cho bạn: nói chi tiết thật "
               f"(miếng thịt dày cỡ nào, sốt sệt ra sao, ai ngồi cùng) thay vì tính từ đẹp (caption-copywriting.md §0b)")
        (fails if len(ai) >= 2 else warns).append(msg)
    stiff = sorted({p for p in STIFF if re.search(r"(?<!\w)" + re.escape(p) + r"(?!\w)", low_all)})
    vo_all = " ".join(t for r, t in texts if r in ("karaoke", "vo"))
    if len(vo_all) > 250:
        sc, rows = cuon_report(vo_all)
        if sc < 6:
            miss = [n for n, ok, _ in rows if not ok][:4]
            warns.append(f"lời voice chưa cuốn ({sc}/12 kỹ thuật): thiếu {', '.join(miss)} -> voice-script-writing.md §2–§3")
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
        elif len(words) >= 4 and PRAISE.search(t) and not CONCRETE.search(t) and not ELONG.search(t) and \
                not any(re.search(r"(?<![\w])" + re.escape(x) + r"(?![\w])", t.lower()) for x in SPOKEN):
            warns.append(f"câu chung chung: '{t[:40]}' -> thêm chi tiết giác quan/con số/so sánh đời thường")
        if len(t) > 95 and r in ("caption", "dish_desc", "minus", "pov", "bubble"):
            warns.append(f"câu dài như văn viết ({len(t)} ký tự): '{t[:40]}' -> cắt còn 1 ý")
        if t.count(",") >= 3 and r not in ("vo", "karaoke"):
            warns.append(f"liệt kê dồn dập: '{t[:40]}' -> chọn 1 điểm đắt nhất")
    if len(read) >= 4 and voice != "thuyet_minh":
        spoken = sum(1 for _, t in read if ELONG.search(t) or any((s in t) if not s[0].isalnum() else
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
    # so với CHỮ THẬT của 14 video mẫu (text_corpus.py): độ dài, ngắt dòng, nhồi trợ từ, văn sến, thiếu con số
    if voice != "thuyet_minh":
        try:
            import text_corpus
            mf, mw = text_corpus.mau_issues(texts_raw)
            fails += mf; warns += mw
        except FileNotFoundError:
            pass
    return fails, warns


# ---------------------------------------------------------------- độ cuốn của lời voice (voice-script-writing.md)
NUMW = r"(\d|một|hai|ba|bốn|năm|sáu|bảy|tám|chín|mười|trăm|nghìn|ngàn|chục|cân|ký|gram|phút|tiếng|giờ)"
TECHNIQUES = [
    ("mở bằng nghịch lý có số", lambda t, f: bool(re.search(NUMW, f)) and bool(re.search(r"(?<!\w)(nhưng|vậy mà|thế mà|mà lại)(?!\w)", f)),
     "câu mở: <số tiền/thời gian> chưa chắc đủ <việc bình thường>. Nhưng ở đây, với số ấy, bạn lại có…"),
    ("hình ảnh kiểm được", lambda t, f: bool(re.search(r"(đến|tới) mức|to bằng|bằng cả|che khuất|không thấy", t)),
     "…nhiều đến mức gần như <hình ảnh nhìn thấy được>"),
    ("chuẩn thông thường + tương phản", lambda t, f: bool(re.search(r"nơi khác|thường thì|thường thấy|người ta hay|còn ở đây|còn quán này|ngược lại|trong khi", t)),
     "Ở những nơi khác, người ta… Còn ở đây thì làm ngược lại:…"),
    ("con số cụ thể (≥2)", lambda t, f: len(re.findall(r"(?<!\w)" + NUMW + r"(?!\w)|\d+", t)) >= 2,
     "mỗi ngày <số>, mỗi phần có tới hơn <số>, hầm <số> tiếng (số THẬT)"),
    ("bằng chứng xã hội", lambda t, f: bool(re.search(r"chẳng trách|khách quen|người dân|dân văn phòng|xếp hàng|hết (sớm|nồi|hàng)|nhắc tên|kín lịch|quay lại", t)),
     "Chẳng trách <ai đó> <xếp hàng / hết sớm / nhắc tên>"),
    ("bản lề mở vòng mới", lambda t, f: bool(re.search(r"không chỉ nằm ở|điểm đặc biệt|ít ai (thấy|biết|ngờ)|hoá ra|hóa ra|bí mật", t)),
     "Nhưng điểm đặc biệt không chỉ nằm ở <điều vừa nói>"),
    ("nhân quả dạy người xem", lambda t, f: bool(re.search(r"muốn [^.]{0,60}(trước hết|phải)", t)),
     "Muốn <kết quả>, trước hết phải <công đoạn>"),
    ("tưởng chừng… thực ra", lambda t, f: bool(re.search(r"tưởng (chừng|như)|thực ra|thật ra", t)),
     "Thao tác tưởng chừng đơn giản này thực ra lại <quyết định gì>"),
    ("so sánh đời thường", lambda t, f: bool(re.search(r"(?<!\w)(giống như|như (một|đang|cái|con|bó|đám|cánh|chính))(?!\w)", t)),
     "<điều lạ>, giống như <thứ ai cũng thấy hằng ngày>"),
    ("nối nhịp liên tục", lambda t, f: len(re.findall(r"đầu tiên|trước hết|sau khi|ngay sau đó|đến lượt|lập tức|chẳng mấy chốc|vẫn chưa hết|cuối cùng", t)) >= 2,
     "Đầu tiên… Nhưng đến lượt… lập tức… Chẳng mấy chốc… vẫn chưa hết, ngay sau đó…"),
    ("động từ mạnh / từ láy", lambda t, f: len(re.findall(r"(?<!\w)(chất|rắc|rưới|chan|nắm|giật|tách|xé|vò|đập dập|hầm|ninh|liu riu|đảo|lật|ép|quết|cuộn|nhồi|khò|ấn|day|miết|"
                                                       r"sạch bong|trong veo|vàng ruộm|giòn rụm|mềm rục|béo ngậy|thơm lừng|hôi hổi|đỏ au|óng ánh|đi .{1,6} lại|qua .{1,6} lại)(?!\w)", t)) >= 3,
     "dùng động từ chính xác (nắm, giật mạnh, vò, hầm, đảo) + 1 từ láy chốt kết quả (sạch bong, vàng ruộm)"),
    ("câu ngắn chốt", lambda t, f: any(1 <= len(x.split()) <= 8 for x in re.split(r"[.!?…]+", t) if x.strip()),
     "sau 2 câu dài, chốt bằng 1 câu ≤8 chữ: 'Mỗi tô có tới hơn một cân hải sản.'"),
]


def cuon_report(text):
    """-> (score, [(name, ok, hint)]) for a voice script"""
    t = re.sub(r"\s+", " ", (text or "").lower())
    first = " ".join(re.split(r"(?<=[.!?…])\s+", t)[:2])
    rows = [(n, bool(fn(t, first)), h) for n, fn, h in TECHNIQUES]
    return sum(ok for _, ok, _ in rows), rows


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
    args = [a for a in sys.argv[1:] if a != "--cuon"]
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
    if "--cuon" in sys.argv:
        lines = [("vo", x) if isinstance(x, str) else x for x in lines]
        txt = " ".join(t if isinstance(t, str) else t[1] for t in lines)
        sc, rows = cuon_report(txt)
        for n, ok, h in rows:
            print(f"  {'[x]' if ok else '[ ]'} {n}" + ("" if ok else f"  -> {h}"))
        print(f"  ĐỘ CUỐN: {sc}/12 (kịch bản ≥60 s nên ≥8, video 30 s nên ≥5) - voice-script-writing.md")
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
