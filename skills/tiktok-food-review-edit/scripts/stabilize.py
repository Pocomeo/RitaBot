#!/usr/bin/env python3
"""Chống rung chuyên nghiệp cho footage quay tay (điện thoại cầm tay đi quán, gắp món, đi bộ vào quán).

Cách làm (giống Warp Stabilizer / CapCut "Ổn định"):
  1. ĐO độ rung: theo dõi chuyển động toàn khung từng frame (phase correlation), tách phần rung
     tần số cao (tay run) khỏi phần lia máy có chủ đích (pan, đi tới). Điểm rung = độ lệch
     trung bình của tay run, tính bằng % chiều rộng khung.
  2. CHỐNG RUNG 2 lượt bằng vidstab: lượt 1 dò chuyển động (shakiness/accuracy cao), lượt 2 làm mượt
     quỹ đạo camera (smoothing theo kiểu clip), tự zoom vừa đủ để không lộ viền đen (optzoom=1),
     nội suy bicubic + làm nét lại nhẹ (unsharp) vì zoom làm mềm hình.
  3. Kiểu clip:
       "auto"     (mặc định) chỉ chống rung khi đo thấy rung >= ngưỡng; giữ nguyên lia máy có chủ đích
       "smooth"   làm mượt mạnh, cho cảnh đi bộ vào quán / lia dài (smoothing 45)
       "tripod"   khoá cứng như đặt chân máy, cho cảnh cận món đứng yên bị tay run (rưới sốt, kéo phô mai)
       true       chống rung vừa (smoothing 20) bất kể đo được bao nhiêu
       false      không đụng vào
  4. Lưu cache theo file + đoạn cắt, render lại không phải chống rung lại.

  python stabilize.py score footage/clip.mp4 [--in 2 --dur 3]      điểm rung + gợi ý chế độ
  python stabilize.py run footage/clip.mp4 out.mp4 [--mode tripod] [--in 2 --dur 3]
  python stabilize.py folder footage/                              chấm cả thư mục (trước khi viết plan)

render.py tự gọi cho từng clip: plan `"stabilize": "auto"` (mặc định) hoặc đặt riêng từng clip.
"""
import argparse, hashlib, json, os, subprocess, sys, tempfile

import numpy as np

CACHE = os.path.expanduser("~/.cache/tiktok-food-review-edit/stab")
JITTER_AUTO = 1.2       # % chiều rộng: >= mức này là thấy rung rõ khi xem trên điện thoại
JITTER_BAD = 2.5        # rung nặng -> dùng smoothing cao hơn
MODES = {               # smoothing (frame, 30 fps), zoom tối đa cho phép, tripod
    "light":  dict(smoothing=12, tripod=0),
    "normal": dict(smoothing=20, tripod=0),
    "smooth": dict(smoothing=45, tripod=0),
    "tripod": dict(smoothing=0, tripod=1),
}


def _frames(src, start, dur, w=192, fps=15):
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{start}", "-i", src, "-t", f"{dur}",
           "-vf", f"fps={fps},scale={w}:-2,format=gray", "-f", "rawvideo", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                            "stream=width,height:stream_side_data=rotation", "-of", "json", src],
                           capture_output=True, text=True).stdout
    st = json.loads(probe)["streams"][0]
    W0, H0 = st["width"], st["height"]
    rot = 0
    for sd in st.get("side_data_list", []) or []:
        rot = abs(int(sd.get("rotation", 0)))
    if rot in (90, 270):
        W0, H0 = H0, W0
    h = int(round(H0 * w / W0 / 2) * 2)
    n = len(raw) // (w * h)
    if n < 3:
        return None
    return np.frombuffer(raw[: n * w * h], np.uint8).reshape(n, h, w).astype(np.float32)


