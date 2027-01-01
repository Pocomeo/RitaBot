#!/usr/bin/env python3
"""Render one TikTok-style text card (transparent PNG) with Vietnamese-safe fonts.

Markup inside `text`:
  {chu}        -> keyword in the style's highlight colour (hl)
  \\n          -> forced line break (otherwise auto-wrap to max_w)
  :pin: :clock: :star: :heart: :spark:  -> small vector icons (no emoji font needed)

Style keys (see assets/styles.json): font, fallback, weight, size, color, hl, upper,
tracking, stroke [w, colour], shadow [dx, dy, blur, opacity, colour], line_gap,
max_w, arc (degrees of bend, + = smile-down arch), rotate, jitter (px bounce per
letter, handwritten feel), sparkles, star_doodles, opacity, first_letter_font,
first_letter_scale, bg (pill/box behind text: [colour, opacity, radius, pad]).

CLI quick test:
  python textcard.py --style review_bold --role title --text "XIAO GE HOTPOT" -o t.png
"""
import argparse, json, math, os, random, re, unicodedata
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
FONT_DIRS = [os.path.join(SKILL, "assets", "fonts"), os.path.expanduser("~/.cache/tiktok-food-review-edit/fonts")]
ICONS = {":pin:": "pin", ":clock:": "clock", ":star:": "star", ":heart:": "heart", ":spark:": "spark",
         ":leaf:": "leaf", ":dot:": "dot"}
_font_cache = {}


def _luma(h):
    h = h.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return (0.299 * r + 0.587 * g + 0.114 * b) / 255


def hex2rgb(h, a=255):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def find_font(name):
    for d in FONT_DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    return None


def resolve_font(st, name=None):
    """-> (path actually used, note). note is '' when the intended font was found."""
    name = name or st.get("font")
    path = find_font(name) if name else None
    if path:
        return path, ""
    if st.get("fallback") and find_font(st["fallback"]):
        return find_font(st["fallback"]), f"font '{name}' not installed -> fallback '{st['fallback']}'"
    return find_font("BeVietnamPro-Bold.ttf"), f"font '{name}' not installed -> emergency fallback BeVietnamPro-Bold"


_cmap_cache = {}


# per-character fallback for symbols the main font lacks (kaomoji ฅ^•ﻌ•^ฅ, ✧ ♡ ★, Thai, Arabic forms)
FALLBACK_CHAIN = ["NotoSansSymbols2-Regular.ttf", "NotoSans-VF.ttf", "DejaVuSans-Bold.ttf", "NotoSansMath-Regular.ttf",
                  "NotoSansThai-VF.ttf", "NotoSansArabic-VF.ttf", "NotoSansGujarati-VF.ttf", "NotoSansGurmukhi-VF.ttf",
                  "NotoSansOriya-VF.ttf", "NotoSansGeorgian-VF.ttf", "NotoSansLao-VF.ttf", "NotoSansYi-Regular.ttf",
                  "NotoSansVai-Regular.ttf", "NotoSansCanadianAboriginal-VF.ttf", "NotoSansEgyptianHieroglyphs-Regular.ttf",
                  "BeVietnamPro-Bold.ttf", "NotoSansKR-VF.ttf", "NotoSansSC-VF.ttf", "NotoSansJP-VF.ttf"]


def _cmap(path):
    if path not in _cmap_cache:
        try:
            from fontTools.ttLib import TTFont
            _cmap_cache[path] = set(TTFont(path, fontNumber=0, lazy=True).getBestCmap().keys())
        except Exception:
            _cmap_cache[path] = None
    return _cmap_cache[path]


# --- foreign-language accent lines (Hàn / Trung / Nhật / Nga / Thái): each script gets a DISPLAY font that
# matches the mood of the role font, instead of plain Noto. Vietnamese/Latin letters keep the role font.
SCRIPT_FONTS = {
    "hangul":   {"bold": "BlackHanSans-Regular.ttf", "round": "Jua-Regular.ttf", "hand": "Gaegu-Bold.ttf",
                 "script": "Gaegu-Bold.ttf", "serif": "DoHyeon-Regular.ttf", "condensed": "DoHyeon-Regular.ttf"},
    "han":      {"bold": "ZCOOLKuaiLe-Regular.ttf", "round": "ZCOOLKuaiLe-Regular.ttf", "hand": "MaShanZheng-Regular.ttf",
                 "script": "MaShanZheng-Regular.ttf", "serif": "MaShanZheng-Regular.ttf", "condensed": "ZCOOLKuaiLe-Regular.ttf"},
    "kana":     {"bold": "DelaGothicOne-Regular.ttf", "round": "YuseiMagic-Regular.ttf", "hand": "YuseiMagic-Regular.ttf",
                 "script": "YuseiMagic-Regular.ttf", "serif": "YuseiMagic-Regular.ttf", "condensed": "DelaGothicOne-Regular.ttf"},
    "cyrillic": {"bold": "RussoOne-Regular.ttf", "round": "Comfortaa-VF.ttf", "hand": "Neucha.ttf",
                 "script": "Lobster-Regular.ttf", "serif": "PlayfairDisplay-VF.ttf", "condensed": "Oswald-VF.ttf"},
    "thai":     {"bold": "Itim-Regular.ttf", "round": "Mali-Bold.ttf", "hand": "Sriracha-Regular.ttf",
                 "script": "Charm-Regular.ttf", "serif": "Charm-Regular.ttf", "condensed": "Itim-Regular.ttf"},
}
FONT_MOOD = {}
for _m, _names in {
    "hand": "Mali Itim Pangolin PatrickHand Gaegu Sriracha Neucha YuseiMagic MaShanZheng",
    "script": "Pacifico Lobster DancingScript GreatVibes Allura AlexBrush Charm Ephesis PinyonScript ImperialScript",
    "serif": "Playfair Lora Cormorant Prata",
    "round": "Baloo Nunito Quicksand Comfortaa Coiny Grandstander PaytoneOne Sigmar Jua ZCOOLKuaiLe MavenPro",
    "condensed": "Anton Oswald BarlowCondensed DoHyeon",
}.items():
    for _n in _names.split():
        FONT_MOOD[_n] = _m


