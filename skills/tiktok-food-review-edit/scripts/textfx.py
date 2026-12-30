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
    elif typ == "shine":
        sh = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        sd.polygon([(bw * 0.05, 0), (bw * 0.22, 0), (bw * 0.12, bh), (-bw * 0.05, bh)], fill=(255, 255, 255, 120))
        sd.rectangle([0, int(bh * 0.08), bw, int(bh * 0.2)], fill=(255, 255, 255, 60))
        base.alpha_composite(sh)
    full = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    full.paste(base, (x0, y0))
    return full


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
    return int(p * (size / max(1, st.get("_base_size", size))) + 4) if p else 0


def apply(layer, st, scale=1.0):
    """layer: RGBA chỉ có chữ. Trả về (layer_mới, under) - under là lớp nằm dưới (giấy)"""
    keys = ("fill", "strokes", "extrude", "glow", "paper", "sticker", "card", "glitch")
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
    under = _paper(size, bbox, st["paper"]) if st.get("paper") else (_card(size, bbox, st["card"]) if st.get("card") else None)
    return out, under