def _shift(a, b):
    """global translation b relative to a (phase correlation, sub-pixel)"""
    win = np.outer(np.hanning(a.shape[0]), np.hanning(a.shape[1]))
    A = np.fft.fft2((a - a.mean()) * win)
    B = np.fft.fft2((b - b.mean()) * win)
    R = A * np.conj(B)
    R /= np.abs(R) + 1e-9
    r = np.fft.ifft2(R).real
    y, x = np.unravel_index(np.argmax(r), r.shape)
    def sub(c, m, axis):
        p = [(c - 1) % m, c, (c + 1) % m]
        v = [r[(p[0], x) if axis == 0 else (y, p[0])], r[(c, x) if axis == 0 else (y, c)],
             r[(p[2], x) if axis == 0 else (y, p[2])]]
        d = v[0] - 2 * v[1] + v[2]
        off = 0.5 * (v[0] - v[2]) / d if abs(d) > 1e-9 else 0
        c = c + off
        return c - m if c > m / 2 else c
    return sub(x, a.shape[1], 1), sub(y, a.shape[0], 0)


def _cam_shift(a, b, gy=3, gx=2):
    """camera motion = median shift of a grid of tiles (moving food / hands / ladle are outliers)"""
    H, W = a.shape
    th, tw = H // gy, W // gx
    sh = []
    for i in range(gy):
        for j in range(gx):
            ta = a[i * th:(i + 1) * th, j * tw:(j + 1) * tw]
            if ta.std() < 6:      # flat area (wall, black): no texture to track
                continue
            sh.append(_shift(ta, b[i * th:(i + 1) * th, j * tw:(j + 1) * tw]))
    if not sh:
        return (0.0, 0.0)
    sh = np.array(sh)
    if np.abs(a - b).mean() > 40:   # hard cut inside the clip
        return (0.0, 0.0)
    med = np.median(sh, axis=0)
    agree = (np.abs(sh - med).max(1) < 1.0).mean()
    if len(sh) >= 3 and agree < 0.5:   # tiles disagree: it is the food/hands moving, not the camera
        return (0.0, 0.0)
    return tuple(med)


def score(src, start=0.0, dur=None):
    """-> dict(jitter %w, pan %w/s, mode suggestion)"""
    if not os.path.isfile(src):
        raise FileNotFoundError(f"không thấy file: {src}")
    if dur is None:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                             capture_output=True, text=True).stdout.strip()
        dur = min(8.0, max(0.5, float(out or 3) - start))
    fr = _frames(src, start, dur)
    if fr is None:
        return {"jitter": 0.0, "pan": 0.0, "suggest": False, "note": "ảnh tĩnh / quá ngắn"}
    W = fr.shape[2]
    d = np.array([_cam_shift(fr[i], fr[i + 1]) for i in range(len(fr) - 1)])
    traj = np.cumsum(d, axis=0)
    k = 7  # ~0.5 s ở 15 fps: phần chậm hơn là lia máy có chủ đích
    pad = np.pad(traj, ((k, k), (0, 0)), mode="edge")
    ker = np.ones(2 * k + 1) / (2 * k + 1)
    smooth = np.stack([np.convolve(pad[:, j], ker, mode="valid") for j in range(2)], 1)
    jit = traj - smooth
    jitter = float(np.sqrt((jit ** 2).sum(1).mean()) / W * 100)
    pan = float(np.abs(np.diff(smooth, axis=0)).sum(1).mean() * 15 / W * 100)
    if jitter < JITTER_AUTO:
        sug = False
    elif pan < 2.0:
        sug = "tripod" if jitter < JITTER_BAD * 1.5 else "normal"
    elif jitter < 1.8:
        sug = "light"
    elif pan > 12 or jitter >= JITTER_BAD:
        sug = "smooth"
    else:
        sug = "normal"
    return {"jitter": round(jitter, 2), "pan": round(pan, 1), "suggest": sug}


def _key(src, start, need, mode):
    st = os.stat(src)
    h = hashlib.md5(f"{os.path.abspath(src)}|{st.st_size}|{st.st_mtime}|{start:.3f}|{need:.3f}|{mode}|v2".encode())
    return h.hexdigest()[:16]