def font_mood(name):
    for k, m in FONT_MOOD.items():
        if (name or "").startswith(k):
            return m
    return "bold"


def script_of(ch):
    o = ord(ch[0])
    if 0xAC00 <= o <= 0xD7A3 or 0x1100 <= o <= 0x11FF or 0x3130 <= o <= 0x318F:
        return "hangul"
    if 0x3040 <= o <= 0x30FF:
        return "kana"
    if 0x4E00 <= o <= 0x9FFF or 0x3400 <= o <= 0x4DBF:
        return "han"
    if 0x0400 <= o <= 0x04FF:
        return "cyrillic"
    if 0x0E00 <= o <= 0x0E7F:
        return "thai"
    return None


def script_font_path(ch, st, text=""):
    """display font for a foreign-script char, or None. Japanese text: kanji use the Japanese font too."""
    sc = script_of(ch)
    if not sc:
        return None
    if sc == "han" and any(script_of(c) == "kana" for c in text):
        sc = "kana"
    want = (st.get("script_fonts") or {}).get(sc) or SCRIPT_FONTS[sc][font_mood(st.get("font"))]
    p = find_font(want)
    if p and _cmap(p) and all(ord(x) in _cmap(p) for x in ch):
        return p
    return None


def fallback_path(ch):
    """first fallback font that has EVERY code point of ch (a char or a char + combining marks)"""
    for name in FALLBACK_CHAIN:
        p = find_font(name)
        if p and _cmap(p) and all(ord(x) in _cmap(p) for x in ch):
            return p
    if len(ch) > 1:
        return fallback_path(ch[0])
    return None


_CUTE = None


def cute_chars():
    """{id: text} of the cute-character library (assets/cute_chars.json)"""
    global _CUTE
    if _CUTE is None:
        try:
            with open(os.path.join(SKILL, "assets", "cute_chars.json"), encoding="utf-8") as f:
                _CUTE = {it["id"]: it["text"] for it in json.load(f)["items"]}
        except Exception:
            _CUTE = {}
    return _CUTE


# colour emoji cannot be drawn by any font -> swap the common ones for a kaomoji/symbol with the same feeling
EMOJI_MAP = {"😋": "(っ˘ڡ˘ς)", "🤤": "(๑´ڡ`๑)", "😍": "(｡♥‿♥｡)", "🥰": "(♡˙︶˙♡)", "😘": "(˘ ³˘)♡", "😚": "(˘ ³˘)♡",
             "😭": "(╥﹏╥)", "🥲": "(｡•́︿•̀｡)", "😢": "(｡•́︿•̀｡)", "😱": "Σ(°△°|||)", "😳": "(⊙_⊙)", "😮": "(⊙_⊙)",
             "😆": "(≧▽≦)", "😂": "(≧▽≦)", "🤣": "(≧▽≦)", "😁": "(˶˃ ᵕ ˂˶)", "😊": "(˶ᵔ ᵕ ᵔ˶)", "☺️": "(˶ᵔ ᵕ ᵔ˶)",
             "🙂": "(◕‿◕)", "😉": "(◕‿-)", "🥺": "(｡•́︿•̀｡)", "😤": "(ง •̀_•́)ง", "💪": "ᕦ(ò_óˇ)ᕤ", "👋": "ヽ(•‿•)ノ",
             "❤️": "♡", "❤": "♡", "💕": "♡♡", "💖": "♡", "💗": "♡", "🧡": "♡", "💛": "♡", "🤍": "♡",
             "✨": "✧˖°", "⭐": "★", "🌟": "✦", "🔥": "✦", "💯": "✓", "👍": "✓", "✅": "✓", "❌": "✗",
             "📍": ":pin:", "⏰": ":clock:", "🕒": ":clock:", "🌸": "✿", "🌷": "❀", "🍀": "ꕤ", "☁️": "☁", "🌙": "☾",
             "🎵": "♪", "🎶": "♫", "👉": "➜", "➡️": "➜", "🍃": ":leaf:", "🌿": ":leaf:"}


def expand_emoji(text):
    for e, k in EMOJI_MAP.items():
        if e in text:
            text = text.replace(e, k)
    return text


def expand_cute(text):
    """:k_meo: -> ฅ^•ﻌ•^ฅ  (unknown codes are left as-is so lint can report them); common emoji -> kaomoji"""
    text = expand_emoji(text)
    if ":k_" not in text:
        return text
    lib = cute_chars()
    return re.sub(r":k_([a-z0-9_]+):", lambda m: lib.get(m.group(1), m.group(0)), text)


