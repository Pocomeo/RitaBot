#!/usr/bin/env python3
"""Post-render gate. render.py runs it automatically; a FAIL renames the file to
*_QC_FAILED.mp4 so it cannot be sent by mistake.

  python qc.py out.mp4          (reads out.mp4.manifest.json written by render.py)

Checks (FAIL = blocking):
  format       1080x1920, 30/60 fps, H.264 + AAC                                  FAIL
  audio        present, not silent; loudness -16..-12 LUFS; true peak <= -1 dBTP     FAIL/WARN
  colour       grade really applied (output vs source frames differ in warmth/sat)   FAIL
               highlights not blown (>4% pixels at 252+), not muddy/dark, not orange FAIL/WARN
  frames       no black frames, no frozen stretches (except freeze meme FX)          WARN
  pacing       median shot 0.8-1.7 s, nothing static > 3.2 s                         WARN
  text         every text inside safe zone, optically centred, hook at 0 s, end card FAIL
Writes:
  <out>_qc_sheet.jpg    1 frame/s with TikTok UI zones in red
  <out>_text_check.jpg  every text moment at full readable size - LOOK AT IT before sending
  <out>.qc.txt          the report
"""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

W, H = 1080, 1920


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def frame_rgb(path, t, vf_extra=""):
    """RGB numpy frame (270x480) of `path` at t seconds"""
    import numpy as np
    vf = (vf_extra + "," if vf_extra else "") + "scale=270:480,format=rgb24"
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{max(0, t):.3f}", "-i", path, "-frames:v", "1",
                          "-vf", vf, "-f", "rawvideo", "-"], capture_output=True).stdout
    if len(raw) < 270 * 480 * 3:
        return None
    return np.frombuffer(raw[: 270 * 480 * 3], np.uint8).reshape(480, 270, 3).astype(np.float32)


def stats(a):
    import numpy as np
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    y = 0.299 * r + 0.587 * g + 0.114 * b
    sat = a.max(-1) - a.min(-1)
    neu = (sat < 45) & (y > 70) & (y < 235)  # plates, walls, napkins: should look (almost) neutral
    cast = float((r - b)[neu].mean()) if neu.mean() > 0.03 else None
    return {"y": float(y.mean()), "sat": float(sat.mean()), "warm": float((r - b).mean()), "cast": cast,
            "blown": float((y >= 252).mean()), "crushed": float((y <= 6).mean()), "orange": float(((r - b) > 120).mean())}


