"""Hiệu ứng chữ kiểu CapCut cho textcard (chạy trên lớp chữ RGBA đã vẽ).

Khoá style (styles.json hoặc override):
  "fill":    {"type": "gradient", "colors": ["#FF4B4B", "#B0101A"], "angle": 90}
             {"type": "halftone", "colors": ["#E8343A", "#A3121C"], "dot": "#FF8A8A", "dot_size": 7, "dot_op": 0.55}
             {"type": "shine", "colors": ["#FFF7B0", "#FFC400", "#FF8A00"]}         # vàng kim loại có vệt sáng
  "strokes": [[6, "#FFFFFF"], [12, "#5A0A10"]]    # viền nhiều lớp, từ trong ra ngoài (độ dày cộng dồn)
  "extrude": [10, "#3A0508", 1, 1]                 # chữ nổi 3D: độ sâu px, màu, hướng x, hướng y
  "glow":    ["#FF3EA5", 18, 0.9]                  # neon: màu, độ toả, độ đậm
  "paper":   {"color": "#F3EAD3", "pad": [34, 18], "edge": 5, "pin": true, "tilt": -1.5}   # nhãn giấy xé
  "sticker": [10, "#FFFFFF"]                       # viền trắng dày kiểu sticker (cắt dán)
  "card":    {"bg": "#FFF7E6", "border": "#F26B1D", "bw": 6, "radius": 30, "pad": [44, 26],
              "tab": "#F26B1D", "dots": false, "search": false}   # thẻ tạp kỹ (2 Ngày 1 Đêm), cửa sổ chat (dots), ô tìm kiếm (search)
  "glitch":  [7, "#00E5FF", "#FF2D55"]             # chữ tách màu giật hình (RGB split)
  --- học từ bộ mẫu CapCut sếp gửi (01/2027) ---
  "fill":    {"type": "hatch", "colors": ["#FFFFFF"], "line": "#9A9A9A"}      # vân gạch chéo (Thank you for watching)
             {"type": "speckle", "colors": ["#111111"], "dot": "#FFFFFF"}     # chấm trắng li ti (WE WILL CARRY ON)
             {"type": "crumple", "colors": ["#FFD23F", "#F4B400"]}            # giấy nhàu (Ếch 68 vàng)
  "paper":   {..., "per_word": true, "crumple": true, "jitter": 3}             # mỗi từ 1 mảnh giấy xé (kiểu cắt báo)
  "marker":  {"color": "#FFD21F", "per_word": true}                          # vệt bút dạ vàng sau từng từ
  "burst":   {"color": "#FFFFFF", "n": 16, "len": 0.55}                      # tia truyện tranh toả quanh chữ
  "sparks":  {"color": "#FFFFFF", "edge": "#1A2A5A"}                          # 3 nét chớp ở 2 góc
Kết hợp thoải mái: halftone + strokes + extrude = chữ "CHỈ TỪ 155K" kiểu CapCut.
"""
import math
import random

from PIL import Image, ImageDraw, ImageFilter, ImageChops


def _rgb(h, a=255):
    h = h.lstrip("#")
    if len(h) == 8:
        a = int(h[6:8], 16)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def dilate(mask, r):
    """nở mask đúng r px (khoảng cách Euclid -> góc bo tròn như viền CapCut), mép khử răng cưa"""
    if r <= 0:
        return mask
    try:
        import numpy as np
        from scipy.ndimage import distance_transform_edt
        a = np.asarray(mask, dtype=np.float32) / 255.0
        dist = distance_transform_edt(a < 0.5)
        out = np.clip(r + 0.5 - dist, 0, 1)
        out = np.maximum(out, a)
        return Image.fromarray((out * 255).astype("uint8"), "L")
    except ImportError:
        m = mask
        left = int(round(r))
        while left > 0:
            k = 5 if left >= 2 else 3
            m = m.filter(ImageFilter.MaxFilter(k))
            left -= (k - 1) // 2
        return m