def missing_glyphs(text, st):
    """characters of `text` the resolved font cannot draw (would show as tofu boxes)"""
    try:
        from fontTools.ttLib import TTFont
    except ImportError:
        return None  # cannot check
    path, _ = resolve_font(st)
    if path not in _cmap_cache:
        _cmap_cache[path] = set(TTFont(path, fontNumber=0, lazy=True).getBestCmap().keys())
    cmap = _cmap_cache[path]
    t = unicodedata.normalize("NFC", expand_cute(text)).replace("\ufe0e", "").replace("\ufe0f", "")
    for k in ICONS:
        t = t.replace(k, "")
    if st.get("upper"):
        t = t.upper()
    bad = sorted({c for c in t if c not in "{}\n\r\t " and ord(c) not in cmap
                  and not script_font_path(c, st, t) and not fallback_path(c)})
    # first_letter_font lacking the letter is fine: render() then draws it with the normal font
    return bad


def load_font(st, size=None, name=None):
    name = name or st.get("font")
    path = find_font(name) if name else None
    if not path and st.get("fallback"):
        path = find_font(st["fallback"])
    if not path:
        path = find_font("BeVietnamPro-Bold.ttf")
    size = int(size or st.get("size", 48))
    key = (path, size, st.get("weight"), st.get("width"))
    if key in _font_cache:
        return _font_cache[key]
    f = ImageFont.truetype(path, size)
    if st.get("weight") or st.get("width"):
        try:
            axes = f.get_variation_axes()
            vals = []
            for ax in axes:
                nm = ax.get("name", b"")
                nm = nm.decode() if isinstance(nm, bytes) else str(nm)
                if st.get("weight") and ("eight" in nm or nm.lower().startswith("wght")):
                    vals.append(max(ax["minimum"], min(ax["maximum"], st["weight"])))
                elif st.get("width") and ("idth" in nm or nm.lower().startswith("wdth")):
                    vals.append(max(ax["minimum"], min(ax["maximum"], st["width"])))   # chữ đứng hẹp (condensed)
                else:
                    vals.append(ax.get("default", ax["minimum"]))
            f.set_variation_by_axes(vals)
        except Exception:
            pass
    _font_cache[key] = f
    return f


def parse_runs(text, hl_on):
    """-> list of tokens (kind, value, highlighted). kind in {'ch','icon','br'}"""
    out, hl, i = [], False, 0
    while i < len(text):
        if text[i] == "\n":
            out.append(("br", None, False)); i += 1; continue
        m = next((k for k in ICONS if text.startswith(k, i)), None)
        if m:
            out.append(("icon", ICONS[m], hl)); i += len(m); continue
        c = text[i]
        if c == "{" and hl_on is not None:
            hl = True; i += 1; continue
        if c == "}" and hl_on is not None:
            hl = False; i += 1; continue
        # combining marks (•́ •̀ ੈ ...) stay glued to the previous character: drawn as ONE cluster,
        # otherwise they show up alone with a dotted circle
        if out and out[-1][0] == "ch" and unicodedata.combining(c) or (out and out[-1][0] == "ch" and unicodedata.category(c) in ("Mn", "Me")):
            out[-1] = ("ch", out[-1][1] + c, out[-1][2]); i += 1; continue
        out.append(("ch", c, hl)); i += 1
    return out


def draw_icon(d, kind, x, y, s, col):
    """vector icon in a box of size s at top-left x,y"""
    if kind == "pin":
        r = s * 0.32; cx = x + s / 2; cy = y + s * 0.38
        d.polygon([(cx - r * 0.85, cy + r * 0.45), (cx + r * 0.85, cy + r * 0.45), (cx, y + s * 0.95)], fill=(235, 64, 52, 255))
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(235, 64, 52, 255))
        d.ellipse([cx - r * 0.4, cy - r * 0.4, cx + r * 0.4, cy + r * 0.4], fill=(255, 255, 255, 255))
    elif kind == "clock":
        p = s * 0.1
        d.ellipse([x + p, y + p, x + s - p, y + s - p], fill=(255, 255, 255, 255), outline=(230, 60, 50, 255), width=max(2, int(s * 0.09)))
        cx, cy = x + s / 2, y + s / 2
        d.line([cx, cy, cx, y + s * 0.27], fill=(40, 40, 40, 255), width=max(2, int(s * 0.07)))
        d.line([cx, cy, x + s * 0.7, cy], fill=(40, 40, 40, 255), width=max(2, int(s * 0.07)))
    elif kind in ("star", "spark"):
        cx, cy, R = x + s / 2, y + s / 2, s * 0.48
        r = R * (0.38 if kind == "star" else 0.16)
        n = 5 if kind == "star" else 4
        pts = []
        for k in range(n * 2):
            a = -math.pi / 2 + k * math.pi / n
            rr = R if k % 2 == 0 else r
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        d.polygon(pts, fill=col)
    elif kind == "leaf":  # green leaf sticker (cafe chay / healthy / spa thảo mộc)
        g1, g2 = (96, 178, 74, 255), (40, 110, 46, 255)
        cx, cy, L = x + s * 0.5, y + s * 0.5, s * 0.46
        ang = math.radians(-40)
        pts = []
        for k in range(41):  # leaf outline: two arcs meeting at pointed tips
            u = k / 40
            side = 1 if k <= 20 else -1
            v = (u * 2) if k <= 20 else (2 - u * 2)
            px, py = (v * 2 - 1) * L, side * math.sin(math.pi * v) * L * 0.42
            pts.append((cx + px * math.cos(ang) - py * math.sin(ang), cy + px * math.sin(ang) + py * math.cos(ang)))
        d.polygon(pts, fill=g1)
        d.line([cx - L * math.cos(ang) * 1.05, cy - L * math.sin(ang) * 1.05, cx + L * math.cos(ang) * 0.8, cy + L * math.sin(ang) * 0.8],
               fill=g2, width=max(2, int(s * 0.06)))
    elif kind == "dot":  # bullet "•" around dish names, e.g. ":dot: SOURDOUGH BAGUETTE :dot:"
        r = s * 0.11
        d.ellipse([x + s / 2 - r, y + s * 0.5 - r, x + s / 2 + r, y + s * 0.5 + r], fill=col)
    elif kind == "heart":
        cx = x + s / 2; r = s * 0.24
        d.ellipse([cx - 2 * r, y + s * 0.18, cx, y + s * 0.18 + 2 * r], fill=(255, 90, 120, 255))
        d.ellipse([cx, y + s * 0.18, cx + 2 * r, y + s * 0.18 + 2 * r], fill=(255, 90, 120, 255))
        d.polygon([(cx - 2 * r + 1, y + s * 0.18 + r * 1.3), (cx + 2 * r - 1, y + s * 0.18 + r * 1.3), (cx, y + s * 0.92)], fill=(255, 90, 120, 255))


