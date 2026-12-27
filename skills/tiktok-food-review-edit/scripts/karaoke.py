#!/usr/bin/env python3
"""Phụ đề karaoke theo voice-over: mỗi lần 2–3 chữ IN HOA, chữ đang đọc tô vàng (kiểu kênh thuyết minh
@thienduong.amthuc.64). Render thành 1 track video trong suốt (không phải hàng trăm ảnh) rồi render.py chồng lên.

plan.json:
  "karaoke": {
    "srt": "audio/vo.srt",               // phụ đề VoiceStudio xuất ra (khuyên dùng: đúng thời gian nhất)
    // hoặc "script": "Ở Seoul, mười một nghìn won...",  + "start": 0.3, "end": 95  (chia theo số tiếng + dấu câu)
    // hoặc "lines": [{"text": "...", "start": 0.0, "end": 3.2}, ...]
    "mode": "karaoke",                  // "karaoke" (2–3 chữ IN HOA tô vàng) | "word_pop" (1 chữ/lần bật nảy, food voice-over)
                                        // | "genz_lower" (cụm 3–5 chữ thường nhỏ ở 1/4 dưới: vlog, GRWM, day in my life)
    "words": 3,                         // số tiếng mỗi cụm (ghi đè mode)
    "y": 0.655,                         // tâm dòng phụ đề (ngay dưới khung video ngang khi dùng letterbox_blur)
    "style": {"size": 62, "hl": "#FFE600"}   // ghi đè style mặc định (tuỳ chọn)
  }
Kiểm thử: python karaoke.py vo.srt   -> in các cụm + thời gian
"""
import os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import textcard  # noqa: E402

W, H, FPS = 1080, 1920, 30
BAND = 200  # px height of the subtitle band
DEFAULT_STYLE = {"font": "BeVietnamPro-Black.ttf", "size": 62, "color": "#FFFFFF", "hl": "#FFE600", "upper": True,
                 "stroke": [6, "#000000"], "shadow": [0, 5, 6, 0.9, "#000000"], "max_w": 1000, "fit": True}
# kiểu phụ đề trend 2026 (đo từ video hot: food voice-over, GRWM/vlog, ASMR)
MODES = {
    # 1 từ (≤2 tiếng)/lần IN HOA, bật nảy (food voice-over kiểu "STICKY · SUN-DRIED · SEASONED"), giữa khung hơi thấp
    "word_pop": {"words": 2, "y": 0.6, "pop": True,
                 "style": {"font": "BeVietnamPro-Black.ttf", "size": 58, "color": "#FFE600", "hl": "#FFE600", "upper": True,
                           "stroke": [5, "#000000"], "shadow": [0, 4, 6, 0.85, "#000000"], "max_w": 900, "fit": True}},
    # cụm 3–5 chữ thường, nhỏ, sạch, không viền dày, 1/4 dưới (vlog / GRWM / day in my life)
    "genz_lower": {"words": 4, "y": 0.72, "pop": False, "no_hl": True,
                   "style": {"font": "BeVietnamPro-Bold.ttf", "size": 38, "color": "#FFFFFF", "hl": "#FFFFFF", "upper": False,
                             "shadow": [0, 2, 6, 0.85, "#000000"], "max_w": 880, "fit": True}},
    # mặc định cũ: 2–3 chữ IN HOA, chữ đang đọc tô vàng (thuyết minh)
    "karaoke": {"words": 3, "y": 0.655, "pop": False, "style": {}},
}
PAUSE = {",": 1.0, ";": 1.2, ":": 1.0, ".": 1.8, "!": 1.8, "?": 1.8, "…": 2.0}


def _ts(s):
    h, m, rest = s.strip().replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(rest)


def parse_srt(path):
    out = []
    blocks = re.split(r"\n\s*\n", open(path, encoding="utf-8-sig").read().strip())
    for b in blocks:
        ls = [l for l in b.strip().splitlines() if l.strip()]
        k = next((i for i, l in enumerate(ls) if "-->" in l), None)
        if k is None:
            continue
        a, b2 = ls[k].split("-->")
        text = " ".join(ls[k + 1:]).strip()
        if text:
            out.append({"text": text, "start": _ts(a), "end": _ts(b2)})
    return out


def lines_from_script(script, start, end):
    """spread a plain script over [start, end]: one line per phrase, time by syllables + pauses at punctuation"""
    phrases = [p.strip() for p in re.findall(r"[^,.;:!?…]+[,.;:!?…]*", script) if p.strip()]
    def weight(p):
        return len(p.split()) + PAUSE.get(p[-1], 0) * 0.9
    tot = sum(weight(p) for p in phrases) or 1
    t, out = start, []
    for p in phrases:
        d = (end - start) * weight(p) / tot
        spoken = d * len(p.split()) / weight(p)  # the pause after the phrase stays silent
        out.append({"text": p, "start": t, "end": t + spoken})
        t += d
    return out


