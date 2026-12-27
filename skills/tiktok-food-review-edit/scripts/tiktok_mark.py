#!/usr/bin/env python3
"""Detect the TikTok watermark (logo + @username that bounces corner to corner on videos
saved from the TikTok app) and the TikTok end-card outro (black screen + logo).

House rule: a delivered video must NEVER contain a TikTok logo. Footage downloaded from
TikTok must be the no-watermark version, or the logo must be removed (crop / blur box),
and the outro must be trimmed. lint.py checks every source clip, qc.py checks the output.

  python tiktok_mark.py video.mp4 [more.mp4 ...]     -> report per file

Detection: the TikTok logo is a white note with a cyan (#25F4EE) and a red (#FE2C55)
offset fringe. Food footage almost never has bright cyan + red + white touching inside
a 16 px tile, so >=2 such tiles in a frame = logo.
"""
import json, subprocess, sys

W_, H_ = 288, 512


def _frame(path, t):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{max(0, t):.3f}", "-i", path, "-frames:v", "1",
                          "-vf", f"scale={W_}:{H_},format=rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
    if len(raw) < W_ * H_ * 3:
        return None
    return np.frombuffer(raw[: W_ * H_ * 3], np.uint8).reshape(H_, W_, 3).astype(np.int16)


def logo_tiles(a, T=16):
    """number of tiles that contain cyan + red + white logo pixels, and their centres"""
    import numpy as np
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    cyan = ((r < 110) & (g > 190) & (b > 190)).astype(np.int32)
    red = ((r > 200) & (g < 90) & (b > 50) & (b < 140)).astype(np.int32)
    white = ((r > 235) & (g > 235) & (b > 235)).astype(np.int32)

    def box_sum(m):
        c = m.cumsum(0).cumsum(1)
        c = np.pad(c, ((1, 0), (1, 0)))
        ys = np.arange(0, a.shape[0] - T, T // 2)
        xs = np.arange(0, a.shape[1] - T, T // 2)
        Y, X = np.meshgrid(ys, xs, indexing="ij")
        return c[Y + T, X + T] - c[Y, X + T] - c[Y + T, X] + c[Y, X], Y, X
    cs, Y, X = box_sum(cyan)
    rs, _, _ = box_sum(red)
    ws, _, _ = box_sum(white)
    hit = (cs >= 2) & (rs >= 2) & (ws >= 3)
    pts = [((int(x) + T / 2) / W_, (int(y) + T / 2) / H_) for y, x in zip(Y[hit], X[hit])]
    return int(hit.sum()), pts


def _frames_pass(path, step):
    """all frames at 1/step fps in ONE ffmpeg pass (fast)"""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-vf",
                          f"fps={1/step},scale={W_}:{H_},format=rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
    n = len(raw) // (W_ * H_ * 3)
    arr = np.frombuffer(raw[: n * W_ * H_ * 3], np.uint8).reshape(n, H_, W_, 3)
    return [(k * step + step / 2, arr[k].astype(np.int16)) for k in range(n)]


def scan(path, step=0.5, times=None):
    """-> {'frames': n, 'hits': [(t, tiles, (x,y))...], 'outro_start': t|None, 'dur': d}"""
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                             capture_output=True, text=True).stdout or 0)
    frames = [(t, _frame(path, t)) for t in times] if times is not None else _frames_pass(path, step)
    hits, outro = [], None
    for t, a in frames:
        if a is None:
            continue
        n, pts = logo_tiles(a)
        if n >= 2:
            cx = sum(p[0] for p in pts) / len(pts)
            cy = sum(p[1] for p in pts) / len(pts)
            hits.append((round(t, 2), n, (round(cx, 2), round(cy, 2))))
            if float(a.mean()) < 45 and outro is None and t > d - 6:
                outro = round(t, 2)
    return {"frames": len(frames), "hits": hits, "outro_start": outro, "dur": d}


def verdict(res, min_hits=2):
    return len(res["hits"]) >= min_hits


if __name__ == "__main__":
    for p in sys.argv[1:]:
        r = scan(p)
        bad = verdict(r)
        print(f"{p}: {'CÓ LOGO TIKTOK' if bad else 'sạch'}  ({len(r['hits'])}/{r['frames']} khung dính logo"
              + (f", outro TikTok từ {r['outro_start']}s -> cắt bỏ" if r["outro_start"] else "") + ")")
        if bad:
            print("   vị trí (x,y theo tỉ lệ khung):", sorted({h[2] for h in r["hits"]})[:8])
