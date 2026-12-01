#!/usr/bin/env python3
"""Quality check a finished TikTok food video before handing it over.

  python qc.py out.mp4            (uses out.mp4.manifest.json from render.py if present)

Writes out_qc_sheet.jpg (1 frame/s with the TikTok UI safe zones drawn in red)
and prints PASS / WARN lines for:
  format (1080x1920, 30 fps, H.264 + AAC), duration, loudness (-14 LUFS, <= -1 dBTP),
  hook (text on screen by 0.3 s, first cut by 2 s), cut rhythm (median 0.9-1.6 s,
  nothing static > 3 s), text reading time, text inside safe zone, ending.
Open the sheet and LOOK at it - numbers do not catch ugly frames.
"""
import json, os, re, subprocess, sys

W, H = 1080, 1920


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    v = sys.argv[1]
    res = []
    ok = lambda m: res.append(("PASS", m))
    warn = lambda m: res.append(("WARN", m))

    j = json.loads(sh(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", v]).stdout)
    vs = next(s for s in j["streams"] if s["codec_type"] == "video")
    au = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
    dur = float(j["format"]["duration"])
    fr = eval(vs["avg_frame_rate"]) if "/" in vs["avg_frame_rate"] else 0
    (ok if (vs["width"], vs["height"]) == (W, H) else warn)(f"resolution {vs['width']}x{vs['height']} (want 1080x1920)")
    (ok if abs(fr - 30) < 0.1 or abs(fr - 60) < 0.1 else warn)(f"fps {fr:.2f}")
    (ok if vs["codec_name"] == "h264" and au and au["codec_name"] == "aac" else warn)(f"codecs {vs['codec_name']} / {au and au['codec_name']}")
    if dur < 7:
        warn(f"duration {dur:.1f}s is very short")
    elif dur <= 62:
        ok(f"duration {dur:.1f}s (food review sweet spot 20-45 s; >60 s qualifies for Creator Rewards)")
    else:
        ok(f"duration {dur:.1f}s (>1 min: Creator Rewards eligible - keep the middle tight)")

    e = sh(["ffmpeg", "-nostdin", "-i", v, "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", e)
    P = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)
    if I:
        i = float(I[-1]); p = float(P[-1]) if P else 0
        (ok if -16 <= i <= -12 else warn)(f"loudness {i:.1f} LUFS (target -14)")
        (ok if p <= -1.0 else warn)(f"true peak {p:.1f} dBTP (want <= -1)")

    cuts = [float(x) for x in re.findall(r"pts_time:([\d.]+)", sh(
        ["ffmpeg", "-nostdin", "-i", v, "-vf", "select='gt(scene,0.28)',showinfo", "-f", "null", "-"]).stderr)]
    man = None
    mp = v + ".manifest.json"
    if os.path.exists(mp):
        man = json.load(open(mp, encoding="utf-8"))
        cuts = sorted(c for c in man["cuts"][1:])  # the plan's cuts are the truth
    pts = [0] + cuts + [dur]
    gaps = [b - a for a, b in zip(pts, pts[1:]) if b - a > 0.15]
    if gaps:
        med = sorted(gaps)[len(gaps) // 2]
        (ok if 0.8 <= med <= 1.7 else warn)(f"median shot {med:.2f}s (reference videos: 1.0-1.3 s, on the beat)")
        lng = max(gaps)
        (ok if lng <= 3.2 else warn)(f"longest shot {lng:.2f}s (>3 s only for a talking/reaction or money shot)")
        (ok if pts[1] <= 2.0 else warn)(f"first cut at {pts[1]:.2f}s")

    if man:
        texts = [t for t in man["texts"] if t["role"] != "watermark"]
        first = min((t["start"] for t in texts), default=99)
        (ok if first <= 0.3 else warn)(f"first text at {first:.2f}s (hook text must be on frame 1)")
        for t in texts:
            plain = re.sub(r"[{}]|:[a-z]+:", "", t["text"]).replace(" / ", " ")
            need = 0.5 + len(plain) / 22.0
            d = t["end"] - t["start"]
            if d + 0.05 < min(need, 4.0):
                warn(f"text on screen {d:.1f}s < {need:.1f}s needed to read: '{t['text'][:40]}'")
            y1 = t["cy"] + t["h"] / 2; x1 = t["cx"] + t["w"] / 2
            x0 = t["cx"] - t["w"] / 2
            if y1 > 1450 or t["cy"] - t["h"] / 2 < 200 or x0 < 60 or x1 > 1020 or (x1 > W * 0.86 and y1 > H * 0.48):
                warn(f"text outside safe zone: '{t['text'][:40]}'")
        end_txt = [t for t in texts if t["role"] in ("end_title", "end_line")]
        (ok if end_txt else warn)("end card with name / address / hours" + ("" if end_txt else " missing"))

    out = os.path.splitext(v)[0] + "_qc_sheet.jpg"
    n = int(dur) + 1
    cols = 8 if n > 12 else 6
    rows = (n + cols - 1) // cols
    sz = "drawbox=x=0:y=ih*0.755:w=iw:h=ih*0.245:color=red@0.28:t=fill,drawbox=x=iw*0.86:y=ih*0.48:w=iw*0.14:h=ih*0.30:color=red@0.28:t=fill,drawbox=x=0:y=0:w=iw:h=ih*0.104:color=red@0.28:t=fill"
    sh(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", v, "-vf", f"fps=1,{sz},scale=216:384,tile={cols}x{rows}", "-frames:v", "1", out])
    for s, m in res:
        print(f"[{s}] {m}")
    print("contact sheet (red = TikTok UI zones):", out)


if __name__ == "__main__":
    main()