def word_times(lines):
    """-> list of (word, start, end, ends_phrase) with per-word timing"""
    res = []
    for ln in lines:
        ws = ln["text"].split()
        if not ws:
            continue
        wts = [1.0 + 0.15 * len(w) + (0.8 if w[-1] in PAUSE else 0) for w in ws]
        tot = sum(wts)
        t = ln["start"]
        for i, (w, wt) in enumerate(zip(ws, wts)):
            d = (ln["end"] - ln["start"]) * wt / tot
            res.append((w, t, t + d, i == len(ws) - 1 or w[-1] in PAUSE))
            t += d
    return res


# words that start a new sense group: break BEFORE them
FUNC = set("""nhưng và thì là của ở có một hai ba bạn đến cho với mà còn những các rồi đã sẽ đang chỉ lại cả
khi nếu vì nên để từ trong ngoài trên dưới sau trước này ấy đó kia ngay mới cũng vẫn không chẳng rất quá
người nơi tô mâm đĩa dĩa chén ly cái con miếng phần""".split())
# common 2-syllable words never split across chunks
COMPOUND = set("""hải sản sài gòn trà sữa nhân vật đầy ắp nhà hàng món ăn nước dùng nước lèo người ta người dân địa phương
thưởng thức thực ra tưởng chừng đơn giản đặc biệt hương vị sạch sẽ tươi sống khổng lồ hào phóng chẳng trách
sơ chế công đoạn máy móc nhân viên cao su cỏ dại thao tác ảnh hưởng toàn bộ chẳng mấy mấy chốc sò điệp
cà phê tử tế số tiền đôi khi bữa trưa bữa tối giờ trưa điểm trừ thong thả quyết định đơn giản
có thể che khuất lên món đảo sốt gọi thêm""".split("\n"))
PAIRS = set()
for _ln in COMPOUND:
    _w = _ln.split()
    for _i in range(0, len(_w) - 1, 2):
        PAIRS.add((_w[_i], _w[_i + 1]))


def _key(w):
    return re.sub(r"[^\w]", "", w[0].lower())


def chunks(words, n=3):
    """group words into on-screen chunks of 1..n inside each phrase, breaking at natural sense boundaries
    (before function words, never inside a 2-syllable word like 'hải sản')"""
    out, phrase = [], []
    for w in words:
        phrase.append(w)
        if w[3]:
            out += _split_phrase(phrase, n); phrase = []
    if phrase:
        out += _split_phrase(phrase, n)
    return out


def _split_phrase(ph, n):
    L = len(ph)
    if L <= n:
        return [ph]
    def brk(i):  # cost of a break between ph[i-1] and ph[i]
        a, b = _key(ph[i - 1]), _key(ph[i])
        if (a, b) in PAIRS:
            return 5.0
        return 0.0 if b in FUNC else 1.0
    best = [0.0] + [1e9] * L
    prev = [0] * (L + 1)
    for j in range(1, L + 1):
        for size in range(1, n + 1):
            i = j - size
            if i < 0:
                continue
            c = best[i] + (brk(i) if i > 0 else 0) + {1: 2.5, 2: 0.3, 3: 0.0}.get(size, 0.5)
            if c < best[j]:
                best[j], prev[j] = c, i
    res, j = [], L
    while j > 0:
        res.insert(0, ph[prev[j]:j]); j = prev[j]
    return res


def _clean(w):
    return re.sub(r"[\"“”,.;:…]+$", "", re.sub(r"[\"“”]", "", w)).strip()  # no trailing commas/dots on screen


def plan_lines(k, plan):
    if k.get("lines"):
        return k["lines"]
    if k.get("srt"):
        return parse_srt(k["srt"])
    if k.get("script"):
        vo = plan.get("voiceover") or {}
        st = float(k.get("start", vo.get("at", 0.3)))
        return lines_from_script(k["script"], st, float(k["end"]))
    return []


def items(plan):
    """chunks with timing and text (for lint and for drawing)"""
    k = plan.get("karaoke") or {}
    ws = word_times(plan_lines(k, plan))
    res = []
    md = MODES.get(k.get("mode", "karaoke"), MODES["karaoke"])
    for ch in chunks(ws, int(k.get("words", md["words"]))):
        res.append({"words": [_clean(w[0]) for w in ch], "times": [(w[1], w[2]) for w in ch],
                    "start": ch[0][1], "end": ch[-1][2]})
    # keep each chunk on screen until the next one starts (no flicker in short pauses)
    for a, b in zip(res, res[1:]):
        if b["start"] - a["end"] < 0.6:
            a["end"] = b["start"]
    return res