def _gradient(size, colors, angle=90):
    w, h = size
    n = len(colors)
    cols = [_rgb(c) for c in colors]
    g = Image.new("RGBA", (w, h))
    px = g.load()
    a = math.radians(angle)
    dx, dy = math.cos(a), math.sin(a)
    # project on direction, normalise 0..1
    corners = [0 * dx + 0 * dy, w * dx, h * dy, w * dx + h * dy]
    lo, hi = min(corners), max(corners)
    span = max(1e-6, hi - lo)
    # build a 1-D ramp then map (fast enough for text-card sizes)
    ramp = []
    for i in range(256):
        t = i / 255 * (n - 1)
        k = min(n - 2, int(t)) if n > 1 else 0
        f = t - k
        c0, c1 = cols[k], cols[min(n - 1, k + 1)]
        ramp.append(tuple(int(c0[j] + (c1[j] - c0[j]) * f) for j in range(4)))
    if abs(dx) < 1e-3:   # vertical: one row per y
        d = ImageDraw.Draw(g)
        for y in range(h):
            d.line([(0, y), (w, y)], fill=ramp[int((y * dy - lo) / span * 255)])
        return g
    for y in range(h):
        for x in range(w):
            px[x, y] = ramp[int((x * dx + y * dy - lo) / span * 255)]
    return g