def run_qc(v, quiet=False):
    res = []
    fail = lambda m: res.append(("FAIL", m))
    warn = lambda m: res.append(("WARN", m))
    ok = lambda m: res.append(("PASS", m))

    if not os.path.isfile(v):
        raise SystemExit(f"Lỗi: không thấy file video: {v}")
    j = json.loads(sh(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", v]).stdout or "{}")
    if not any(s.get("codec_type") == "video" for s in j.get("streams", [])):
        raise SystemExit(f"Lỗi: file không đọc được hoặc không có hình (hỏng / chưa render xong?): {v}")
    vs = next(s for s in j["streams"] if s["codec_type"] == "video")
    au = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
    dur = float(j["format"]["duration"])
    num, den = vs["avg_frame_rate"].split("/")
    fr = float(num) / float(den) if float(den) else 0
    ((ok if (vs["width"], vs["height"]) == (W, H) else fail))(f"khung {vs['width']}x{vs['height']} (chuẩn 1080x1920)")
    (ok if abs(fr - 30) < 0.1 or abs(fr - 60) < 0.1 else fail)(f"fps {fr:.2f}")
    (ok if vs["codec_name"] == "h264" and au and au["codec_name"] == "aac" else fail)(f"codec {vs['codec_name']} / {au and au['codec_name']}")
    if dur < 7:
        warn(f"thời lượng {dur:.1f}s quá ngắn")
    else:
        ok(f"thời lượng {dur:.1f}s" + (" (>1 phút: đủ điều kiện Creator Rewards)" if dur > 60 else ""))

    # ---------- audio
    if not au:
        fail("không có tiếng")
    else:
        e = sh(["ffmpeg", "-nostdin", "-i", v, "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
        I = re.findall(r"I:\s+(-?[\d.]+) LUFS", e)
        P = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)
        if I:
            i = float(I[-1]); p = float(P[-1]) if P else 0
            if i < -40:
                fail(f"âm thanh gần như im lặng ({i:.0f} LUFS)")
            else:
                (ok if -16.5 <= i <= -12 else warn)(f"loudness {i:.1f} LUFS (chuẩn -14)")
            (ok if p <= -1.0 else warn)(f"true peak {p:.1f} dBTP (<= -1)")

    man = None
    if os.path.exists(v + ".manifest.json"):
        man = json.load(open(v + ".manifest.json", encoding="utf-8"))

    # ---------- colour: was a grade really applied? is it healthy?
    try:
        import numpy as np  # noqa: F401
        have_np = True
    except ImportError:
        have_np = False
        warn("thiếu numpy: bỏ qua kiểm màu (pip install numpy)")
    if have_np:
        outs = []
        for t in [dur * k / 7 for k in range(1, 7)]:
            a = frame_rgb(v, t)
            if a is not None:
                outs.append(stats(a))
        if outs:
            blown = max(o["blown"] for o in outs); dark = min(o["y"] for o in outs)
            orange = max(o["orange"] for o in outs); mean_y = sum(o["y"] for o in outs) / len(outs)
            (fail if blown > 0.04 else ok)(f"vùng cháy sáng {blown*100:.1f}% (tối đa 4%)")
            (warn if dark < 45 else ok)(f"cảnh tối nhất Y={dark:.0f} (dưới 45 là tối/đục)")
            casts = sorted(o["cast"] for o in outs if o["cast"] is not None)
            if casts:
                cm = casts[len(casts) // 2]
                # reference videos: neutral areas R-B = 10..27 (warm but clean). >38 = yellow/orange cast
                if cm > 38:
                    fail(f"ám vàng/cam: vùng trắng/trung tính lệch R-B={cm:.0f} (mẫu viral 10–27) -> giảm grade_strength hoặc đổi grade")
                elif cm > 32:
                    warn(f"hơi ám vàng: R-B={cm:.0f} (mẫu viral 10–27)")
                elif cm < -4 and (man or {}).get("grade") not in ("spa_clean", "fresh_clean"):
                    warn(f"màu lạnh/xanh: R-B={cm:.0f} - đồ ăn trông kém ngon")
                else:
                    ok(f"cân bằng trắng ổn (vùng trung tính R-B={cm:.0f}, mẫu viral 10–27)")
            if orange > 0.75:
                warn(f"{orange*100:.0f}% khung hình đỏ cam đậm - kiểm tra da người/đĩa trắng có bị cam không")
            (warn if mean_y > 185 else ok)(f"độ sáng trung bình {mean_y:.0f}")
        if man and man.get("grade") not in (None, "none") and man.get("clips"):
            deltas = []
            for c in man["clips"]:
                if not c.get("src") or c.get("layout") or c.get("meme") or not os.path.exists(c["src"]):
                    continue
                mid = c["_start"] + c["_dur"] / 2
                src_t = float(c.get("in") or 0) + (c["_dur"] / 2) * float(c.get("speed") or 1)
                fx, fy = c.get("focus") or [0.5, 0.5]
                vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}:(iw-{W})*{fx}:(ih-{H})*{fy}"
                a_src = frame_rgb(c["src"], src_t, vf)
                a_out = frame_rgb(v, mid)
                if a_src is None or a_out is None:
                    continue
                s0, s1 = stats(a_src), stats(a_out)
                deltas.append(abs(s1["sat"] - s0["sat"]) + abs(s1["warm"] - s0["warm"]) + abs(s1["y"] - s0["y"]) * 0.5)
                if len(deltas) >= 6:
                    break
            if deltas:
                d = sorted(deltas)[len(deltas) // 2]
                (fail if d < 1.2 else ok)(f"màu đã chỉnh (độ khác so với footage gốc: {d:.1f}; dưới 1.2 = coi như CHƯA chỉnh màu)")
        elif man and man.get("grade") in (None, "none") and not man.get("grade_ok_none"):
            fail("plan không có grade: video chưa chỉnh màu")

    # ---------- TikTok logo / watermark / outro: never allowed in a delivered video
    try:
        import tiktok_mark
        tm = tiktok_mark.scan(v, step=0.5)
        if tiktok_mark.verdict(tm):
            fail(f"DÍNH LOGO TIKTOK ở {len(tm['hits'])} khung (vd {tm['hits'][0][0]}s, vị trí {tm['hits'][0][2]})"
                 + (f"; có outro TikTok từ {tm['outro_start']}s" if tm["outro_start"] else "")
                 + " -> dùng footage không watermark / blur vùng logo / cắt outro")
        else:
            ok("không có logo TikTok")
    except ImportError:
        warn("thiếu numpy: không kiểm được logo TikTok")

    # ---------- black / frozen frames
    bd = sh(["ffmpeg", "-nostdin", "-i", v, "-vf", "blackdetect=d=0.08:pix_th=0.06", "-an", "-f", "null", "-"]).stderr
    blacks = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", bd)
    blacks = [(float(a), float(b)) for a, b in blacks if float(a) < dur - 0.6]  # fade-out at the end is fine
    (warn if blacks else ok)(f"khung đen giữa video: {blacks[:3]}" if blacks else "không có khung đen")
    fz = sh(["ffmpeg", "-nostdin", "-i", v, "-vf", "freezedetect=n=0.002:d=1.6", "-an", "-f", "null", "-"]).stderr
    frozen = re.findall(r"freeze_start: ([\d.]+)", fz)
    allowed = man and any(c.get("meme_fx") in ("freeze_zoom", "freeze") for c in man.get("clips", []))
    if frozen and not allowed:
        warn(f"hình đứng im >1.6s tại {frozen[:3]} (clip ngắn hơn cần thiết?)")

    # ---------- pacing
    if man:
        pts = man["cuts"][1:] + [dur]
        prev = 0.0
        gaps = []
        for p in pts:
            if p - prev > 0.15:
                gaps.append(p - prev)
            prev = p
        if gaps:
            med = sorted(gaps)[len(gaps) // 2]
            if str(man.get("style", "")).startswith("spa"):
                lo, hi, ref = 1.3, 2.9, "spa: 1.6–2.5s"
            elif man.get("emotion") in ("am_ap", "hoai_niem", "cam_dong"):
                lo, hi, ref = 1.2, 4.5, "video cảm xúc (phóng sự/kể chuyện): 2–3.5s, cho khoảnh khắc thở"
            elif man.get("style") in ("genz_box", "genz_minimal", "aesthetic_serif", "rank_mukbang", "vlog_diary"):
                lo, hi, ref = 1.2, 4.2, "trend vlog/food 2026: 2.7–3.4s"
            elif man.get("voice") == "thuyet_minh":
                lo, hi, ref = 1.0, 3.6, "thuyết minh: 1.5–3s, cắt theo câu"
            else:
                lo, hi, ref = 0.8, 1.8, "mẫu viral: 1.0–1.4s"
            (ok if lo <= med <= hi else warn)(f"cảnh trung bình {med:.2f}s ({ref})")
            (ok if max(gaps) <= (8.0 if hi > 4 else 3.3) else warn)(f"cảnh dài nhất {max(gaps):.2f}s")

    # ---------- text placement (from the manifest boxes = solid glyph pixels)
    if man:
        texts = [t for t in man["texts"] if t["role"] not in ("watermark", "decor")]
        if texts:
            (ok if min(t["start"] for t in texts) <= 0.3 else fail)("có chữ hook ngay frame đầu")
            for t in texts:
                b = t.get("box")
                if not b:
                    continue
                x0, y0, x1, y1 = b
                if y1 > 1450 or y0 < 200 or x0 < 60 or x1 > 1020 or (x1 > W * 0.88 and y1 > H * 0.48):
                    fail(f"chữ ngoài vùng an toàn: '{t['text'][:40]}'")
                tol = 26 if t.get("tilted") else 6   # chữ nghiêng/uốn cong có chủ ý: khung bao lệch là bình thường
                if t["role"] in ("title", "caption", "subtitle", "end_title", "end_line", "kicker") and abs((x0 + x1) / 2 - W / 2) > tol \
                        and abs(t["cx"] - W / 2) < 30:
                    fail(f"chữ lệch tâm {((x0 + x1) / 2 - W / 2):+.0f}px: '{t['text'][:40]}'")
                if t.get("autofix"):
                    ok(f"đã tự tăng độ đọc ({t['autofix']}): '{t['text'][:30]}'")
            if not any(t["role"] in ("end_title", "end_line") for t in texts):
                warn("không có end card")

    # ---------- sheets
    base = os.path.splitext(v)[0]
    n = int(dur) + 1
    cols = 8 if n > 12 else 6
    rows = (n + cols - 1) // cols
    zones = ("drawbox=x=0:y=ih*0.755:w=iw:h=ih*0.245:color=red@0.28:t=fill,"
             "drawbox=x=iw*0.88:y=ih*0.48:w=iw*0.12:h=ih*0.30:color=red@0.28:t=fill,"
             "drawbox=x=0:y=0:w=iw:h=ih*0.104:color=red@0.28:t=fill")
    sh(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", v, "-vf", f"fps=1,{zones},scale=216:384,tile={cols}x{rows}",
        "-frames:v", "1", base + "_qc_sheet.jpg"])
    if man and man["texts"]:
        times = sorted({round(t["start"] + min(0.45, (t["end"] - t["start"]) / 2), 2) for t in man["texts"] if t["role"] != "watermark"})[:24]
        sel = "+".join(f"eq(n,{int(tt * 30)})" for tt in times)
        c2 = min(6, len(times)); r2 = (len(times) + c2 - 1) // c2
        sh(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", v, "-vf", f"select='{sel}',scale=360:640,tile={c2}x{r2}",
            "-frames:v", "1", "-vsync", "0", base + "_text_check.jpg"])

    fails = [m for s, m in res if s == "FAIL"]
    lines = [f"[{s}] {m}" for s, m in res]
    verdict = "FAIL" if fails else "PASS"
    lines.append(f"QC VERDICT: {verdict}  ({len(fails)} lỗi chặn, {sum(1 for s, _ in res if s == 'WARN')} cảnh báo)")
    lines.append(f"BẮT BUỘC mở và nhìn: {base}_text_check.jpg (chữ, font, dấu, độ cân) và {base}_qc_sheet.jpg (màu, nhịp)")
    open(v + ".qc.txt", "w", encoding="utf-8").write("\n".join(lines) + "\n")
    if not quiet:
        print("\n".join(lines))
    return not fails


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    sys.exit(0 if run_qc(sys.argv[1]) else 1)