def run(src, out, mode="normal", start=0.0, dur=None, margin=0.6, pre=""):
    """stabilise src[start : start+dur] into out (with `margin` s of extra handles both sides
    so the smoother has context; returns the offset of `start` inside out)"""
    m = MODES.get(mode if isinstance(mode, str) else "normal", MODES["normal"])
    s0 = max(0.0, start - margin)
    lead = start - s0
    tdur = (dur + lead + margin) if dur else None
    with tempfile.TemporaryDirectory() as td:
        trf = os.path.join(td, "t.trf")
        cut = ["-ss", f"{s0}", "-i", src] + (["-t", f"{tdur}"] if tdur else [])
        r1 = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y"] + cut +
                            ["-vf", pre + f"vidstabdetect=shakiness=8:accuracy=15:stepsize=6:mincontrast=0.25:"
                                    f"tripod={m['tripod']}:result={trf}", "-f", "null", "-"],
                            capture_output=True, text=True)
        if r1.returncode or not os.path.exists(trf):
            raise RuntimeError("vidstabdetect lỗi: " + r1.stderr[-300:])
        tf = pre + (f"vidstabtransform=input={trf}:smoothing={m['smoothing']}:tripod={m['tripod']}:"
              f"optzoom=1:zoomspeed=0.2:interpol=bicubic:crop=keep,unsharp=5:5:0.55:3:3:0.3")
        r2 = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y"] + cut +
                            ["-vf", tf, "-c:v", "libx264", "-crf", "14", "-preset", "veryfast",
                             "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709",
                             "-colorspace", "bt709", "-c:a", "aac", "-b:a", "256k", out], capture_output=True, text=True)
        if r2.returncode:
            raise RuntimeError("vidstabtransform lỗi: " + r2.stderr[-300:])
    return lead


def for_clip(c, plan, need, pre=""):
    """render.py hook -> (src, in) to use for this clip (stabilised copy when needed), info dict"""
    want = c.get("stabilize", plan.get("stabilize", "auto"))
    src, start = c["src"], float(c.get("in", 0))
    if want is False or want in ("off", "none") or c.get("meme_fx") == "shake":
        return src, start, None
    info = None
    if want == "auto":
        info = score(src, start, max(need, 0.6))
        if not info["suggest"]:
            return src, start, info
        mode = info["suggest"]
    else:
        mode = "normal" if want is True else want
    os.makedirs(CACHE, exist_ok=True)
    out = os.path.join(CACHE, _key(src, start, need, mode + pre[:8]) + ".mp4")
    meta = out + ".json"
    if os.path.exists(out) and os.path.exists(meta):
        lead = json.load(open(meta))["lead"]
    else:
        lead = run(src, out, mode, start, need, pre=pre)
        json.dump({"lead": lead, "src": src, "mode": mode}, open(meta, "w"))
    info = dict(info or {}, mode=mode, stabilized=True)
    return out, lead, info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["score", "run", "folder"])
    ap.add_argument("src")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--mode", default="auto")
    ap.add_argument("--in", dest="start", type=float, default=0.0)
    ap.add_argument("--dur", type=float)
    a = ap.parse_args()
    if a.cmd == "score":
        print(json.dumps(score(a.src, a.start, a.dur), ensure_ascii=False))
    elif a.cmd == "folder":
        for f in sorted(os.listdir(a.src)):
            if f.lower().endswith((".mp4", ".mov", ".m4v")):
                s = score(os.path.join(a.src, f))
                print(f"{f:40s} rung {s['jitter']:5.2f}%  lia {s['pan']:5.1f}%/s  -> "
                      f"{s['suggest'] or 'không cần chống rung'}")
    else:
        mode = a.mode
        if mode == "auto":
            mode = score(a.src, a.start, a.dur)["suggest"] or "light"
        run(a.src, a.out, mode, a.start, a.dur, margin=0 if not a.start else 0.6)
        b = score(a.src, a.start, a.dur)["jitter"]
        print(f"chế độ {mode}: rung trước {b}%, sau {score(a.out)['jitter']}%")


if __name__ == "__main__":
    try:
        main()
    except FileNotFoundError as e:
        sys.exit(f"Lỗi: {e}")