def _fill_image(size, bbox, f):
    w, h = size
    x0, y0, x1, y1 = bbox
    bw, bh = max(1, x1 - x0), max(1, y1 - y0)
    typ = f.get("type", "gradient")
    colors = f.get("colors") or ["#FFFFFF", "#DDDDDD"]
    if len(colors) == 1:
        colors = colors * 2
    base = _gradient((bw, bh), colors, f.get("angle", 90))
    if typ == "halftone":
        d = ImageDraw.Draw(base)
        s = int(f.get("dot_size", 7))
        dc = _rgb(f.get("dot", "#FFFFFF"), int(255 * float(f.get("dot_op", 0.5))))
        dot_layer = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        dd = ImageDraw.Draw(dot_layer)
        step = s * 2.2
        row = 0
        y = 0.0
        while y < bh + step:
            x = (step / 2) if row % 2 else 0.0
            # dots bigger at the top (light catches the top of the letters, like the CapCut "đỏ chấm" style)
            k = 0.35 + 0.65 * max(0.0, 1 - y / max(1, bh))
            r = s * 0.5 * k
            while x < bw + step:
                dd.ellipse([x - r, y - r, x + r, y + r], fill=dc)
                x += step
            y += step * 0.866
            row += 1
        base.alpha_composite(dot_layer)
        _ = d
    elif typ == "hatch":
        hl = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        hd = ImageDraw.Draw(hl)
        stp = max(4, int(f.get("step", 7)))
        for k in range(-bh, bw, stp):
            hd.line([(k, bh), (k + bh, 0)], fill=_rgb(f.get("line", "#9A9A9A"), 170), width=max(1, stp // 4))
        base.alpha_composite(hl)
    elif typ == "speckle":
        sl = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        sd_ = ImageDraw.Draw(sl)
        rnd = random.Random(7)
        rr = max(1.5, bh / 60)
        for _ in range(int(bw * bh / (rr * rr * 90))):
            x, y = rnd.uniform(0, bw), rnd.uniform(0, bh)
            r = rr * rnd.uniform(0.6, 1.3)
            sd_.ellipse([x - r, y - r, x + r, y + r], fill=_rgb(f.get("dot", "#FFFFFF")))
        base.alpha_composite(sl)
    elif typ == "crumple":
        base.alpha_composite(_crumple((bw, bh), 11))
    elif typ == "shine":
        sh = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        sd.polygon([(bw * 0.05, 0), (bw * 0.22, 0), (bw * 0.12, bh), (-bw * 0.05, bh)], fill=(255, 255, 255, 120))
        sd.rectangle([0, int(bh * 0.08), bw, int(bh * 0.2)], fill=(255, 255, 255, 60))
        base.alpha_composite(sh)
    full = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    full.paste(base, (x0, y0))
    return full


def _crumple(size, seed=3, op=60):
    """vân giấy nhàu: các nếp gấp sáng/tối mảnh"""
    w, h = size
    rnd = random.Random(seed)
    t = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    for _ in range(max(6, int(w * h / 2500))):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        a = rnd.uniform(0, math.pi)
        L = rnd.uniform(10, 50)
        col = (255, 255, 255, op) if rnd.random() < 0.5 else (0, 0, 0, int(op * 0.7))
        d.line([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], fill=col, width=1)
    return t.filter(ImageFilter.GaussianBlur(0.6))


def word_boxes(alpha, gap_px=None):
    """tách khung từng từ từ lớp alpha: dòng theo hàng ngang, từ theo khoảng trống cột"""
    import numpy as np
    a = np.asarray(alpha) > 40
    rows = a.any(1)
    boxes, y = [], 0
    H = a.shape[0]
    bands = []
    while y < H:
        if rows[y]:
            y0 = y
            while y < H and rows[y]:
                y += 1
            bands.append((y0, y))
        y += 1
    # dải thấp (dấu tiếng Việt / chấm) gộp vào dải chữ kế bên
    mh = max([b[1] - b[0] for b in bands] or [1])
    merged = []
    pend = None
    for b in bands:
        if b[1] - b[0] < mh * 0.4:
            if merged and (pend is None) and b[0] - merged[-1][1] < b[0] - b[0] + mh * 0.15 and False:
                pass
            pend = b if pend is None else (pend[0], b[1])
            continue
        if pend is not None:
            b = (pend[0], b[1]); pend = None
        merged.append(b)
    if pend is not None:
        if merged:
            merged[-1] = (merged[-1][0], pend[1])
        else:
            merged.append(pend)
    for y0, y1 in merged:
        cols = a[y0:y1].any(0)
        lh = y1 - y0
        g = gap_px or max(6, lh * 0.2)
        x, W = 0, len(cols)
        runs = []
        while x < W:
            if cols[x]:
                x0 = x
                while x < W and cols[x]:
                    x += 1
                runs.append([x0, x])
            x += 1
        words = []
        for r in runs:
            if words and r[0] - words[-1][1] < g:
                words[-1][1] = r[1]
            else:
                words.append(list(r))
        for x0, x1 in words:
            boxes.append((x0, y0, x1, y1))
    return boxes


def _torn(d, x0, y0, x1, y1, rnd, e, fill, tilt=0.0):
    pts = []
    n = max(6, int((x1 - x0) / 12)); m = max(3, int((y1 - y0) / 12))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for i in range(n + 1):
        pts.append((x0 + (x1 - x0) * i / n, y0 + rnd.uniform(-e, e * 0.5)))
    for i in range(1, m):
        pts.append((x1 + rnd.uniform(-e * 0.5, e * 0.7), y0 + (y1 - y0) * i / m))
    for i in range(n, -1, -1):
        pts.append((x0 + (x1 - x0) * i / n, y1 + rnd.uniform(-e * 0.5, e)))
    for i in range(m - 1, 0, -1):
        pts.append((x0 + rnd.uniform(-e * 0.7, e * 0.5), y0 + (y1 - y0) * i / m))
    if tilt:
        a = math.radians(tilt); ca, sa = math.cos(a), math.sin(a)
        pts = [(cx + (px - cx) * ca - (py - cy) * sa, cy + (px - cx) * sa + (py - cy) * ca) for px, py in pts]
    d.polygon(pts, fill=fill)


def _paper_words(size, alpha, p, seed=3):
    """mỗi từ một mảnh giấy xé, lệch nghiêng nhẹ (kiểu chữ cắt báo 'Chegando / Em breve', 'I keep it moving')"""
    w, h = size
    rnd = random.Random(seed)
    padx, pady = p.get("pad", [14, 8])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for (x0, y0, x1, y1) in word_boxes(alpha):
        _torn(d, x0 - padx, y0 - pady, x1 + padx, y1 + pady, rnd, float(p.get("edge", 4)),
              _rgb(p.get("color", "#F3EAD3")), rnd.uniform(-1, 1) * float(p.get("jitter", 2.5)))
    mask = img.split()[3]
    if p.get("crumple", True):
        cr = _crumple(size, seed + 1, 70)
        cr.putalpha(ImageChops.multiply(cr.split()[3], mask))
        img.alpha_composite(cr)
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 255))
    sh.putalpha(mask.point(lambda v: int(v * 0.5)))
    sh = sh.filter(ImageFilter.GaussianBlur(5))
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.alpha_composite(sh, (0, 4))
    out.alpha_composite(img)
    return out


