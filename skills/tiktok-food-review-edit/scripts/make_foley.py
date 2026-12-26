#!/usr/bin/env python3
"""Foley đồ ăn + âm cute, tổng hợp bằng mô hình vật lý (không bản quyền, không cần tải gì).

- Bọt nước: mô hình Minnaert (bọt khí trong chất lỏng kêu ở tần số ~3/r, cao dần khi bọt nổi lên).
  Ghép hàng trăm bọt thành nước sôi, rót nước, soda xì, sốt sệt.
- Va chạm cứng (đá, ly, chén, đũa, dao thớt): tổng hợp mode (các tần số riêng không điều hoà, tắt dần).
- Giòn / vỏ cua / trứng: chuỗi xung nứt ngẫu nhiên qua lọc dải.
- Cute: tông sạch, hài âm nhẹ, pitch bend, hộp nhạc, xylophone.

Mỗi âm có 3 BIẾN THỂ (name, name~2, name~3) khác seed, cao độ, nhịp; render.py tự xoay vòng biến thể
để cùng 1 âm dùng nhiều lần trong video không bị lặp y chang.

  python make_foley.py --out ~/.cache/tiktok-food-review-edit/sfx     (sfx_lib tự gọi khi cần)
  python make_foley.py --list
"""
import argparse, os, wave

import numpy as np

SR = 48000
VARIANTS = 3


def _t(d):
    return np.arange(int(SR * d)) / SR


def _norm(x, peak=0.89):
    m = np.max(np.abs(x)) or 1.0
    return x * (peak / m)


def _write(path, x, width=0.25, seed=0):
    x = _norm(np.asarray(x, np.float64))
    rng = np.random.default_rng(seed + 99)
    d = int(SR * 0.00035 * rng.uniform(0.5, 1.0))  # tiny Haas delay = a bit of stereo air
    L = x
    R = (1 - width) * x + width * np.concatenate([np.zeros(d), x[:-d or None]])
    st = np.stack([L, R], 1)
    pcm = (np.clip(st, -1, 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def _lp(x, fc):
    a = 1 - np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x); p = 0.0
    for i, s in enumerate(x):
        p += a * (s - p); y[i] = p
    return y


def _bp(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    # soft skirt
    return np.fft.irfft(X, len(x))


def _fade(x, fi=0.004, fo=0.03):
    n = len(x); a = int(SR * fi); b = int(SR * fo)
    if a:
        x[:a] *= np.linspace(0, 1, a)
    if b:
        x[-b:] *= np.linspace(1, 0, b)
    return x


# ---------------------------------------------------------------- building blocks
def bubble(f0, d=None, amp=1.0, rise=None):
    """single Minnaert bubble: damped sine whose pitch rises as it goes up"""
    d = d or min(0.12, 6 / f0 + 0.01)
    t = _t(d)
    rise = rise if rise is not None else 0.1 * f0
    damp = 0.13 * f0 + 0.0072 * f0 ** 1.5
    ph = 2 * np.pi * (f0 * t + 0.5 * rise * t ** 2 / d)
    return amp * np.sin(ph) * np.exp(-damp * t / 3)


def mix(*sigs):
    n = max(len(x) for x in sigs)
    out = np.zeros(n)
    for x in sigs:
        out[: len(x)] += x
    return out


def scatter(n_len, events, rng):
    out = np.zeros(n_len)
    for at, sig in events:
        i = int(at * SR)
        if i >= n_len:
            continue
        j = min(n_len, i + len(sig))
        out[i:j] += sig[: j - i]
    return out


def modal(freqs, decays, amps, d):
    t = _t(d)
    return sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / dc) for f, dc, a in zip(freqs, decays, amps))


def noise(d, rng):
    return rng.uniform(-1, 1, int(SR * d))


def tone(f, d, harm=(1.0,), att=0.004, dec=6.0, bend=0.0, vib=0.0, vibf=7.0):
    t = _t(d)
    fi = f * (1 + bend * t / d) * (1 + vib * np.sin(2 * np.pi * vibf * t))
    ph = 2 * np.pi * np.cumsum(fi) / SR
    x = sum(h * np.sin((k + 1) * ph) for k, h in enumerate(harm))
    env = np.minimum(1, t / att) * np.exp(-dec * t)
    return x * env