def _counter_stars(layer, d, size, col, fill=None):
    """find enclosed holes of the glyphs and put a small 5-point star in each"""
    import numpy as np
    a = np.array(layer.split()[3]) > 110
    H_, W_ = a.shape
    outside = np.zeros_like(a)
    # flood fill the background from the border (4-neighbour BFS on the free pixels)
    from collections import deque
    q = deque()
    for x in range(W_):
        for y in (0, H_ - 1):
            if not a[y, x] and not outside[y, x]:
                outside[y, x] = True; q.append((y, x))
    for y in range(H_):
        for x in (0, W_ - 1):
            if not a[y, x] and not outside[y, x]:
                outside[y, x] = True; q.append((y, x))
    while q:
        y, x = q.popleft()
        for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= yy < H_ and 0 <= xx < W_ and not a[yy, xx] and not outside[yy, xx]:
                outside[yy, xx] = True; q.append((yy, xx))
    holes = ~a & ~outside
    seen = np.zeros_like(holes)
    min_area = (size * 0.07) ** 2
    for y0, x0 in zip(*np.nonzero(holes)):
        if seen[y0, x0]:
            continue
        comp, q = [], deque([(y0, x0)])
        seen[y0, x0] = True
        while q:
            y, x = q.popleft(); comp.append((y, x))
            for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= yy < H_ and 0 <= xx < W_ and holes[yy, xx] and not seen[yy, xx]:
                    seen[yy, xx] = True; q.append((yy, xx))
        if len(comp) < min_area:
            continue
        ys, xs = zip(*comp)
        cy, cx = sum(ys) / len(ys), sum(xs) / len(xs)
        if fill:  # close the counter with the letter colour, star sits on a solid bowl
            for (y, x) in comp:
                for yy, xx in ((y, x), (y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                    if 0 <= yy < H_ and 0 <= xx < W_:
                        layer.putpixel((int(xx), int(yy)), fill)
        r = max(max(max(ys) - min(ys), max(xs) - min(xs)) * 0.5, size * 0.12)
        if r < 3:
            continue
        pts = []
        for k in range(10):
            ang = -math.pi / 2 + k * math.pi / 5
            rr = r if k % 2 == 0 else r * 0.42
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        d.polygon(pts, fill=col)


def _oval_badge(d, layer, size, col):
    """two slightly offset ellipse strokes = hand-drawn circle around the text"""
    bb = layer.getbbox()
    if not bb:
        return
    w = max(3, int(size * 0.075))
    px, py = (bb[2] - bb[0]) * 0.16 + size * 0.35, (bb[3] - bb[1]) * 0.32 + size * 0.22
    box = [bb[0] - px, bb[1] - py, bb[2] + px, bb[3] + py]
    d.ellipse(box, outline=col, width=w)
    d.arc([box[0] + w * 0.8, box[1] - w * 0.9, box[2] + w * 1.2, box[3] - w * 0.4], start=200, end=320, fill=col, width=max(2, w - 2))


def layout(tokens, font, st):
    """wrap tokens into lines; returns list of lines (list of tokens) and per-token advance"""
    size = font.size
    track = st.get("tracking", 0)
    max_w = st.get("max_w", 900)

    def adv(t):
        if t[0] == "icon":
            return size * 1.0 + track
        ff = st["_font_for"](t[1]) if st.get("_font_for") else font
        return ff.getlength(t[1]) + track

    # split into words keeping spaces
    lines, cur, words, w = [], [], [], []
    for t in tokens:
        if t[0] == "br":
            if w: words.append(w); w = []
            words.append("BR")
        elif t[0] == "ch" and t[1] == " ":
            if w: words.append(w)
            words.append([t]); w = []
        else:
            w.append(t)
    if w: words.append(w)
    cur_w = 0
    for wd in words:
        if wd == "BR":
            lines.append(cur); cur = []; cur_w = 0; continue
        ww = sum(adv(t) for t in wd)
        is_space = len(wd) == 1 and wd[0][0] == "ch" and wd[0][1] == " "
        if cur and not is_space and cur_w + ww > max_w:
            while cur and cur[-1][0] == "ch" and cur[-1][1] == " ":
                cur.pop()
            lines.append(cur); cur = []; cur_w = 0
        if is_space and not cur:
            continue
        cur += wd; cur_w += ww
    lines.append(cur)
    # balance: if the last line is much shorter than the others, re-wrap narrower
    # (same number of lines, more even widths) - looks centred and intentional
    if len(lines) >= 2 and not any(t[0] == "br" for t in tokens) and not st.get("_balanced"):
        widths = [sum(adv(t) for t in ln) for ln in lines]
        if widths[-1] < 0.55 * max(widths):
            n = len(lines)
            lo, hi = max(widths) * 0.5, max_w
            best = lines
            for _ in range(14):
                mid = (lo + hi) / 2
                trial, _a = layout(tokens, font, dict(st, max_w=mid, _balanced=True))
                if len(trial) <= n:
                    best, hi = trial, mid
                else:
                    lo = mid
            lines = best
    return lines, adv


def balance(text):
    return text


def render(text, st, scale=1.0, seed=7):
    text = unicodedata.normalize("NFC", text)
    # some fonts (Mali...) draw "•" as a square that looks like a tofu box -> always use the vector dot
    text = re.sub("•(?![\u0300-\u036f])", ":dot:", text)  # keep "•́" (bullet + accent) as a real glyph cluster
    text = text.replace("\ufe0e", "").replace("\ufe0f", "")  # variation selectors: invisible, never tofu
    text = expand_cute(text)
    if st.get("upper"):
        text = re.sub(r"(:[a-z]+:)|([^:]+)", lambda m: m.group(1) or m.group(2).upper(), text)
    st = dict(st)
    st["size"] = st.get("size", 48) * scale
    # chữ Việt/Latin mà font chính thiếu dấu (font Hàn/Nhật/script...) -> cả khối dùng font fallback của preset,
    # không chắp vá từng chữ cái khác font (vd "Bách" có chữ á lệch font)
    _mp, _ = resolve_font(st)
    _mc = _cmap(_mp)
    if _mc and st.get("fallback"):
        latin = [c for c in text if c.isalpha() and script_of(c) is None]
        if any(ord(c) not in _mc for c in latin):
            _fp = find_font(st["fallback"])
            _fc = _cmap(_fp) if _fp else None
            if _fc and all(ord(c) in _fc for c in latin):
                st["font"] = st["fallback"]
                st.pop("weight", None) if not str(st["fallback"]).endswith("-VF.ttf") else st.setdefault("weight", 800)
    font = load_font(st)
    hl_col = hex2rgb(st.get("hl", st.get("color", "#FFFFFF")))
    col = hex2rgb(st.get("color", "#FFFFFF"))
    tokens = parse_runs(text, st.get("hl") or st.get("color", "#FFFFFF"))   # không có màu nhấn -> vẫn bỏ dấu { }
    # characters the main font lacks -> draw them one by one with a fallback font
    main_path, _ = resolve_font(st)
    main_cmap = _cmap(main_path)
    # a foreign word must be drawn in ONE font: if the role font lacks any char of that script in this text
    # (or the script is CJK/Thai and the role font is not made for it), the whole script goes to the display font
    forced = set()
    for sc in {script_of(tk[1]) for tk in tokens if tk[0] == "ch"} - {None}:
        chars = [tk[1] for tk in tokens if tk[0] == "ch" and script_of(tk[1]) == sc]
        mb = os.path.basename(main_path or "")
        native = mb in set(SCRIPT_FONTS[sc].values()) or \
            mb.startswith({"hangul": "NotoSansKR", "han": "NotoSansSC", "kana": "NotoSansJP"}.get(sc, "-"))
        if not main_cmap or any(ord(x) not in main_cmap for c in chars for x in c) or (sc != "cyrillic" and not native):
            forced.add(sc)
    need_fb = bool(main_cmap) and (bool(forced) or any(tk[0] == "ch" and tk[1] not in " \n" and any(ord(x) not in main_cmap for x in tk[1])
                                                       for tk in tokens))
    if need_fb:
        def _font_for(ch, _st=st):
            if ch not in " \n" and script_of(ch) in forced:
                p = script_font_path(ch, _st, text) or fallback_path(ch)
                if p:
                    return load_font({"font": os.path.basename(p), "weight": 700}, _st["size"])
            if ch in " \n" or all(ord(x) in main_cmap for x in ch):
                return load_font(_st)
            p = script_font_path(ch, _st, text) or fallback_path(ch)
            return load_font({"font": os.path.basename(p), "weight": 700}, _st["size"]) if p else load_font(_st)
        st["_font_for"] = _font_for
    lines, adv = layout(tokens, font, st)
    # titles: shrink (down to 72%) to stay on one line unless the writer forced a break
    if (st.get("fit") is True or (st.get("fit", True) and st.get("size", 0) >= 80)) and len(lines) > 1 and "\n" not in text:
        base = st["size"]
        for k in range(1, 15):
            st["size"] = base * (1 - 0.02 * k)
            font = load_font(st)
            lines, adv = layout(tokens, font, st)
            if len(lines) == 1:
                break
        if len(lines) > 1:
            st["size"] = base
            font = load_font(st)
            lines, adv = layout(tokens, font, st)
    # chữ siêu lớn (role dành cho tên ngắn, vd chữ Hàn 3–4 âm) mà gặp câu dài -> thu nhỏ tới khi còn ≤ 2 dòng
    # (tối đa -50 %), không để 1 chữ một dòng phủ kín món
    if st.get("size", 0) >= 110 and len(lines) >= 3 and "\n" not in text:
        base = st["size"]
        for k in range(1, 26):
            st["size"] = base * (1 - 0.02 * k)
            font = load_font(st)
            lines, adv = layout(tokens, font, st)
            if len(lines) <= 2:
                break
    # the writer broke the lines by hand (\n) but a line still wraps -> orphan word ("nồi").
    # Shrink (max -28 %) so every hand-made line stays one line, instead of adding a stray line.
    paras = text.count("\n") + 1
    if "\n" in text and st.get("fit", True) is not False and len(lines) > paras:
        base = st["size"]
        for k in range(1, 15):
            st["size"] = base * (1 - 0.02 * k)
            font = load_font(st)
            lines, adv = layout(tokens, font, st)
            if len(lines) <= paras:
                break
        if len(lines) > paras:
            st["size"] = base
            font = load_font(st)
            lines, adv = layout(tokens, font, st)
    asc, desc = font.getmetrics()
    lh = (asc + desc) * st.get("line_gap", 1.08)
    size = font.size
    stroke_w = int(st["stroke"][0] * scale) if st.get("stroke") else 0
    stroke_c = hex2rgb(st["stroke"][1]) if st.get("stroke") else None
    sh = st.get("shadow")
    # HOUSE RULE: white / light text ALWAYS gets a dark shadow behind it (soft halo + tight contact shadow)
    # so it stands out on any footage. Only skipped when the text sits on its own box (bg / line_bg).
    light = _luma(st.get("color", "#FFFFFF")) > 0.6
    boxed = bool(st.get("bg") or st.get("line_bg") or st.get("glow") or st.get("paper") or st.get("card") or st.get("marker"))
    contact = None
    if light and not boxed and not st.get("no_shadow"):
        if not sh or sh[3] < 0.85 or _luma(sh[4]) > 0.35:
            sh = [sh[0] if sh else 0, max(3, sh[1] if sh else 3), max(10, sh[2] if sh else 10), 0.88, "#000000"]
        # wide soft dark halo (lifts text off busy food) + tight contact shadow (crisp edge)
        contact = [[0, 0, max(18, size * 0.22), 0.5, "#000000"], [0, 2, 2.5, 0.8, "#000000"]]
        if not stroke_w and st.get("weight") and st["weight"] <= 400:  # thin fonts: hairline dark outline
            stroke_w, stroke_c = max(1, int(size * 0.025)), hex2rgb("#1A1410")
    pad = int(size * 0.9 + (sh[2] * 3 if sh else 0) + stroke_w * 2)
    import textfx
    pad += textfx.extra_pad(st, size)
    if st.get("badge"):
        pad += int(size * 0.8)
    line_ws = [sum(adv(t) for t in ln) for ln in lines]
    fl_font = None
    if st.get("first_letter_font"):
        fl_font = load_font({"font": st["first_letter_font"], "weight": 700}, size * st.get("first_letter_scale", 1.6))
        _flc = _cmap(find_font(st["first_letter_font"]) or "")
        if not (lines and lines[0] and lines[0][0][0] == "ch" and _flc and all(ord(x) in _flc for x in lines[0][0][1])):
            fl_font = None  # fancy first letter only when that font has the letter (Cyrillic/CJK first char -> normal)
    if fl_font:
        if lines and lines[0] and lines[0][0][0] == "ch":
            line_ws[0] += fl_font.getlength(lines[0][0][1]) - adv(lines[0][0])
    W = int(max(line_ws + [1]) + pad * 2)
    H = int(lh * len(lines) + pad * 2)
    arc = st.get("arc", 0)
    if arc:
        H += int(size * 1.2)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    rnd = random.Random(seed)
    jit = st.get("jitter", 0) * scale
    glyph_boxes = []

    reveal = st.get("_reveal")
    line_rects = []
    if arc and len(lines) == 1:
        # text on a circular arc (like "The Crab Shack")
        ln = lines[0]
        total = line_ws[0]
        ang = math.radians(arc)
        R = total / ang
        cx, cy = W / 2, pad + R + size * 0.2
        a = -ang / 2
        for ti, t in enumerate(ln):
            w = adv(t)
            mid = a + (w / 2) / R
            g = Image.new("RGBA", (int(size * 2), int(size * 2)), (0, 0, 0, 0))
            gd = ImageDraw.Draw(g)
            c = hl_col if t[2] else col
            if reveal is not None and ti >= reveal:
                if ti == reveal and st.get("cursor", True):
                    t = ("ch", "|", False)
                else:
                    a += w / R
                    continue
            if t[0] == "icon":
                draw_icon(gd, t[1], size * 0.5, size * 0.5, size, c)
            else:
                gd.text((size * 0.5, size * 0.5), t[1], font=st["_font_for"](t[1]) if need_fb else font, fill=c,
                        stroke_width=stroke_w, stroke_fill=stroke_c)
            g = g.rotate(-math.degrees(mid), resample=Image.BICUBIC, center=(size * 0.5 + w / 2, size * 0.5 + asc * 0.6))
            px = cx + R * math.sin(mid) - (size * 0.5 + w / 2)
            py = cy - R * math.cos(mid) - (size * 0.5 + asc * 0.6) + asc * 0.6
            layer.alpha_composite(g, (int(px), int(py)))
            a += w / R
        y_after = pad + size * 1.6
    else:
        y = pad
        ci = 0  # running token index for the typewriter reveal
        for li, ln in enumerate(lines):
            x = (W - line_ws[li]) / 2
            if st.get("line_bg"):  # box behind each line (black label boxes, end card)
                lc, lo, lp, lr = st["line_bg"]
                line_rects.append(([x - lp, y + asc * 0.12 - lp * 0.55, x + line_ws[li] + lp, y + asc + desc * 0.3 + lp * 0.55],
                                   hex2rgb(lc, int(255 * lo)), lr))
            per_char = st.get("tracking") or jit or fl_font or need_fb or reveal is not None
            if not per_char:
                # draw runs of same colour for proper kerning
                run, run_hl = "", None
                def flush(x):
                    if run:
                        d.text((x, y), run, font=font, fill=hl_col if run_hl else col, stroke_width=stroke_w, stroke_fill=stroke_c)
                        return x + font.getlength(run)
                    return x
                for t in ln:
                    if t[0] == "icon":
                        x = flush(x); run = ""
                        draw_icon(d, t[1], x, y + (asc - size) * 0.5 + size * 0.08, size * 0.95, col)
                        x += adv(t); continue
                    if run_hl is None or t[2] == run_hl:
                        run += t[1]; run_hl = t[2]
                    else:
                        x = flush(x); run = t[1]; run_hl = t[2]
                flush(x)
            else:
                for i, t in enumerate(ln):
                    c = hl_col if t[2] else col
                    dy = rnd.uniform(-jit, jit) if jit else 0
                    ci += 1
                    if reveal is not None and ci > reveal:
                        if ci == reveal + 1 and st.get("cursor", True):
                            d.text((x, y), "|", font=font, fill=col)
                        x += adv(t); continue
                    if t[0] == "icon":
                        draw_icon(d, t[1], x, y + dy + (asc - size) * 0.5, size * 0.95, c)
                        x += adv(t); continue
                    f = st["_font_for"](t[1]) if need_fb else font
                    yy = y + dy
                    if f is not font:  # align the fallback glyph on the main baseline
                        yy += asc - f.getmetrics()[0]
                    if fl_font and li == 0 and i == 0:
                        f = fl_font
                        yy = y - (fl_font.getmetrics()[0] - asc) * 0.78
                    if jit and t[1] != " ":
                        g = Image.new("RGBA", (int(size * 2), int(size * 2)), (0, 0, 0, 0))
                        ImageDraw.Draw(g).text((size * 0.5, size * 0.3), t[1], font=f, fill=c, stroke_width=stroke_w, stroke_fill=stroke_c)
                        g = g.rotate(rnd.uniform(-jit * 1.6, jit * 1.6), resample=Image.BICUBIC)
                        layer.alpha_composite(g, (int(x - size * 0.5), int(yy - size * 0.3)))
                    else:
                        d.text((x, yy), t[1], font=f, fill=c, stroke_width=stroke_w, stroke_fill=stroke_c)
                    x += f.getlength(t[1]) + st.get("tracking", 0)
            y += lh
        y_after = y

    # stars inside the letter counters (o, a, d, e, A...): "Korean Food" look
    if st.get("counter_stars"):
        _counter_stars(layer, d, size, hex2rgb(st["counter_stars"]), fill=col)
    # hand-drawn oval badge around the text (Korean logo "씨앗" look)
    if st.get("badge") == "oval":
        _oval_badge(d, layer, size, hex2rgb(st.get("badge_color", st.get("color", "#FFFFFF"))))
    # sparkles / doodles around the block
    bbox = layer.getbbox() or (0, 0, W, H)
    if st.get("sparkles"):
        s = size * 0.38
        for (fx, fy, k) in [(-0.06, 0.15, 1.0), (1.02, 0.55, 0.8), (0.5, 1.05, 0.55)]:
            px = bbox[0] + (bbox[2] - bbox[0]) * fx - s / 2
            py = bbox[1] + (bbox[3] - bbox[1]) * fy - s / 2
            draw_icon(d, "spark", px, py, s * k, (255, 255, 255, 235))
    if st.get("star_doodles"):
        s = size * 0.5
        for fx, fy in [(-0.12, -0.1), (1.05, 1.0)]:
            px = bbox[0] + (bbox[2] - bbox[0]) * fx; py = bbox[1] + (bbox[3] - bbox[1]) * fy
            pts = []
            for k in range(10):
                a = -math.pi / 2 + k * math.pi / 5
                rr = s / 2 if k % 2 == 0 else s / 5
                pts.append((px + rr * math.cos(a), py + rr * math.sin(a)))
            d.polygon(pts, outline=(255, 255, 255, 255), width=max(2, int(size * 0.04)))

    layer, _under = textfx.apply(layer, st, scale)   # CapCut FX: fill/strokes/extrude/glow/paper/sticker
    if _under is not None:
        boxed = True
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if _under is not None:
        out.alpha_composite(_under)
    if line_rects:
        od = ImageDraw.Draw(out)
        for rect, fill, rad in line_rects:
            od.rounded_rectangle(rect, radius=rad, fill=fill)
    if st.get("bg"):
        bc, bo, br, bp = st["bg"]
        bb = layer.getbbox()
        if bb:
            bd = ImageDraw.Draw(out)
            bd.rounded_rectangle([bb[0] - bp, bb[1] - bp * 0.6, bb[2] + bp, bb[3] + bp * 0.6], radius=br, fill=hex2rgb(bc, int(255 * bo)))
    for s_ in (contact[:1] if contact else []) + ([sh] if sh else []) + (contact[1:] if contact else []):
        dx, dy, blur, op, sc = s_
        a = layer.split()[3].point(lambda v, op=op: int(v * op))
        shadow = Image.new("RGBA", (W, H), hex2rgb(sc))
        shadow.putalpha(a)
        shadow = shadow.filter(ImageFilter.GaussianBlur(blur * scale))
        out.alpha_composite(shadow, (int(dx * scale), int(dy * scale)))
    out.alpha_composite(layer)
    if st.get("rotate"):
        out = out.rotate(st["rotate"], resample=Image.BICUBIC, expand=True)
    if st.get("opacity", 1) < 1:
        a = out.split()[3].point(lambda v: int(v * st["opacity"]))
        out.putalpha(a)
    out.info["lines"] = len(lines)
    bb = out.getbbox()
    if bb or st.get("_crop"):
        m = int(8 + (sh[2] * 2 if sh else 0))
        n = out.info["lines"]
        box = st.get("_crop") or (max(0, bb[0] - m), max(0, bb[1] - m), min(out.width, bb[2] + m), min(out.height, bb[3] + m))
        out = out.crop(box)
        out.info["lines"] = n
        out.info["crop"] = box
    return out


def render_block(parts, gap=0.0):
    """Stack several rendered cards vertically (kicker / title / subtitle ...),
    centred, overlapping their transparent shadow margins so the spacing looks
    like the reference videos. parts: list of (style_dict, text)."""
    imgs = []
    for st, txt in parts:
        if st is None:  # pre-rendered image (e.g. a horizontal row)
            imgs.append((txt, {"shadow": [0, 0, 6, 0, "#000000"]}))
            continue
        im = render(txt, st)
        imgs.append((im, st))
    if not imgs:
        return Image.new("RGBA", (1, 1))
    W = max(i.width for i, _ in imgs)
    # each card carries ~shadow margin on top/bottom; overlap it
    trims = [int(8 + (s.get("shadow", [0, 0, 0])[2] * 2)) for _, s in imgs]
    ys, y = [], 0
    for k, (im, st) in enumerate(imgs):
        if k:
            y -= int((trims[k - 1] + trims[k]) * 0.85) - int(gap)
        ys.append(y)
        y += im.height
    out = Image.new("RGBA", (W, max(y, 1)), (0, 0, 0, 0))
    for (im, st), yy in zip(imgs, ys):
        out.alpha_composite(im, ((W - im.width) // 2, yy))
    out.info["lines"] = [im.info.get("lines", 1) for im, _ in imgs]
    return out


def render_row(parts, gap=36):
    """several cards side by side, vertically centred: [pill 'Quận 2'] [Korean BBQ] [감동]"""
    ims = [render(txt, st) for st, txt in parts]
    W = sum(i.width for i in ims) + gap * (len(ims) - 1)
    H = max(i.height for i in ims)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    x = 0
    for im in ims:
        out.alpha_composite(im, (x, (H - im.height) // 2))
        x += im.width + gap
    out.info["lines"] = 1
    return out


def visual_box(img, thr=250):
    """bbox of the solid glyph pixels (ignores the soft shadow halo)"""
    a = img.split()[3].point(lambda v: 255 if v >= thr else 0)
    return a.getbbox() or (0, 0, img.width, img.height)


def load_styles(path=None):
    path = path or os.path.join(SKILL, "assets", "styles.json")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


# vai trò lấy từ kho chữ thật (text_corpus) -> kiểu chữ có sẵn trong preset
ROLE_ALIAS = {"tip": "caption", "price": "caption", "question": "caption", "cta": "caption", "other": "caption",
              "dish_label": "dish", "end_card": "end_line", "sticker": "stamp", "hook": "title"}


def style_for(styles, preset, role, override=None):
    p = styles[preset]
    if role not in p:
        if ROLE_ALIAS.get(role) in p:
            role = ROLE_ALIAS[role]
        else:
            raise KeyError(f"vai trò chữ '{role}' không có trong preset '{preset}' "
                           f"(dùng: {', '.join(r for r in p if not r.startswith('_'))})")
    base = dict(p[role])
    if override:
        base.update({k: v for k, v in override.items() if v is not None})
    return base


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--style", default="review_bold")
    ap.add_argument("--role", default="title")
    ap.add_argument("--text", required=True)
    ap.add_argument("-o", "--out", default="card.png")
    a = ap.parse_args()
    S = load_styles()
    render(a.text, style_for(S, a.style, a.role)).save(a.out)
    print(a.out)
