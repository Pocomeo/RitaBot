#!/usr/bin/env python3
"""Synthesise a small royalty-free SFX kit (48 kHz stereo WAV) so every render
can have the TikTok "sound design" layer without downloading anything:

  whoosh   - airy swipe for title-in / transitions
  swoosh_s - short swipe for quick cuts
  pop      - bubble pop for dish names / stickers
  ding     - bright bell for price / end card / "must try"
  sparkle  - glittery chime for cute styles
  boom     - sub-bass hit for punch-zoom / reveal
  riser    - 1.5 s build before the money shot
  click    - camera shutter / tap
  tick     - typewriter tick for list items
  sizzle   - 2 s pan sizzle bed (layer under BBQ / hotpot shots, low volume)
  kaching  - cash register for cheap prices ('binh dan', 'hat de')
  boing    - springy pop for stickers / labels

  python make_sfx.py --out ~/.cache/tiktok-food-review-edit/sfx
Real recorded SFX (CapCut library, Epidemic, freesound CC0) sound better;
drop them in the same folder with these names and render.py will use them.
"""
import argparse, math, os, random, struct, wave

SR = 48000


def write(path, samples):
    peak = max(1e-9, max(abs(s) for s in samples))
    g = 0.89 / peak
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        fr = bytearray()
        for s in samples:
            v = int(max(-1, min(1, s * g)) * 32767)
            fr += struct.pack("<hh", v, v)
        w.writeframes(bytes(fr))


def noise(n, seed=1):
    r = random.Random(seed)
    return [r.uniform(-1, 1) for _ in range(n)]


def lowpass(x, fc_fn):
    y, prev = [], 0.0
    for i, s in enumerate(x):
        fc = fc_fn(i)
        a = 1 - math.exp(-2 * math.pi * fc / SR)
        prev += a * (s - prev)
        y.append(prev)
    return y


def env(n, att, rel, shape=2.0):
    out = []
    for i in range(n):
        t = i / SR
        if t < att:
            out.append((t / att) ** shape)
        else:
            out.append(max(0.0, 1 - (t - att) / rel) ** shape)
    return out


def whoosh(d=0.55, seed=2):
    n = int(SR * d)
    x = noise(n, seed)
    lp = lowpass(x, lambda i: 300 + 5200 * math.sin(math.pi * i / n) ** 2)
    e = env(n, d * 0.45, d * 0.55, 1.6)
    return [lp[i] * e[i] for i in range(n)]


def pop(d=0.13):
    n = int(SR * d)
    out = []
    ph = 0
    for i in range(n):
        t = i / SR
        f = 900 * math.exp(-t * 28) + 260
        ph += 2 * math.pi * f / SR
        out.append(math.sin(ph) * math.exp(-t * 38))
    return out


def ding(d=1.4):
    n = int(SR * d)
    parts = [(1568, 1.0, 3.0), (3136, 0.45, 5.0), (4704, 0.25, 7.5), (2093, 0.3, 4.0)]
    return [sum(a * math.sin(2 * math.pi * f * i / SR) * math.exp(-k * i / SR) for f, a, k in parts)
            * min(1, i / 96) for i in range(n)]


def sparkle(d=1.0, seed=5):
    n = int(SR * d)
    out = [0.0] * n
    r = random.Random(seed)
    for k in range(9):
        st = int(r.uniform(0, 0.55) * SR)
        f = r.choice([2637, 3136, 3520, 3951, 4186, 4699])
        for i in range(st, min(n, st + int(0.4 * SR))):
            t = (i - st) / SR
            out[i] += 0.5 * math.sin(2 * math.pi * f * t) * math.exp(-t * 11)
    return out


def boom(d=0.9):
    n = int(SR * d)
    out, ph = [], 0
    for i in range(n):
        t = i / SR
        f = 40 + 90 * math.exp(-t * 9)
        ph += 2 * math.pi * f / SR
        out.append(math.tanh(1.6 * math.sin(ph)) * math.exp(-t * 4.5) * min(1, i / 48))
    return out


def riser(d=1.5, seed=8):
    n = int(SR * d)
    x = noise(n, seed)
    lp = lowpass(x, lambda i: 200 + 7000 * (i / n) ** 2)
    out, ph = [], 0
    for i in range(n):
        p = i / n
        ph += 2 * math.pi * (180 + 900 * p * p) / SR
        out.append((0.7 * lp[i] + 0.25 * math.sin(ph)) * p ** 1.8)
    return out


def click(d=0.09, seed=9):
    n = int(SR * d)
    x = noise(n, seed)
    return [x[i] * math.exp(-i / SR * 120) + 0.3 * math.sin(2 * math.pi * 2200 * i / SR) * math.exp(-i / SR * 200) for i in range(n)]


def tick(d=0.05, seed=10):
    n = int(SR * d)
    x = noise(n, seed)
    return [x[i] * math.exp(-i / SR * 260) for i in range(n)]


def sizzle(d=2.5, seed=11):
    n = int(SR * d)
    r = random.Random(seed)
    base = lowpass(noise(n, seed), lambda _: 6500)
    out = []
    for i in range(n):
        crack = r.uniform(-1, 1) * 3 if r.random() < 0.0016 else 0
        out.append(base[i] * (0.35 + 0.15 * math.sin(i / SR * 7)) + crack)
    out = lowpass(out, lambda _: 9000)
    f = int(0.15 * SR)
    return [s * min(1, i / f, (n - i) / f) for i, s in enumerate(out)]


def kaching(d=1.0, seed=12):
    """cash-register: two metallic clicks then a bright bell"""
    n = int(SR * d)
    out = [0.0] * n
    for st in (0, int(0.07 * SR)):
        for i, v in enumerate(click(0.05, seed + st)):
            if st + i < n:
                out[st + i] += 0.8 * v
    b0 = int(0.12 * SR)
    parts = [(2637, 1.0, 5.0), (3951, 0.6, 6.5), (5274, 0.35, 9.0)]
    for i in range(b0, n):
        t = (i - b0) / SR
        out[i] += sum(a * math.sin(2 * math.pi * f * t) * math.exp(-k * t) for f, a, k in parts)
    return out


def boing(d=0.45):
    n = int(SR * d)
    out, ph = [], 0
    for i in range(n):
        t = i / SR
        f = 220 + 160 * math.sin(2 * math.pi * 9 * t) * math.exp(-t * 5) + 120 * t
        ph += 2 * math.pi * f / SR
        out.append(math.sin(ph) * math.exp(-t * 6) * min(1, i / 64))
    return out


KIT = {"kaching": kaching, "boing": boing, "whoosh": whoosh, "swoosh_s": lambda: whoosh(0.28, 4), "pop": pop, "ding": ding, "sparkle": sparkle,
       "boom": boom, "riser": riser, "click": click, "tick": tick, "sizzle": sizzle}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.expanduser("~/.cache/tiktok-food-review-edit/sfx"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for name, fn in KIT.items():
        p = os.path.join(a.out, name + ".wav")
        if not os.path.exists(p):
            write(p, fn())
    print("sfx kit ->", a.out)