# ---------------------------------------------------------------- food foley
def boil(seed, d=2.6):
    """lẩu sôi / nồi sôi / nước dùng sủi"""
    rng = np.random.default_rng(seed)
    n = int(SR * d)
    ev = [(rng.uniform(0, d), bubble(rng.uniform(140, 520) * (0.9 + 0.1 * seed), amp=rng.uniform(0.3, 1.0)))
          for _ in range(int(55 * d))]
    ev += [(rng.uniform(0, d), bubble(rng.uniform(600, 1400), amp=rng.uniform(0.1, 0.35))) for _ in range(int(40 * d))]
    x = scatter(n, ev, rng) + 0.05 * _lp(noise(d, rng), 300)
    return _fade(x, 0.15, 0.4)


def pour(seed, d=1.6):
    """rót nước / trà vào ly: dòng bọt nhỏ + cộng hưởng cao dần khi ly đầy"""
    rng = np.random.default_rng(seed)
    n = int(SR * d)
    ev = []
    for _ in range(int(380 * d)):
        at = rng.uniform(0, d)
        fill = at / d
        ev.append((at, bubble(rng.uniform(700, 2200) * (1 + 0.6 * fill), amp=rng.uniform(0.15, 0.6))))
    x = scatter(n, ev, rng)
    hiss = _bp(noise(d, rng), 2500, 7000) * 0.08
    t = _t(d)
    res = np.sin(2 * np.pi * np.cumsum(450 + 900 * (t / d) ** 1.3) / SR) * 0.06 * (0.4 + rng.uniform(0, 0.2))
    return _fade(x + hiss + res * np.exp(-((t - d / 2) / d) ** 2), 0.08, 0.25)


def sauce(seed, d=1.3):
    """rưới sốt sệt / phô mai / mật ong: bọt to, chậm, 'óc ách' ướt"""
    rng = np.random.default_rng(seed)
    n = int(SR * d)
    ev = [(rng.uniform(0, d * 0.9), bubble(rng.uniform(90, 260), d=0.09, amp=rng.uniform(0.5, 1.0), rise=rng.uniform(30, 120)))
          for _ in range(int(16 * d))]
    x = scatter(n, ev, rng) + 0.04 * _lp(noise(d, rng), 900)
    return _fade(x, 0.02, 0.25)


def ice(seed, d=0.9):
    """đá viên rơi vào ly"""
    rng = np.random.default_rng(seed)
    n = int(SR * d)
    ev = []
    at = 0.0
    for k in range(rng.integers(3, 6)):
        base = rng.uniform(2300, 3400)
        fr = [base, base * 1.58, base * 2.31, base * 3.1]
        m = modal(fr, [0.05, 0.035, 0.025, 0.015], [1, 0.6, 0.4, 0.25], 0.25) * (0.9 ** k)
        tick = _bp(noise(0.01, rng), 3000, 9000) * 0.3
        m[: len(tick)] += tick
        ev.append((at, m))
        at += rng.uniform(0.04, 0.16)
    return _fade(scatter(n, ev, rng), 0.0005, 0.1)


def fizz(seed, d=1.8):
    """soda / nước có ga xì bọt"""
    rng = np.random.default_rng(seed)
    n = int(SR * d)
    ev = [(rng.uniform(0, d) ** 1.6 / d ** 0.6, bubble(rng.uniform(3000, 7500), amp=rng.uniform(0.05, 0.3)))
          for _ in range(int(900 * d))]
    t = _t(d)
    x = scatter(n, ev, rng) + _bp(noise(d, rng), 4000, 12000) * 0.05 * np.exp(-t * 1.5)
    return _fade(x * np.exp(-t * 0.9), 0.003, 0.3)


