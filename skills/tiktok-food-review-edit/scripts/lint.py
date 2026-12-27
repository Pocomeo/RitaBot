#!/usr/bin/env python3
"""Pre-render gate: catches the small mistakes BEFORE a single frame is rendered.

render.py runs this automatically and stops on any FAIL (override only with --force
when the user explicitly accepts the problem).  Stand-alone:

  python lint.py plan.json

FAIL (blocking)                                   WARN (fix unless there is a reason)
- missing glyph / emoji -> tofu boxes             - ad-speak / slogan phrases, AI-sounding or stiff copy
  (>=2 AI phrases is a FAIL)
- font file not installed / fallback used         - too many superlatives or "!!!"
- system default font (Arial, DejaVu...)          - more than one {keyword} per caption
- banned client words, phone numbers              - captions at different heights
- grade missing or "none"                         - spacing/punctuation hygiene
- source file missing, unknown preset/role        - same footage reused
- text overlaps / outside safe zone               - reading time a bit short
- caption > 2 lines, title > 2 lines
- no hook text in the first 0.3 s, no end card
- review with no honest "minus" point (honest_review)
- text far too short to read (< 60% of needed)
"""
import json, os, re, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import textcard  # noqa: E402

W, H = 1080, 1920
SYSTEM_FONTS = ("dejavu", "arial", "roboto", "liberation", "freesans", "helvetica", "times", "calibri", "segoe")

# house rules (client + TikTok policy). (pattern, replacement hint)
BANNED = [
    (r"(?<!đánh )(?<!định )\bgiá\b(?! trị)", "viết 'rá'"), (r"\bmenu\b", "viết 'me nu'"), (r"đặt\s*bàn", "viết 'giữ chỗ'"),
    (r"\bzalo\b", "viết 'dép lào'"), (r"\brượu\b", "bỏ"), (r"\bsoju\b", "bỏ"), (r"giải\s*phẫu", "bỏ"),
    (r"phẫu\s*thuật", "bỏ (spa)"), (r"\bhotline\b", "bỏ, không hiện số"),
    (r"(?<!\d)(?:0|\+84)\d{2,3}[\s.\-]?\d{3}[\s.\-]?\d{3,4}(?!\d)", "số điện thoại: bỏ"),
    (r"chữa\s*(khỏi|dứt|trị dứt)|trị\s*dứt|vĩnh\s*viễn|100%\s*hiệu\s*quả|cam\s*kết\s*(khỏi|hiệu)", "claim y tế/spa: bỏ"),
]
# phrases that read like an ad, not like a friend talking (see caption-copywriting.md)
AD_SPEAK = [
    "tuyệt vời", "hoàn hảo", "đẳng cấp", "không thể bỏ lỡ", "không thể bỏ qua", "hãy đến ngay", "nhanh tay",
    "chất lượng hàng đầu", "hàng đầu", "số 1", "số một", "tốt nhất", "đỉnh cao", "trải nghiệm tuyệt",
    "mang đến", "mang lại cho bạn", "quý khách", "đội ngũ chuyên nghiệp", "uy tín", "giá cả phải chăng",
    "đa dạng phong phú", "thực đơn phong phú", "không gian sang trọng", "phục vụ tận tình", "chu đáo",
    "hương vị khó quên", "đậm đà khó cưỡng", "ngất ngây", "đốn tim", "ghé ngay", "còn chờ gì nữa",
    "đảm bảo", "cam kết", "100%", "siêu phẩm", "thiên đường", "bậc nhất", "tuyệt hảo",
]
MINUS_MARKERS = ["hơi ", "điểm trừ", "tiếc là", "chỉ tiếc", "nói thiệt", "nói thật", "nhược", "chưa ", "không được",
                 "hơi lâu", "phải chờ", "phải đợi", "chật", "ồn", "nóng", "mặn", "ngọt quá", "ít", "khó tìm",
                 "khó gửi xe", "nên đi sớm", "nên tránh", "lưu ý", "trừ ", "bù lại", "nhưng"]
TEXT_ROLES_READ = ("caption", "dish", "dish_desc", "subtitle", "end_line", "minus", "pov", "bubble")


def strip_markup(t):
    t = re.sub(r":[a-z]+:", "", t)
    return t.replace("{", "").replace("}", "")


def need_seconds(text):
    return 0.5 + len(strip_markup(text).replace("\n", " ")) / 22.0