def build_track(plan, tmpdir, total, run):
    """-> overlay card dict for render.py (a transparent video band), and the chunk list"""
    k = plan.get("karaoke")
    if not k:
        return None, []
    md = MODES.get(k.get("mode", "karaoke"), MODES["karaoke"])
    st = dict(DEFAULT_STYLE)
    if md["style"]:
        st = {kk: vv for kk, vv in st.items() if kk != "stroke"} if "stroke" not in md["style"] else st
        st.update(md["style"])
    st.update(k.get("style") or {})
    its = items(plan)
    if not its:
        return None, []
    from PIL import Image
    d = os.path.join(tmpdir, "kara")
    os.makedirs(d, exist_ok=True)
    blank = os.path.join(d, "blank.png")
    Image.new("RGBA", (W, BAND), (0, 0, 0, 0)).save(blank)
    seq, t, n, widest = [], 0.0, 0, 0
    for it in its:
        for wi, (ws, we) in enumerate(it["times"]):
            s = ws if wi else it["start"]
            e = it["times"][wi + 1][0] if wi + 1 < len(it["times"]) else it["end"]
            if s > t + 0.01:
                seq.append((blank, s - t))
            if md.get("no_hl"):
                if wi:          # whole phrase at once, no per-word highlight
                    continue
                e = it["end"]
                txt = " ".join(it["words"])
            else:
                txt = " ".join(("{" + w + "}") if j == wi else w for j, w in enumerate(it["words"]))
            img = textcard.render(txt, st)
            vb = textcard.visual_box(img)
            maxw = int(k.get("max_w", 760))  # stay clear of TikTok's right-hand buttons
            if vb[2] - vb[0] > maxw:
                r = maxw / (vb[2] - vb[0])
                img = img.resize((int(img.width * r), int(img.height * r)))
                vb = textcard.visual_box(img)
            widest = max(widest, vb[2] - vb[0])
            band = Image.new("RGBA", (W, BAND), (0, 0, 0, 0))
            cx, cy = (vb[0] + vb[2]) / 2, (vb[1] + vb[3]) / 2
            band.alpha_composite(img.crop((max(0, int(cx - W / 2)), max(0, int(cy - BAND / 2)),
                                           min(img.width, int(cx + W / 2)), min(img.height, int(cy + BAND / 2)))),
                                 (max(0, int(W / 2 - cx)), max(0, int(BAND / 2 - cy))))
            dur_ = max(1.0 / FPS, e - s)
            if md.get("pop") and dur_ > 4 / FPS:   # pop-in: 118% -> 106% -> 100% over 3 frames
                for sc in (1.18, 1.06):
                    big = band.resize((int(W * sc), int(BAND * sc)))
                    fr_ = Image.new("RGBA", (W, BAND), (0, 0, 0, 0))
                    fr_.alpha_composite(big.crop((int((big.width - W) / 2), int((big.height - BAND) / 2),
                                                  int((big.width - W) / 2) + W, int((big.height - BAND) / 2) + BAND)))
                    pp = os.path.join(d, f"k{n:05d}.png"); n += 1
                    fr_.save(pp); seq.append((pp, 1.0 / FPS)); dur_ -= 1.0 / FPS
            p = os.path.join(d, f"k{n:05d}.png"); n += 1
            band.save(p)
            seq.append((p, dur_))
            t = s + max(1.0 / FPS, e - s) if not md.get("no_hl") else e
    if total > t:
        seq.append((blank, total - t))
    lst = os.path.join(d, "list.txt")
    with open(lst, "w") as f:
        for p, du in seq:
            f.write(f"file '{p}'\nduration {du:.4f}\n")
        f.write(f"file '{seq[-1][0]}'\n")
    mov = os.path.join(d, "karaoke.mov")
    run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst,
         "-vf", f"fps={FPS},format=rgba", "-c:v", "qtrle", "-t", f"{total:.3f}", mov])
    y = float(k.get("y", md["y"]))
    card = {"png": mov, "video": True, "start": 0.0, "end": total, "cx": W / 2, "cy": y * H, "w": W, "h": BAND,
            "anim": "none", "role": "karaoke", "box": (W / 2 - widest / 2, y * H - 40, W / 2 + widest / 2, y * H + 40), "k": 9999,
            "text": "(karaoke)"}
    return card, its


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    lines = parse_srt(sys.argv[1])
    for it in items({"karaoke": {"lines": lines}}):
        print(f"{it['start']:6.2f}-{it['end']:6.2f}  {' '.join(it['words']).upper()}")