def can_open(seed, d=1.2):
    """khui lon nước ngọt: tách + xì + bọt"""
    rng = np.random.default_rng(seed)
    t = _t(d)
    click = np.zeros_like(t)
    c = modal([1900, 3100, 4700], [0.006, 0.004, 0.003], [1, 0.7, 0.4], 0.03)
    click[: len(c)] += c
    pss = _bp(noise(d, rng), 2500, 11000) * np.exp(-((t - 0.05) / 0.12) ** 2 * (t > 0.05) - 2.5 * t) * (t > 0.02) * 0.7
    fz = np.concatenate([np.zeros(int(0.12 * SR)), fizz(seed + 7, d - 0.12) * 0.35])[: len(t)]
    return _fade(click + pss + fz, 0.0005, 0.2)


def chop(seed, d=0.9, n_hits=None):
    """dao chặt thớt (1 nhát hoặc băm nhanh)"""
    rng = np.random.default_rng(seed)
    n = int(SR * d)
    hits = n_hits or rng.integers(1, 2)
    ev = []
    at = 0.0
    for _ in range(hits):
        t = _t(0.12)
        thump = np.sin(2 * np.pi * rng.uniform(85, 120) * t) * np.exp(-t * 45)
        knock = _bp(noise(0.12, rng), 600, 1800) * np.exp(-t * 70) * 0.7
        blade = modal([rng.uniform(2800, 3600), 5200], [0.012, 0.008], [0.25, 0.12], 0.12)
        ev.append((at, thump + knock + blade))
        at += rng.uniform(0.11, 0.17)
    return _fade(scatter(n, ev, rng), 0.0005, 0.05)


def chop_fast(seed):
    return chop(seed, 1.0, n_hits=6)


def crack(seed, d=0.35, lo=900, hi=6000, dens=140):
    """bẻ vỏ cua / ghẹ / tôm, tách vỏ ốc: chuỗi xung nứt"""
    rng = np.random.default_rng(seed)
    n = int(SR * d)
    ev = []
    for _ in range(int(dens * d)):
        at = abs(rng.normal(0.06, 0.06))
        L = int(SR * rng.uniform(0.0015, 0.006))
        ev.append((at, rng.uniform(-1, 1, L) * np.exp(-np.arange(L) / (L / 3)) * rng.uniform(0.3, 1)))
    x = scatter(n, ev, rng)
    return _fade(_bp(x, lo, hi), 0.0005, 0.05)


def egg_crack(seed, d=0.7):
    """đập trứng: cạch + nứt + rơi ướt"""
    rng = np.random.default_rng(seed)
    n = int(SR * d)
    k = crack(seed, 0.18, 1500, 7000, 260)
    tap = modal([1200, 2700], [0.01, 0.006], [0.6, 0.3], 0.05)
    x = np.zeros(n)
    for j in range(2):
        b = bubble(rng.uniform(250, 420), 0.07) * 0.6
        i = int(SR * (0.3 + 0.07 * j))
        x[i:i + len(b)] += b[: n - i]
    x[: len(tap)] += tap
    x[: len(k)] += k
    return _fade(x, 0.0005, 0.06)


def clink(seed, d=0.8):
    """chạm ly / chén sứ / muỗng vào chén (không phải cụng ly rượu)"""
    rng = np.random.default_rng(seed)
    b = rng.uniform(1800, 2600)
    x = modal([b, b * 2.32, b * 4.25, b * 6.6], [0.25, 0.15, 0.08, 0.05], [1, 0.5, 0.25, 0.12], d)
    if rng.uniform() < 0.6:  # tiny second bounce
        x2 = np.pad(modal([b * 1.01, b * 2.3], [0.08, 0.05], [0.35, 0.15], d - 0.09), (int(0.09 * SR), 0))[: len(x)]
        x = x + x2
    return _fade(x, 0.0003, 0.1)


def chopsticks(seed, d=0.35):
    """đũa gõ / gắp: 2 tiếng gỗ khô"""
    rng = np.random.default_rng(seed)
    n = int(SR * d)
    ev = []
    for k in range(2):
        b = rng.uniform(1500, 2100)
        ev.append((k * rng.uniform(0.07, 0.11), modal([b, b * 2.7, b * 4.1], [0.012, 0.008, 0.005], [1, 0.5, 0.3], 0.06)))
    return _fade(scatter(n, ev, rng), 0.0003, 0.05)