def _marker(size, alpha, m, seed=9):
    """vệt bút dạ / băng keo vàng nham nhở sau từng từ (hoặc từng dòng)"""
    w, h = size
    rnd = random.Random(seed)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    boxes = word_boxes(alpha) if m.get("per_word", True) else word_boxes(alpha, gap_px=10 ** 6)
    col = _rgb(m.get("color", "#FFD21F"))
    for (x0, y0, x1, y1) in boxes:
        lh = y1 - y0
        padx, pady = lh * 0.12, lh * 0.06
        X0, Y0, X1, Y1 = x0 - padx, y0 + lh * 0.02 - pady, x1 + padx, y1 + pady
        _torn(d, X0, Y0, X1, Y1, rnd, lh * 0.07, col, rnd.uniform(-1.5, 1.5))
        for _k in range(3):  # sợi xơ ở 2 đầu
            yy = rnd.uniform(Y0, Y1)
            d.line([(X0 - rnd.uniform(2, lh * 0.25), yy), (X0 + 4, yy + rnd.uniform(-2, 2))], fill=col, width=max(2, int(lh * 0.05)))
            yy = rnd.uniform(Y0, Y1)
            d.line([(X1 - 4, yy), (X1 + rnd.uniform(2, lh * 0.25), yy + rnd.uniform(-2, 2))], fill=col, width=max(2, int(lh * 0.05)))
    return img


def _burst(size, bbox, b, seed=4):
    """tia truyện tranh toả ra từ tâm chữ (kiểu 'Ếch 68' / 'NEW STORY')"""
    w, h = size
    rnd = random.Random(seed)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = (bbox[0] + bbox[2]) / 2, (bbox[1] + bbox[3]) / 2
    rx, ry = (bbox[2] - bbox[0]) / 2, (bbox[3] - bbox[1]) / 2
    n = int(b.get("n", 16)); L = float(b.get("len", 0.55))
    col = _rgb(b.get("color", "#FFFFFF"))
    for i in range(n):
        a = 2 * math.pi * i / n + rnd.uniform(-0.12, 0.12)
        r0 = 1.08 + rnd.uniform(0, 0.15)
        r1 = r0 + L * rnd.uniform(0.6, 1.1)
        p0 = (cx + math.cos(a) * rx * r0, cy + math.sin(a) * ry * r0 * 1.15)
        p1 = (cx + math.cos(a) * rx * r1, cy + math.sin(a) * ry * r1 * 1.15)
        wd = max(3, ry * 0.09)
        nx, ny = -math.sin(a) * wd, math.cos(a) * wd
        d.polygon([(p0[0] - nx, p0[1] - ny), (p0[0] + nx, p0[1] + ny), p1], fill=col)
    return img


def _sparks(size, bbox, s_):
    """3 nét chớp ngắn ở góc trên-trái và dưới-phải (kiểu 'Chill day with me', 'Thank you')"""
    w, h = size
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = bbox
    u = max(8, (y1 - y0) * 0.09)
    col = _rgb(s_.get("color", "#FFFFFF")); ec = _rgb(s_.get("edge", "#1A1A1A"))
    for (cx, cy, base) in ((x0 - u * 0.6, y0 - u * 0.4, 200), (x1 + u * 0.6, y1 + u * 0.4, 20)):
        for k, da in enumerate((-35, 0, 35)):
            a = math.radians(base + da)
            p0 = (cx + math.cos(a) * u * 0.8, cy + math.sin(a) * u * 0.8)
            p1 = (cx + math.cos(a) * u * (2.4 if k == 1 else 1.9), cy + math.sin(a) * u * (2.4 if k == 1 else 1.9))
            d.line([p0, p1], fill=ec, width=int(u * 0.75))
            d.line([p0, p1], fill=col, width=int(u * 0.42))
    return img


