#!/usr/bin/env python3
"""Look at raw footage before editing.

  python analyze_clips.py <folder or files...> [--out analysis/]

For every clip it writes:
  analysis/<name>_sheet.jpg  contact sheet, one thumb every 0.5 s with the timestamp
                             (open these and LOOK before choosing `in` points)
  analysis/report.json       per-clip facts + per-0.5 s scores
and prints a table with:
  dur, resolution, fps, HDR (iPhone HLG/Dolby -> render.py tone-maps it),
  brightness, saturation (vivid footage -> use grade_strength 0.5),
  sharpness, and the best "action" windows (motion x sharpness: pours,
  cheese pulls, sauce drips, chopsticks lifts, sizzling) = candidate hero shots.
"""
import argparse, glob, json, os, subprocess, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(os.path.dirname(HERE), "assets", "fonts", "BeVietnamPro-Bold.ttf")
EXT = (".mp4", ".mov", ".m4v", ".mkv", ".avi", ".webm", ".jpg", ".jpeg", ".png", ".heic")
SW, SH, AFPS = 72, 128, 6


def probe(p):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", p],
                                  capture_output=True, text=True).stdout or "{}")
    v = next((s for s in j.get("streams", []) if s["codec_type"] == "video"), {})
    a = any(s["codec_type"] == "audio" for s in j.get("streams", []))
    rot = 0
    for sd in v.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = int(sd["rotation"])
    fr = v.get("avg_frame_rate", "0/1").split("/")
    fps = float(fr[0]) / float(fr[1]) if len(fr) == 2 and float(fr[1]) else 0
    return {"dur": float(j.get("format", {}).get("duration", 0) or 0), "w": v.get("width"), "h": v.get("height"),
            "rotation": rot, "fps": round(fps, 2), "codec": v.get("codec_name"),
            "hdr": v.get("color_transfer") in ("arib-std-b67", "smpte2084"), "audio": a}


def frames(p, hdr):
    vf = []
    if hdr:
        vf.append("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv")
    vf += [f"fps={AFPS}", f"scale={SW}:{SH}:force_original_aspect_ratio=increase", f"crop={SW}:{SH}", "format=rgb24"]
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", p, "-vf", ",".join(vf), "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    n = len(raw) // (SW * SH * 3)
    return np.frombuffer(raw[: n * SW * SH * 3], np.uint8).reshape(n, SH, SW, 3).astype(np.float32)


def stats(fr):
    if len(fr) == 0:
        return []
    y = fr @ np.array([0.299, 0.587, 0.114], np.float32)
    mx, mn = fr.max(-1), fr.min(-1)
    sat = (mx - mn).mean((1, 2))
    bright = y.mean((1, 2))
    gx = np.abs(np.diff(y, axis=2)).mean((1, 2))
    gy = np.abs(np.diff(y, axis=1)).mean((1, 2))
    sharp = gx + gy
    motion = np.concatenate([[0], np.abs(np.diff(y, axis=0)).mean((1, 2))])
    out = []
    step = AFPS // 2  # 0.5 s windows
    for k in range(0, len(fr), step):
        sl = slice(k, k + step)
        out.append({"t": round(k / AFPS, 2), "bright": float(bright[sl].mean()), "sat": float(sat[sl].mean()),
                    "sharp": float(sharp[sl].mean()), "motion": float(motion[sl].mean())})
    return out


def sheet(p, out, dur):
    n = max(1, int(dur / 0.5))
    cols = 8
    rows = min(6, (n + cols - 1) // cols)
    every = max(0.5, dur / (cols * rows))
    draw = (f",drawtext=fontfile='{FONT}':text='%{{pts\\:hms}}':x=6:y=6:fontsize=20:fontcolor=white:box=1:boxcolor=black@0.55"
            if os.path.exists(FONT) else "")
    vf = f"fps=1/{every:.3f},scale=200:356:force_original_aspect_ratio=increase,crop=200:356{draw},tile={cols}x{rows}"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", p, "-vf", vf, "-frames:v", "1", "-q:v", "4", out])
    return every


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("--out", default="analysis")
    a = ap.parse_args()
    files = []
    for i in a.inputs:
        files += sorted(f for f in glob.glob(os.path.join(i, "*")) if f.lower().endswith(EXT)) if os.path.isdir(i) else [i]
    os.makedirs(a.out, exist_ok=True)
    report = []
    print(f"{'clip':28} {'dur':>5} {'res':>10} {'fps':>5} hdr  bright sat  sharp  best action windows (s)")
    for f in files:
        info = probe(f)
        info["file"] = f
        fr = frames(f, info["hdr"])
        win = stats(fr)
        info["windows"] = win
        if win:
            b = np.array([w["bright"] for w in win]); s = np.array([w["sat"] for w in win])
            sh = np.array([w["sharp"] for w in win]); mo = np.array([w["motion"] for w in win])
            score = (mo / (mo.max() + 1e-6)) * 0.6 + (sh / (sh.max() + 1e-6)) * 0.4
            score[sh < sh.max() * 0.45] *= 0.3  # blurry windows are useless even if moving
            best = sorted(range(len(win)), key=lambda k: -score[k])[:3]
            info["best_windows"] = [win[k]["t"] for k in sorted(best)]
            info["brightness"], info["saturation"], info["sharpness"] = float(b.mean()), float(s.mean()), float(sh.mean())
            flags = []
            if b.mean() < 70: flags.append("DARK -> exposure +0.04..0.08 or night_glow")
            if b.mean() > 190: flags.append("BRIGHT -> exposure -0.03")
            if s.mean() > 90: flags.append("VIVID -> grade_strength 0.5")
            if s.mean() < 45: flags.append("FLAT -> full grade")
            if sh.mean() < 6: flags.append("SOFT/BLURRY -> use only <=0.8 s or skip")
            if info["hdr"]: flags.append("HDR (auto tone-map)")
            w_, h_ = (info["w"], info["h"]) if info["rotation"] in (0, 180, -180) else (info["h"], info["w"])
            if w_ and h_ and w_ / h_ > 0.6:
                flags.append(f"NOT 9:16 -> crop loses {100*(1-(h_*9/16)/w_):.0f}% width, set focus [x,y]")
            info["flags"] = flags
        try:
            sys.path.insert(0, HERE)
            import tiktok_mark
            tm = tiktok_mark.scan(f, step=1.0)
            if tiktok_mark.verdict(tm):
                info.setdefault("flags", []).append(
                    f"DÍNH LOGO TIKTOK ({len(tm['hits'])} khung) -> lấy bản không watermark / blur / bỏ"
                    + (f"; outro TikTok từ {tm['outro_start']}s" if tm["outro_start"] else ""))
                info["tiktok_logo"] = tm
        except Exception:
            pass
        info["sheet_every_s"] = sheet(f, os.path.join(a.out, os.path.splitext(os.path.basename(f))[0] + "_sheet.jpg"), info["dur"])
        report.append(info)
        print(f"{os.path.basename(f)[:28]:28} {info['dur']:5.1f} {str(info['w'])+'x'+str(info['h']):>10} {info['fps']:5.1f} "
              f"{'Y' if info['hdr'] else '-':3} {info.get('brightness',0):6.0f} {info.get('saturation',0):4.0f} "
              f"{info.get('sharpness',0):6.1f}  {info.get('best_windows')}  {'; '.join(info.get('flags', []))}")
    with open(os.path.join(a.out, "report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)
    print("sheets + report.json ->", os.path.abspath(a.out))


if __name__ == "__main__":
    main()