def sizzle_pour(seed, d=2.0):
    """rưới sốt / thả thịt lên chảo nóng: xèo bùng lên rồi lắng"""
    rng = np.random.default_rng(seed)
    t = _t(d)
    n = int(SR * d)
    env = np.minimum(1, t / 0.05) * (0.35 + 0.65 * np.exp(-t * 1.6))
    hiss = _bp(noise(d, rng), 1800, 12000) * env
    ev = [(rng.uniform(0, d) ** 1.4 / d ** 0.4, rng.uniform(-1, 1, int(SR * 0.002)) * rng.uniform(0.3, 1.2))
          for _ in range(int(700 * d))]
    pops = _bp(scatter(n, ev, rng), 1500, 9000)
    return _fade(0.5 * hiss + pops * env, 0.01, 0.35)


def wok_toss(seed, d=1.1):
    """đảo chảo / xóc chảo: kim loại lăn + vù + xèo"""
    rng = np.random.default_rng(seed)
    t = _t(d)
    scrape = _bp(noise(d, rng), 900, 4000) * np.exp(-((t - 0.25) / 0.12) ** 2) * 0.6
    metal = np.pad(modal([420, 1130, 2150], [0.2, 0.12, 0.07], [0.5, 0.3, 0.2], d - 0.2), (int(0.2 * SR), 0))[: len(t)]
    whoo = _bp(noise(d, rng), 300, 1500) * np.exp(-((t - 0.45) / 0.15) ** 2) * 0.5
    sz = sizzle_pour(seed + 3, d) * 0.4
    return _fade(scrape + metal * 0.5 + whoo + sz, 0.01, 0.2)


def steam(seed, d=1.4):
    """mở nắp nồi / xửng hấp bốc khói: xì hơi êm"""
    rng = np.random.default_rng(seed)
    t = _t(d)
    env = np.minimum(1, t / 0.15) * np.exp(-t * 1.4)
    lid = modal([780, 1650, 2900], [0.12, 0.06, 0.04], [0.4, 0.25, 0.1], d)
    return _fade(_bp(noise(d, rng), 1200, 6500) * env * 0.8 + lid * 0.6, 0.002, 0.3)


def gulp(seed, d=0.9):
    """nuốt / uống ực: 2–3 tiếng ực trầm"""
    rng = np.random.default_rng(seed)
    n = int(SR * d)
    ev = [(k * rng.uniform(0.22, 0.3), mix(bubble(rng.uniform(170, 260), d=0.12, amp=1.0, rise=rng.uniform(60, 140)),
                                            bubble(rng.uniform(380, 520), d=0.06, amp=0.4))) for k in range(rng.integers(2, 4))]
    return _fade(_lp(scatter(n, ev, rng), 2500), 0.002, 0.08)


def stir_cup(seed, d=1.3):
    """khuấy cà phê / trà: muỗng chạm thành ly nhịp đều"""
    rng = np.random.default_rng(seed)
    n = int(SR * d)
    ev = []
    at = 0.02
    b = rng.uniform(2600, 3300)
    while at < d - 0.1:
        ev.append((at, modal([b * rng.uniform(0.98, 1.02), b * 2.4], [0.04, 0.025], [0.5, 0.2], 0.1)))
        at += rng.uniform(0.17, 0.23)
    return _fade(scatter(n, ev, rng), 0.0005, 0.08)


def crispy(seed, d=0.55):
    """cắn giòn rụm (bánh tráng, da heo, gà rán) - dùng khi thiếu âm cắn thật"""
    rng = np.random.default_rng(seed)
    x = crack(seed, d, 700, 9000, 520)
    t = _t(d)
    body = _lp(noise(d, rng), 500) * np.exp(-t * 18) * 0.6
    return _fade(x + body, 0.0005, 0.08)


# ---------------------------------------------------------------- cute
def cute_pop(seed):
    rng = np.random.default_rng(seed)
    f = rng.uniform(900, 1300)
    return _fade(tone(f, 0.16, (1, 0.3), att=0.002, dec=28, bend=1.1), 0.0005, 0.03)


