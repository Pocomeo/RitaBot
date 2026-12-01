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
  meme set - vine_boom, record_scratch, sad_trombone, bonk, airhorn, dun_dun_dun,
             slide_down, slide_up, crickets, drumroll, tada (all synthesised, no copyright)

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


def vine_boom(d=1.4):
    """deep meme boom with a short room tail"""
    n = int(SR * d)
    dry = boom(0.9)
    out = [0.0] * n
    for i, v in enumerate(dry):
        out[i] += 1.2 * math.tanh(2.2 * v)
    for dly, g in ((int(0.045 * SR), 0.35), (int(0.09 * SR), 0.22), (int(0.16 * SR), 0.12)):
        for i, v in enumerate(dry):
            if i + dly < n:
                out[i + dly] += g * v
    return out


def record_scratch(d=0.7, seed=21):
    n = int(SR * d)
    r = random.Random(seed)
    out, ph = [], 0
    for i in range(n):
        t = i / SR
        f = 900 + 700 * math.sin(2 * math.pi * 7 * t) - 600 * t
        ph += 2 * math.pi * f / SR
        out.append((0.55 * math.sin(ph) + 0.45 * r.uniform(-1, 1)) * math.exp(-t * 2.2) * min(1, i / 40))
    return lowpass(out, lambda _: 5000)


def sad_trombone(d=2.2):
    notes = [(392, 0.45), (370, 0.45), (349, 0.45), (330, 0.85)]
    out = []
    for f0, dur in notes:
        m = int(SR * dur)
        ph = 0
        for i in range(m):
            t = i / SR
            f = f0 * (1 - (0.03 * t / dur if dur > 0.6 else 0)) * (1 + 0.012 * math.sin(2 * math.pi * 6 * t))
            ph += 2 * math.pi * f / SR
            v = sum(math.sin(k * ph) / k ** 1.3 for k in range(1, 7))
            out.append(v * min(1, i / 300, (m - i) / 600))
    return out


def bonk(d=0.35):
    n = int(SR * d)
    out, ph = [], 0
    for i in range(n):
        t = i / SR
        f = 520 * math.exp(-t * 6) + 180
        ph += 2 * math.pi * f / SR
        out.append((math.sin(ph) + 0.4 * math.sin(2.7 * ph)) * math.exp(-t * 14))
    return out


def airhorn(d=1.1):
    n = int(SR * d)
    out = []
    for i in range(n):
        t = i / SR
        v = 0.0
        for f in (466, 470, 554, 700):
            ph = 2 * math.pi * f * t
            v += (2 * ((ph / (2 * math.pi)) % 1) - 1) * 0.25  # saw
        gate = 1 if (t < 0.28 or 0.36 < t) else 0.05
        out.append(math.tanh(1.4 * v) * gate * min(1, i / 200, (n - i) / 2000))
    return lowpass(out, lambda _: 4200)


def dun_dun_dun(d=2.0):
    out = []
    for f0, dur in ((196, 0.35), (185, 0.35), (147, 1.3)):
        m = int(SR * dur)
        for i in range(m):
            t = i / SR
            v = sum(math.sin(2 * math.pi * f0 * k * t) / k for k in range(1, 6))
            out.append(math.tanh(1.2 * v) * math.exp(-t * (1.2 if dur > 1 else 5)) * min(1, i / 100))
    return out


def slide_whistle(d=0.9, up=False):
    n = int(SR * d)
    out, ph = [], 0
    for i in range(n):
        p = i / n
        f = (500 + 1500 * p) if up else (2000 - 1500 * p)
        ph += 2 * math.pi * f / SR
        out.append(math.sin(ph) * min(1, i / 300, (n - i) / 600))
    return out


def crickets(d=2.5, seed=30):
    n = int(SR * d)
    out = [0.0] * n
    r = random.Random(seed)
    t0 = 0.1
    while t0 < d - 0.3:
        for c in range(3):
            st = int((t0 + c * 0.055) * SR)
            for i in range(st, min(n, st + int(0.035 * SR))):
                t = (i - st) / SR
                out[i] += math.sin(2 * math.pi * 4400 * t) * math.sin(math.pi * t / 0.035) * 0.6
        t0 += r.uniform(0.55, 0.8)
    return out


def drumroll(d=1.6, seed=40):
    n = int(SR * d)
    out = [0.0] * n
    r = random.Random(seed)
    step = int(0.034 * SR)
    for st in range(0, n - step, step):
        g = 0.35 + 0.65 * st / n
        for i in range(st, st + step):
            t = (i - st) / SR
            out[i] += r.uniform(-1, 1) * math.exp(-t * 60) * g
    hit = int((d - 0.25) * SR)
    for i in range(hit, n):
        t = (i - hit) / SR
        out[i] += (r.uniform(-1, 1) * 0.6 + math.sin(2 * math.pi * 70 * t)) * math.exp(-t * 9)
    return lowpass(out, lambda _: 7000)


def tada(d=1.4):
    n = int(SR * d)
    out = [0.0] * n
    for st_s, fs in ((0.0, (523, 659)), (0.14, (784, 1047, 1319))):
        st = int(st_s * SR)
        for i in range(st, n):
            t = (i - st) / SR
            out[i] += sum(math.sin(2 * math.pi * f * t) * 0.3 * math.exp(-t * 2.2) for f in fs)
    return out


KIT = {"vine_boom": vine_boom, "record_scratch": record_scratch, "sad_trombone": sad_trombone, "bonk": bonk,
       "airhorn": airhorn, "dun_dun_dun": dun_dun_dun, "slide_down": slide_whistle,
       "slide_up": lambda: slide_whistle(0.9, True), "crickets": crickets, "drumroll": drumroll, "tada": tada, "kaching": kaching, "boing": boing, "whoosh": whoosh, "swoosh_s": lambda: whoosh(0.28, 4), "pop": pop, "ding": ding, "sparkle": sparkle,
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