def lint(plan, styles, cards, clips_info=None):
    fails, warns = [], []
    F = fails.append
    Wn = warns.append
    preset = plan.get("style", "review_bold")
    client_rules = plan.get("client_rules", True)

    if preset not in styles:
        F(f"preset '{preset}' không có trong styles.json")
    g = plan.get("grade")
    if not g or (g == "none" and not plan.get("grade_ok_none")):
        F("chưa chỉnh màu: đặt 'grade' (vd appetite_warm / spa_soft). Chỉ để 'none' khi sếp yêu cầu + 'grade_ok_none': true")

    # ---------- sources
    for i, c in enumerate(plan["clips"]):
        srcs = [c["src"]] if "src" in c else [s if isinstance(s, str) else s["src"] for s in c.get("srcs", [])]
        if c.get("meme"):
            continue
        for s in srcs:
            if not os.path.exists(s):
                F(f"clip {i}: không thấy file '{s}'")
    for i, c in enumerate(plan["clips"]):
        if c.get("meme"):
            try:
                from meme_lib import meme_info
                mi = meme_info(c["meme"])
            except SystemExit:
                mi = None
            if not mi:
                F(f"clip {i}: meme '{c['meme']}' không có trong thư viện (meme_lib.py list)")
            elif mi.get("green"):
                F(f"clip {i}: meme '{c['meme']}' là phông xanh -> dùng trong 'texts' (đè lên cảnh), không dùng làm clip")
        if c.get("meme_fx") and c["meme_fx"] not in ("freeze_zoom", "dramatic_zoom", "shake", "bw"):
            F(f"clip {i}: meme_fx '{c['meme_fx']}' không có (freeze_zoom | dramatic_zoom | shake | bw)")
    for t in plan.get("texts", []):
        if "meme" in t:
            from meme_lib import meme_info
            mi = meme_info(t["meme"])
            if not mi:
                F(f"meme '{t['meme']}' không có trong thư viện")
            elif plan.get("account") == "business" and "tự tạo" not in mi.get("license", ""):
                Wn(f"meme '{t['meme']}' chưa rõ bản quyền - tài khoản doanh nghiệp nên dùng thẻ meme tự tạo")
    n_meme = sum(1 for c in plan["clips"] if c.get("meme") or c.get("meme_fx")) + sum(1 for t in plan.get("texts", []) if "meme" in t)
    if n_meme > max(3, len(plan["clips"]) // 5):
        Wn(f"{n_meme} meme trong 1 video - nhiều quá thành loãng, 1 meme mỗi ~10 giây là vừa")
    # SFX names must exist (bundled real SFX, team library or synth kit)
    import sfx_lib
    names = [(e.get("src") or e.get("name"), "sfx") for e in plan.get("sfx", [])]
    if plan.get("intro_sfx"):
        names.append((plan["intro_sfx"], "intro_sfx"))
    for c in plan["clips"]:
        fs = c.get("food_sfx")
        for n in (fs if isinstance(fs, list) else [fs] if fs else []):
            names.append((n, "food_sfx"))
    for n, where in names:
        if n and not (os.path.exists(n) or sfx_lib.sfx_info(n)):
            F(f"{where}: không có âm thanh '{n}' (python scripts/sfx_lib.py list)")
    # footage saved from the TikTok app carries the bouncing logo + outro -> never deliver it
    if plan.get("check_tiktok_logo", True):
        try:
            import tiktok_mark
            per_file = {}
            for i, c in enumerate(plan["clips"]):
                items = [c] if "src" in c else [s if isinstance(s, dict) else {"src": s} for s in c.get("srcs", [])]
                for it in items:
                    if not it.get("src") or not os.path.exists(it["src"]):
                        continue
                    st0 = float(it.get("in", c.get("in", 0) if it is c else 0))
                    dd = float(c.get("_dur", 1.2)) * float(c.get("speed", 1))
                    n_s = max(3, min(8, int(dd / 0.25)))
                    per_file.setdefault(it["src"], []).append((i, [st0 + dd * (k + 0.5) / n_s for k in range(n_s)]))
            for src, uses in per_file.items():
                times = [t for _, ts in uses for t in ts]
                r = tiktok_mark.scan(src, times=times)
                def covered(i, pt):
                    for b in plan["clips"][i].get("blur", []):
                        bx, by, bw, bh = b["box"] if isinstance(b, dict) else b
                        if bx <= pt[0] <= bx + bw and by <= pt[1] <= by + bh:
                            return True
                    return False
                hits = [h for h in r["hits"] if not any(covered(i, h[2]) for i, ts in uses for t in ts if abs(h[0] - t) < 0.01)]
                r["hits"] = hits
                if r["hits"]:
                    bad = sorted({i for i, ts in uses for t in ts if any(abs(h[0] - t) < 0.01 for h in r["hits"])})
                    F(f"footage DÍNH LOGO TIKTOK: {os.path.basename(src)} (clip {bad}, vị trí {r['hits'][0][2]}) -> "
                      "tải bản không watermark, hoặc thêm \"blur\" đúng vùng logo, hoặc bỏ đoạn đó; nhớ cắt outro TikTok")
        except ImportError:
            Wn("thiếu numpy: không kiểm được logo TikTok trong footage")
    seen = {}
    for i, c in enumerate(plan["clips"]):
        if "src" not in c:
            continue
        key = (c["src"], round(float(c.get("in", 0))))
        if key in seen:
            Wn(f"clip {i} dùng lại đúng đoạn của clip {seen[key]} ({os.path.basename(c['src'])} @ {c.get('in', 0)}s)")
        seen[key] = i

    # ---------- every text: font, glyphs, words
    all_text = []
    for t in plan.get("texts", []):
        sp = t.get("style", preset)
        parts = [(q["role"], q["text"], q.get("override")) for p in t["block"] for q in (p["row"] if "row" in p else [p])] if "block" in t else \
                ([(t["role"], t["text"], t.get("override"))] if "role" in t and "text" in t else [])
        for role, txt, ov in parts:
            if sp not in styles or (role not in styles[sp] and textcard.ROLE_ALIAS.get(role) not in styles[sp]):
                F(f"role '{role}' không có trong preset '{sp}'")
                continue
            st = textcard.style_for(styles, sp, role, ov)
            # bố cục cân: 2 dòng lệch quá xa nhau (mẫu thật: dòng 2 / dòng 1 = 0.5–1.45, 60% dòng 2 ngắn hơn)
            plain_lines = [re.sub(r"[{}]|:[a-z_0-9]+:", "", x).strip() for x in txt.split("\n")]
            if role in ("caption", "dish_desc", "minus", "tip", "price", "pov", "subtitle") and len(plain_lines) == 2 \
                    and sum(map(len, plain_lines)) > 24 and min(map(len, plain_lines)) > 0:
                rt = len(plain_lines[1]) / len(plain_lines[0])
                if rt < 0.35 or rt > 2.2:
                    Wn(f"2 dòng lệch nhau ({len(plain_lines[0])} / {len(plain_lines[1])} ký tự): '{txt[:40]}' -> ngắt lại "
                       f"theo cụm nghĩa cho 2 dòng gần bằng nhau, dòng 2 bằng hoặc ngắn hơn (layout.md §3)")
            path, note = textcard.resolve_font(st)
            if note and not st.get("fallback"):
                F(f"lỗi font: {note} ('{txt[:30]}') - chạy setup_fonts.py hoặc đổi font")
            elif note:
                Wn(f"{note} ('{txt[:30]}')")
            if any(sf in os.path.basename(path).lower() for sf in SYSTEM_FONTS):
                F(f"font mặc định hệ thống '{os.path.basename(path)}' cho '{txt[:30]}' - phải dùng font của preset")
            if st.get("no_shadow") and textcard._luma(st.get("color", "#FFFFFF")) > 0.6 and not (st.get("bg") or st.get("line_bg")):
                F(f"chữ trắng/sáng tắt bóng (no_shadow): '{txt[:30]}' -> luật nhà: chữ trắng LUÔN có bóng đen phía sau")
            swapped = [e for e in textcard.EMOJI_MAP if e in txt]
            if swapped:
                Wn(f"emoji {' '.join(swapped)} tự đổi sang kaomoji/ký hiệu (emoji màu không vẽ được): '{txt[:30]}'")
            for code in re.findall(r":k_([a-z0-9_]+):", txt):
                if code not in textcard.cute_chars():
                    F(f"mã ký tự dễ thương ':k_{code}:' không có (xem references/cute-chars.md)")
            miss = textcard.missing_glyphs(txt, st)
            if miss is None:
                Wn("thiếu fonttools nên KHÔNG kiểm được lỗi phông: pip install fonttools")
            elif miss:
                F(f"lỗi phông: font {os.path.basename(path)} không có ký tự {''.join(miss)!r} trong '{txt[:40]}' "
                  f"(emoji/ký tự lạ sẽ thành ô vuông) -> bỏ ký tự hoặc dùng icon :pin: :clock: :star: :heart:")
            if unicodedata.normalize("NFC", txt) != txt:
                Wn(f"chữ chưa chuẩn hoá NFC (gõ dấu kiểu tổ hợp): '{txt[:30]}' - render tự sửa, nhưng nên gõ lại")
            plain = strip_markup(txt)
            if re.search(r"  +", plain) or re.search(r" [,.!?…:]", plain) or re.search(r"[,][^\s\d\n]", plain):
                Wn(f"khoảng trắng/dấu câu lệch: '{plain[:40]}'")
            if txt.count("{") > 1 and role in ("caption", "dish_desc", "minus") and " hay " not in plain.lower():
                Wn(f"nhiều hơn 1 cụm tô màu: '{plain[:40]}' (chỉ tô 1 cụm đắt nhất)")
            if role not in ("watermark",):
                all_text.append((role, txt))

    # karaoke subtitles from the voice-over count as on-screen text too
    if plan.get("karaoke"):
        import karaoke
        try:
            klines = karaoke.plan_lines(plan["karaoke"], plan)
        except Exception as e:  # noqa: BLE001
            klines = []
            F(f"karaoke: không đọc được phụ đề ({e})")
        if not klines:
            F("karaoke: không có lời (cần 'srt' từ VoiceStudio, 'script' + 'end', hoặc 'lines')")
        ky = float(plan["karaoke"].get("y", 0.655))
        if not 0.14 <= ky <= 0.74:
            F(f"karaoke y={ky} ra ngoài vùng an toàn (0.14–0.74)")
        ktext = " ".join(ln["text"] for ln in klines)
        if ktext:
            all_text.append(("karaoke", ktext))
            miss = textcard.missing_glyphs(ktext, dict(karaoke.DEFAULT_STYLE, **(plan["karaoke"].get("style") or {})))
            if miss:
                F(f"karaoke: font không có ký tự {''.join(miss)!r} trong lời thuyết minh")
    joined = "\n".join(strip_markup(t) for _, t in all_text).lower()
    try:
        import emotion
        emotion.lint(plan, joined, Wn, F)
    except ImportError:
        pass
    if client_rules:
        for pat, hint in BANNED:
            for m in re.finditer(pat, joined, flags=re.I):
                F(f"từ cấm/nhạy cảm '{m.group(0)}' -> {hint}")
    # văn AI / văn mẫu / câu rỗng / câu cứng (copy_check.py) - chữ trên video + caption đăng bài
    import copy_check
    lines = [(r, t) for r, t in all_text] + ([("post", plan["post_caption"])] if plan.get("post_caption") else [])
    cf, cw = copy_check.copy_issues(lines, plan.get("voice", "reviewer"))
    for m in cf:
        F(m)
    for m in cw:
        Wn(m)
    ads = [p for p in AD_SPEAK if p in joined]
    if ads:
        (F if len(ads) >= 3 else Wn)(f"giọng quảng cáo/sáo rỗng: {', '.join(ads)} -> viết lại như kể với bạn (caption-copywriting.md §2)")
    if joined.count("nhất") > 2:
        Wn(f"'nhất' xuất hiện {joined.count('nhất')} lần - khen quá đà, giữ tối đa 1–2")
    # ---------- copied template text (house rule: every video must differ from the samples)
    import glob as _glob
    def _txts(p):
        out = set()
        for t in p.get("texts", []):
            for q in (t.get("block") or [t]):
                for r in (q.get("row") or [q]):
                    if r.get("text") and len(strip_markup(r["text"]).strip()) > 6:
                        out.add(re.sub(r"\s+", " ", strip_markup(r["text"])).strip().lower())
        return out
    mine = _txts(plan)
    for tp in _glob.glob(os.path.join(HERE, "..", "assets", "templates", "*.json")):
        try:
            ts = _txts(json.load(open(tp, encoding="utf-8")))
        except Exception:
            continue
        same = mine & ts
        if same and len(same) >= max(2, len(ts) // 3):
            F(f"chép nguyên {len(same)} câu từ mẫu {os.path.basename(tp)} -> viết lại theo quán thật, mỗi video phải khác mẫu")
        elif same:
            Wn(f"câu giống mẫu {os.path.basename(tp)}: {', '.join(list(same)[:2])[:60]} -> viết lại cho riêng quán")

    # ---------- foreign-language accents (lang_accents.json)
    import lang_lib
    runs_all = [(r, sc) for _, t in all_text for r, sc in lang_lib.foreign_runs(t)]
    for w in lang_lib.banned(joined):
        F(f"từ rượu/bia bằng ngoại ngữ '{w}' -> bỏ (luật nhà áp dụng mọi ngôn ngữ)")
    for r, sc in dict.fromkeys(runs_all):
        if not lang_lib.known(r):
            Wn(f"câu ngoại ngữ ngoài thư viện '{r}' -> kiểm chắc nghĩa (lang_lib.py check) hoặc dùng câu có sẵn (lang_lib.py suggest)")
    if len({r for r, _ in runs_all}) > 3:
        Wn(f"{len({r for r, _ in runs_all})} câu ngoại ngữ - chỉ 1–2 câu điểm nhấn, còn lại tiếng Việt")
    if plan.get("cuisine"):
        for r, sc in runs_all:
            k = lang_lib.cuisine_of_script(sc) if sc and not sc.startswith("latin") else (sc or "")[6:]
            if k and k != plan["cuisine"]:
                Wn(f"'{r}' là tiếng {k} nhưng quán là '{plan['cuisine']}' -> dùng đúng ngôn ngữ của mô hình quán")
    plan["_foreign_runs"] = runs_all
    bangs = sum(1 for _, t in all_text if "!!" in t)
    if bangs > 2:
        Wn(f"{bangs} câu có '!!' - giảm còn 1–2 câu cảm thán")
    if plan.get("honest_review", True) and plan.get("texts"):
        has_minus = any(t.get("tone") == "minus" or t.get("role") == "minus" for t in plan["texts"]) or \
            any(m in joined for m in ("điểm trừ", "tiếc là", "hơi lâu", "phải chờ", "phải đợi", "nói thiệt", "nói thật", "lưu ý"))
        if not has_minus:
            F("review chỉ toàn khen: thêm 1 ý chê nhẹ chấp nhận được (role 'minus' hoặc 'tone':'minus'), "
              "vd 'giờ trưa lên món hơi lâu', 'trời mưa chỉ ngồi được bên trong'. Tắt bằng 'honest_review': false nếu khách không cho")

    # ---------- layout checks on rendered cards
    vis = [c for c in cards if c["role"] not in ("watermark", "decor")]
    for c in vis:
        x0, y0, x1, y1 = c.get("box") or (c["cx"] - c["w"] / 2, c["cy"] - c["h"] / 2, c["cx"] + c["w"] / 2, c["cy"] + c["h"] / 2)
        if y1 > 1450 or y0 < 200 or x0 < 60 or x1 > 1020 or (x1 > W * 0.88 and y1 > H * 0.48):
            if not c.get("allow_offsafe"):
                F(f"chữ ra ngoài vùng an toàn (x {x0:.0f}-{x1:.0f}, y {y0:.0f}-{y1:.0f}): '{c['text'][:30]}' -> chỉnh y/x hoặc size")
        n_par = c.get("text", "").count("\n") + 1
        if c.get("lines", 1) > n_par and "\n" in c.get("text", "") and c["role"] in ("caption", "dish_desc", "minus", "subtitle", "end_line"):
            Wn(f"dòng tự ngắt bị rớt chữ (mồ côi): '{c['text'][:40]}' -> rút gọn dòng đó")
        if c.get("lines", 1) > 2 and c["role"] in ("caption", "dish_desc", "minus", "dish"):
            F(f"caption {c['lines']} dòng (tối đa 2): '{c['text'][:40]}' -> rút gọn câu")
        if c.get("lines", 1) > 2 and c["role"] in ("title", "end_title"):
            F(f"tiêu đề {c['lines']} dòng: '{c['text'][:30]}' -> rút gọn tên hoặc giảm size")
        d = c["end"] - c["start"]
        # same text continued on the next shot (e.g. moved into a split_band) counts as one read
        for o in vis:
            if o is not c and o.get("text") == c.get("text") and abs(o["start"] - c["end"]) < 0.1:
                d += o["end"] - o["start"]
            if o is not c and o.get("text") == c.get("text") and abs(o["end"] - c["start"]) < 0.1:
                d = 99
        if c["role"] in TEXT_ROLES_READ and c.get("text"):
            need = min(need_seconds(c["text"]), 4.0)
            if d < need * 0.6:
                F(f"chữ hiện {d:.1f}s, cần ~{need:.1f}s mới đọc kịp: '{c['text'][:40]}' -> kéo dài qua thêm cảnh hoặc rút gọn")
            elif d + 0.05 < need:
                Wn(f"chữ hiện {d:.1f}s < {need:.1f}s: '{c['text'][:40]}'")
    for i in range(len(vis)):
        a = vis[i]
        for b in vis[i + 1:]:
            if min(a["end"], b["end"]) - max(a["start"], b["start"]) <= 0.05:
                continue
            if {a["role"], b["role"]} == {"dish", "dish_desc"} or a.get("image") or b.get("image"):
                continue
            ab = a.get("box") or (a["cx"] - a["w"] / 2, a["cy"] - a["h"] / 2, a["cx"] + a["w"] / 2, a["cy"] + a["h"] / 2)
            bb = b.get("box") or (b["cx"] - b["w"] / 2, b["cy"] - b["h"] / 2, b["cx"] + b["w"] / 2, b["cy"] + b["h"] / 2)
            gap = 8  # px of air required between two texts
            if ab[0] < bb[2] + gap and bb[0] < ab[2] + gap and ab[1] < bb[3] + gap and bb[1] < ab[3] + gap:
                F(f"chữ đè chữ {max(a['start'], b['start']):.2f}-{min(a['end'], b['end']):.2f}s: '{a['text'][:25]}' / '{b['text'][:25]}'")
    # green-screen meme cards put big text at ~0.38 H (+ y offset): nothing else may sit there meanwhile
    from_render = plan.get("_meme_windows", [])
    for (ms, me, my0, my1, mid) in from_render:
        for c in vis:
            if min(me, c["end"]) - max(ms, c["start"]) <= 0.05:
                continue
            b = c.get("box")
            if b and b[1] < my1 and my0 < b[3]:
                F(f"meme '{mid}' ({ms:.1f}-{me:.1f}s) đè lên chữ '{c['text'][:30]}' -> cho chữ kết thúc trước meme hoặc dời meme (y)")
    # a foreign line must have its Vietnamese meaning on screen at the same time (or right after)
    import lang_lib
    for c in vis:
        txt = strip_markup(c.get("text", ""))
        runs = lang_lib.foreign_runs(txt)
        if not runs or c["role"] in ("end_title",):
            continue
        rest = txt
        for r, _ in runs:
            rest = rest.replace(r, "")
        if re.search(r"[a-zà-ỹđ]{2,}", rest.lower()):
            continue  # already mixed with Vietnamese
        if not any(o is not c and min(o["end"], c["end"] + 1.0) - max(o["start"], c["start"]) > 0.3
                   and not lang_lib.foreign_runs(strip_markup(o.get("text", ""))) for o in vis):
            Wn(f"câu ngoại ngữ '{txt[:25]}' đứng một mình -> thêm nghĩa tiếng Việt cùng lúc (dòng dưới hoặc caption)")
    caps = sorted({round(c["cy"] / H, 2) for c in vis if c["role"] == "caption" and not c.get("custom_y")})
    if len(caps) > 2:
        Wn(f"caption nằm ở {len(caps)} độ cao khác nhau {caps} - giữ 1 vị trí cho cả video")
    if vis:
        if min(c["start"] for c in vis) > 0.3:
            F("không có chữ hook ở 0–0.3s: frame đầu phải có tiêu đề/hook")
        if not plan.get("no_end_card") and not any(c["role"] in ("end_title", "end_line") for c in vis):
            F("thiếu end card (tên + :pin: địa chỉ + :clock: giờ). Bỏ qua bằng 'no_end_card': true nếu sếp yêu cầu")
    return fails, warns


def report(fails, warns, title="LINT"):
    for m in fails:
        print(f"  [FAIL] {m}")
    for m in warns:
        print(f"  [WARN] {m}")
    print(f"  {title}: {'FAIL' if fails else 'PASS'} ({len(fails)} lỗi chặn, {len(warns)} cảnh báo)")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    import render  # noqa: E402
    sys.argv = [sys.argv[0], sys.argv[1], "--lint-only"]
    render.main()