def squeak(seed):
    """đồ chơi bóp kêu chít chít"""
    rng = np.random.default_rng(seed)
    f = rng.uniform(1100, 1500)
    a = tone(f, 0.18, (1, 0.5, 0.25), att=0.01, dec=6, bend=0.35, vib=0.03, vibf=30)
    b = tone(f * 0.85, 0.16, (1, 0.5, 0.25), att=0.01, dec=8, bend=-0.3, vib=0.03, vibf=30)
    return _fade(np.concatenate([a, np.zeros(int(0.03 * SR)), b]), 0.002, 0.03)


def twinkle(seed):
    """hộp nhạc lấp lánh: arpeggio trưởng cao"""
    rng = np.random.default_rng(seed)
    root = 1046.5 * 2 ** (rng.integers(-2, 3) / 12)
    notes = [root, root * 1.26, root * 1.498, root * 2, root * 2.52][:: (1 if seed % 2 else -1)]
    out = np.zeros(int(SR * 1.3))
    for k, f in enumerate(notes):
        s = tone(f, 0.9, (1, 0.0, 0.18, 0.0, 0.05), att=0.001, dec=4.5)
        i = int(k * 0.085 * SR)
        out[i:i + len(s)] += s[: len(out) - i] * (0.9 ** k)
    return _fade(out, 0.0005, 0.2)


def xylo(seed, up=True):
    rng = np.random.default_rng(seed)
    scale = [0, 2, 4, 7, 9, 12]
    base = 523.25 * 2 ** (rng.integers(-2, 3) / 12)
    seq = scale if up else scale[::-1]
    out = np.zeros(int(SR * 1.0))
    for k, s in enumerate(seq):
        f = base * 2 ** (s / 12)
        n = tone(f, 0.45, (1, 0, 0, 0.35), att=0.001, dec=9)   # marimba-ish (4th partial)
        i = int(k * 0.07 * SR)
        out[i:i + len(n)] += n[: len(out) - i]
    return _fade(out, 0.0005, 0.1)


def heart_pop(seed):
    """bật tim / cảm xúc dễ thương: 2 nốt bật lên"""
    rng = np.random.default_rng(seed)
    f = rng.uniform(700, 900)
    a = tone(f, 0.12, (1, 0.25), att=0.002, dec=20, bend=0.5)
    b = tone(f * 1.5, 0.22, (1, 0.25), att=0.002, dec=14, bend=0.3)
    return _fade(np.concatenate([a, b]), 0.0005, 0.04)


def bell_cute(seed):
    """chuông nhỏ leng keng"""
    rng = np.random.default_rng(seed)
    f = rng.uniform(1700, 2300)
    x = modal([f, f * 2.76, f * 5.4], [0.5, 0.25, 0.12], [1, 0.45, 0.2], 1.0)
    return _fade(x, 0.0005, 0.2)


def boing_cute(seed):
    rng = np.random.default_rng(seed)
    f = rng.uniform(320, 420)
    t = _t(0.5)
    fi = f * (1 + 1.2 * np.exp(-t * 9)) * (1 + 0.12 * np.sin(2 * np.pi * 14 * t) * np.exp(-t * 4))
    x = np.sin(2 * np.pi * np.cumsum(fi) / SR) * np.exp(-t * 6)
    return _fade(x, 0.001, 0.05)


def ting(seed):
    """ting nhỏ khi nháy mắt / hiện sticker"""
    rng = np.random.default_rng(seed)
    f = rng.uniform(2600, 3400)
    return _fade(modal([f, f * 2.01], [0.12, 0.06], [1, 0.3], 0.35), 0.0005, 0.06)


def nom_nom(seed):
    """măm măm hoạt hình (không phải tiếng người): 2 tiếng 'bóp' tròn"""
    rng = np.random.default_rng(seed)
    f = rng.uniform(260, 340)
    s = []
    for k in range(2):
        s.append(tone(f * (1.12 if k else 1), 0.11, (1, 0.4, 0.15), att=0.005, dec=22, bend=-0.25))
        s.append(np.zeros(int(0.05 * SR)))
    return _fade(np.concatenate(s), 0.001, 0.03)


def pew_tiny(seed):
    rng = np.random.default_rng(seed)
    f = rng.uniform(1600, 2100)
    return _fade(tone(f, 0.22, (1, 0.2), att=0.002, dec=10, bend=-0.6), 0.0005, 0.03)