def _paper(size, bbox, p, seed=3):
    """dải giấy kem mép xé + (tuỳ chọn) đinh ghim, nằm dưới chữ"""
    w, h = size
    rnd = random.Random(seed)
    padx, pady = p.get("pad", [34, 18])
    x0, y0, x1, y1 = bbox[0] - padx, bbox[1] - pady, bbox[2] + padx, bbox[3] + pady
    e = float(p.get("edge", 5))
    pts = []
    n = max(8, int((x1 - x0) / 14))
    for i in range(n + 1):
        pts.append((x0 + (x1 - x0) * i / n, y0 + rnd.uniform(-e, e * 0.4)))
    m = max(3, int((y1 - y0) / 14))
    for i in range(1, m):
        pts.append((x1 + rnd.uniform(-e * 0.4, e * 0.6), y0 + (y1 - y0) * i / m))
    for i in range(n, -1, -1):
        pts.append((x0 + (x1 - x0) * i / n, y1 + rnd.uniform(-e * 0.4, e)))
    for i in range(m - 1, 0, -1):
        pts.append((x0 + rnd.uniform(-e * 0.6, e * 0.4), y0 + (y1 - y0) * i / m))
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon(pts, fill=_rgb(p.get("color", "#F3EAD3")))
    # faint paper fibres
    fib = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fib)
    for _ in range(int((x1 - x0) * (y1 - y0) / 900)):
        fx, fy = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        fd.line([(fx, fy), (fx + rnd.uniform(-6, 6), fy + rnd.uniform(-2, 2))], fill=(120, 95, 60, 26), width=1)
    mask = img.split()[3]
    fib.putalpha(ImageChops.multiply(fib.split()[3], mask))
    img.alpha_composite(fib)
    if p.get("pin"):
        cx, cy = x0 + 6, (y0 + y1) / 2 - (y1 - y0) * 0.55
        r = max(7, (y1 - y0) * 0.16)
        d.line([(cx, cy), (cx + r * 0.3, cy + r * 3.2)], fill=(90, 70, 40, 255), width=max(2, int(r * 0.28)))
        d.ellipse([cx - r, cy - r * 0.8, cx + r, cy + r * 0.8], fill=_rgb(p.get("pin_color", "#C9A96B")))
        d.ellipse([cx - r * 0.45, cy - r * 0.45, cx + r * 0.1, cy], fill=(255, 245, 220, 200))
    # soft drop shadow under the paper
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 255))
    sh.putalpha(mask.point(lambda v: int(v * 0.45)))
    sh = sh.filter(ImageFilter.GaussianBlur(6))
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.alpha_composite(sh, (0, 4))
    out.alpha_composite(img)
    return out


def _card(size, bbox, c, seed=5):
    """thẻ bo góc nằm dưới chữ: nền + viền + (tuỳ chọn) tab trên đầu / 3 chấm cửa sổ / kính lúp tìm kiếm"""
    w, h = size
    padx, pady = c.get("pad", [44, 26])
    x0, y0, x1, y1 = bbox[0] - padx, bbox[1] - pady, bbox[2] + padx, bbox[3] + pady
    if c.get("dots"):
        y0 -= 34
    r = c.get("radius", 30); bw = c.get("bw", 6)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if c.get("tab"):
        tw = (x1 - x0) * 0.42
        d.rounded_rectangle([x0 + 8, y0 - 26, x0 + 8 + tw, y0 + r], radius=16, fill=_rgb(c["tab"]))
    d.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=_rgb(c.get("bg", "#FFF7E6")),
                        outline=_rgb(c.get("border", "#F26B1D")) if bw else None, width=int(bw))
    if c.get("dots"):
        for k, col in enumerate(("#3BC45A", "#F5C518", "#F0524A")):
            cx = x1 - 30 - k * 26
            d.ellipse([cx - 8, y0 + 12, cx + 8, y0 + 28], fill=_rgb(col))
    if c.get("search"):
        cx, cy, rr = x0 + 6, y0 + 6, max(16, (y1 - y0) * 0.22)
        d.line([(cx + rr * 0.6, cy + rr * 0.6), (cx + rr * 1.5, cy + rr * 1.5)], fill=_rgb("#C8102E"), width=int(rr * 0.45))
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=_rgb("#FFFFFF"), outline=_rgb("#1A1A1A"), width=int(rr * 0.28))
    mask = img.split()[3]
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 255))
    sh.putalpha(mask.point(lambda v: int(v * 0.35)))
    sh = sh.filter(ImageFilter.GaussianBlur(7))
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.alpha_composite(sh, (0, 5))
    out.alpha_composite(img)
    return out