def yay_chime(seed):
    """hợp âm trưởng vui (khi khen món ngon, đạt 10 điểm)"""
    rng = np.random.default_rng(seed)
    root = 784 * 2 ** (rng.integers(-2, 2) / 12)
    out = np.zeros(int(SR * 1.2))
    for k, m in enumerate((1, 1.26, 1.5, 2)):
        n = tone(root * m, 1.0, (1, 0.2, 0.1), att=0.002, dec=3.5)
        i = int(k * 0.05 * SR)
        out[i:i + len(n)] += n[: len(out) - i] * 0.7
    return _fade(out, 0.0005, 0.25)


def wobble(seed):
    """lắc lư thạch / bánh flan / bánh mochi rung rinh"""
    rng = np.random.default_rng(seed)
    f = rng.uniform(220, 300)
    t = _t(0.7)
    fi = f * (1 + 0.25 * np.sin(2 * np.pi * rng.uniform(9, 12) * t) * np.exp(-t * 3))
    x = (np.sin(2 * np.pi * np.cumsum(fi) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(fi) / SR)) * np.exp(-t * 4)
    return _fade(x, 0.003, 0.08)


def bubble_trail(seed):
    """chuỗi bong bóng cute bay lên (chuyển cảnh dễ thương)"""
    rng = np.random.default_rng(seed)
    n = int(SR * 0.7)
    ev = [(k * 0.07 + rng.uniform(0, 0.02), bubble(500 * 1.17 ** k * rng.uniform(0.95, 1.05), d=0.09, amp=0.8))
          for k in range(8)]
    return _fade(scatter(n, ev, rng), 0.0005, 0.06)


def stretch(seed):
    """kéo phô mai / mochi dãn ra (hoạt hình): trượt cao độ chậm"""
    rng = np.random.default_rng(seed)
    f = rng.uniform(380, 480)
    return _fade(tone(f, 0.9, (1, 0.35, 0.1), att=0.05, dec=1.8, bend=0.9, vib=0.015, vibf=6), 0.01, 0.15)