def _glitch(txt, g, scale):
    """2 bản sao lệch màu xanh/đỏ + vài lát cắt trượt ngang"""
    off = int(g[0] * scale)
    size = txt.size
    alpha = txt.split()[3]
    out = Image.new("RGBA", size, (0, 0, 0, 0))
    for dx, col in ((-off, g[1] if len(g) > 1 else "#00E5FF"), (off, g[2] if len(g) > 2 else "#FF2D55")):
        c = Image.new("RGBA", size, _rgb(col)); c.putalpha(alpha.point(lambda v: int(v * 0.85)))
        out.alpha_composite(c, (dx, 0))
    out.alpha_composite(txt)
    rnd = random.Random(11)
    bb = alpha.getbbox()
    if bb:
        for _ in range(2):
            y = rnd.randint(bb[1] + (bb[3] - bb[1]) // 4, max(bb[1] + 1, bb[3] - (bb[3] - bb[1]) // 4)); hh = rnd.randint(3, max(4, (bb[3] - bb[1]) // 12))
            strip = out.crop((0, y, size[0], y + hh))
            out.paste((0, 0, 0, 0), (0, y, size[0], y + hh))
            out.alpha_composite(strip, (rnd.choice((-1, 1)) * rnd.randint(off, off * 2), y))
    return out


def extra_pad(st, size):
    p = 0
    for w, _c in st.get("strokes") or []:
        p += w
    if st.get("sticker"):
        p += st["sticker"][0]
    if st.get("extrude"):
        p += st["extrude"][0]
    if st.get("glow"):
        p += st["glow"][1] * 2
    if st.get("paper"):
        p += max(st["paper"].get("pad", [34, 18])) + 10
    if st.get("card"):
        p += max(st["card"].get("pad", [44, 26])) + 44
    if st.get("glitch"):
        p += st["glitch"][0] * 3
    if st.get("burst"):
        p += size * 0.9
    if st.get("sparks"):
        p += size * 0.35
    if st.get("marker"):
        p += size * 0.3
    return int(p * (size / max(1, st.get("_base_size", size))) + 4) if p else 0


def apply(layer, st, scale=1.0):
    """layer: RGBA chỉ có chữ. Trả về (layer_mới, under) - under là lớp nằm dưới (giấy)"""
    keys = ("fill", "strokes", "extrude", "glow", "paper", "sticker", "card", "glitch", "marker", "burst", "sparks")
    if not any(st.get(k) for k in keys):
        return layer, None
    size = layer.size
    alpha = layer.split()[3]
    bbox = alpha.getbbox()
    if not bbox:
        return layer, None
    txt = layer
    if st.get("fill"):
        fimg = _fill_image(size, bbox, st["fill"])
        # keep highlighted words / icons that are not the main colour? simple: recolour everything
        fimg.putalpha(ImageChops.multiply(fimg.split()[3], alpha))
        txt = fimg
    out = Image.new("RGBA", size, (0, 0, 0, 0))
    rings = []
    acc = 0.0
    for w, c in (st.get("strokes") or []):
        acc += w * scale
        rings.append((acc, c))
    if st.get("sticker"):
        acc += st["sticker"][0] * scale
        rings.append((acc, st["sticker"][1]))
    outer = dilate(alpha, acc) if rings else alpha
    if st.get("glow"):
        gc, gr, go = st["glow"]
        g = Image.new("RGBA", size, _rgb(gc))
        g.putalpha(outer.filter(ImageFilter.GaussianBlur(gr * scale)).point(lambda v: min(255, int(v * go * 1.6))))
        out.alpha_composite(g)
        g2 = Image.new("RGBA", size, _rgb(gc))
        g2.putalpha(outer.filter(ImageFilter.GaussianBlur(gr * scale * 0.35)).point(lambda v: min(255, int(v * go))))
        out.alpha_composite(g2)
    if st.get("extrude"):
        depth, ec = st["extrude"][0] * scale, st["extrude"][1]
        ex, ey = (st["extrude"][2], st["extrude"][3]) if len(st["extrude"]) >= 4 else (1, 1)
        sol = Image.new("RGBA", size, _rgb(ec))
        steps = max(1, int(depth))
        for k in range(steps, 0, -1):
            layer_k = sol.copy()
            layer_k.putalpha(outer)
            out.alpha_composite(layer_k, (int(ex * k), int(ey * k)))
    for r, c in reversed(rings):
        ring = Image.new("RGBA", size, _rgb(c))
        ring.putalpha(dilate(alpha, r))
        out.alpha_composite(ring)
    out.alpha_composite(txt)
    if st.get("glitch"):
        out = _glitch(out, st["glitch"], scale)
    unders = []
    if st.get("burst"):
        unders.append(_burst(size, bbox, st["burst"]))
    if st.get("paper"):
        unders.append(_paper_words(size, alpha, st["paper"]) if st["paper"].get("per_word") else _paper(size, bbox, st["paper"]))
    elif st.get("card"):
        unders.append(_card(size, bbox, st["card"]))
    if st.get("marker"):
        unders.append(_marker(size, alpha, st["marker"]))
    if st.get("sparks"):
        unders.append(_sparks(size, (dilate(alpha, acc).getbbox() or bbox) if rings else bbox, st["sparks"]))
    under = None
    for u in unders:
        if under is None:
            under = u
        else:
            under.alpha_composite(u)
    return out, under