# name: (fn, cat, gain_db, use, keywords for auto-pick)
FOLEY = {
    "boil":        (boil, "nấu", -10, "lẩu sôi, nồi nước dùng sủi, canh sôi trên bếp", "lẩu|sôi|nồi|nước dùng|canh|súp|soup|hotpot"),
    "pour":        (pour, "uống", -9, "rót trà, nước, nước dùng vào chén/ly", "rót|chế|trà|nước dùng|chan"),
    "sauce":       (sauce, "nấu", -8, "rưới sốt sệt, phô mai, mật ong, nước sốt bám", "sốt|xốt|rưới|phô mai|cheese|mật ong|sệt"),
    "ice":         (ice, "uống", -9, "đá rơi vào ly: trà sữa, cà phê đá, nước ép", "đá|ly|trà sữa|cà phê|cafe|nước ép|matcha|latte"),
    "fizz":        (fizz, "uống", -12, "soda, nước có ga xì bọt", "soda|có ga|nước ngọt|sủi"),
    "can_open":    (can_open, "uống", -8, "khui lon nước ngọt / soda (không dùng cho bia)", "lon|khui"),
    "chop":        (chop, "nấu", -8, "1 nhát dao chặt thớt: chặt gà, chặt vịt, cắt bánh", "chặt|cắt|dao|thớt"),
    "chop_fast":   (chop_fast, "nấu", -9, "băm nhanh: băm hành, băm tỏi, cảnh bếp", "băm|thái"),
    "crack":       (crack, "ăn", -8, "bẻ càng cua, tách vỏ tôm, vỏ ốc, vỏ ghẹ", "cua|ghẹ|tôm|ốc|càng|vỏ|tách"),
    "egg_crack":   (egg_crack, "nấu", -8, "đập trứng vào chảo / tô", "trứng"),
    "clink":       (clink, "ăn", -12, "muỗng chạm chén sứ, đặt chén xuống bàn (không cụng ly rượu)", "chén|bát|muỗng|thìa"),
    "chopsticks":  (chopsticks, "ăn", -12, "đũa gõ nhẹ / gắp miếng đầu tiên", "đũa|gắp"),
    "sizzle_pour": (sizzle_pour, "nấu", -9, "thả thịt lên vỉ nóng, rưới sốt lên chảo gang: xèo bùng lên", "nướng|vỉ|chảo gang|xèo|áp chảo|bbq|ba chỉ"),
    "wok_toss":    (wok_toss, "nấu", -10, "đảo chảo, xào lửa lớn", "xào|đảo|chảo"),
    "steam":       (steam, "nấu", -11, "mở nắp nồi, xửng hấp bốc khói, dimsum", "hấp|xửng|dimsum|há cảo|nắp|khói"),
    "gulp":        (gulp, "uống", -9, "uống ực sau khi húp / nhấp ngụm", "uống|ực|ngụm"),
    "stir_cup":    (stir_cup, "uống", -12, "khuấy cà phê, trà, sữa", "khuấy|cà phê|cafe"),
    "crispy":      (crispy, "ăn", -8, "cắn giòn rụm (dự phòng khi thiếu âm cắn thật)", "giòn|chiên|rụm|da heo|bánh tráng|gà rán|tempura"),
    # cute
    "cute_pop":    (cute_pop, "cute", -11, "chữ dễ thương bật ra, sticker nhỏ", ""),
    "squeak":      (squeak, "cute", -12, "đồ chơi bóp chít chít: reaction đáng yêu, nhân vật cute nhảy ra", ""),
    "twinkle":     (twinkle, "cute", -13, "hộp nhạc lấp lánh: món đẹp, decor xinh, mở đầu dễ thương", ""),
    "xylo_up":     (lambda s: xylo(s, True), "cute", -12, "xylophone đi lên: chuyển cảnh vui, bước vào quán", ""),
    "xylo_down":   (lambda s: xylo(s, False), "cute", -12, "xylophone đi xuống: hụt hẫng nhẹ, điểm trừ cute", ""),
    "heart_pop":   (heart_pop, "cute", -11, "bật tim, khen 'mê', reaction thích thú", ""),
    "bell_cute":   (bell_cute, "cute", -14, "chuông nhỏ leng keng: tên món, giá dễ thương", ""),
    "boing_cute":  (boing_cute, "cute", -12, "lò xo cute: nhãn nhảy vào, nhân vật bật", ""),
    "ting":        (ting, "cute", -13, "ting nhỏ: nháy mắt, sticker sao, emoji", ""),
    "nom_nom":     (nom_nom, "cute", -11, "măm măm hoạt hình khi cắn miếng đầu", ""),
    "pew_tiny":    (pew_tiny, "cute", -13, "vút nhỏ: chữ/sticker bay ra", ""),
    "yay_chime":   (yay_chime, "cute", -13, "hợp âm vui: 10 điểm, ngon xỉu, must try", ""),
    "wobble":      (wobble, "cute", -11, "rung rinh: flan, thạch, mochi, bánh bông lan", "flan|thạch|mochi|bông lan|pudding"),
    "bubble_trail": (bubble_trail, "cute", -12, "bong bóng bay lên: chuyển cảnh cute, đồ uống", ""),
    "stretch":     (stretch, "cute", -12, "kéo dãn hoạt hình: kéo phô mai, mochi, bánh gạo", "kéo|dai|tokbokki|bánh gạo"),
}


def variant_names(name):
    return [name] + [f"{name}~{k}" for k in range(2, VARIANTS + 1)]


def build(out_dir, only=None):
    os.makedirs(out_dir, exist_ok=True)
    for name, (fn, *_r) in FOLEY.items():
        if only and name not in only:
            continue
        for k, vn in enumerate(variant_names(name)):
            p = os.path.join(out_dir, vn + ".wav")
            if not os.path.exists(p):
                _write(p, fn(17 + 31 * k + len(name)), seed=k)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.expanduser("~/.cache/tiktok-food-review-edit/sfx"))
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    if a.list:
        for n, (_, cat, g, use, kw) in FOLEY.items():
            print(f"{n:13} {cat:5} {g:>4} dB  {use}" + (f"   [tự chọn khi chữ có: {kw}]" if kw else ""))
    else:
        build(a.out)
        print("foley ->", a.out)
