#!/usr/bin/env python3
"""TikTok food-video renderer: plan.json -> finished 1080x1920 MP4.

  python render.py plan.json                 # full render
  python render.py plan.json --preview       # stills at key moments only (fast), no video
  python render.py plan.json --only-segments # re-cut clips, skip final mix

What it does (each step mirrors what the reference creators do in CapCut):
  1. Cuts every clip to the beat grid of the music (or to fixed seconds),
     auto-rotates, tone-maps iPhone HDR, crops to 9:16, adds subtle camera
     moves / punch-zoom / flash, applies the colour grade.
  2. Renders every text card with Pillow (real Vietnamese diacritics, soft
     shadow, keyword highlight, arc, sparkles) and animates it (pop/fade/slide).
  3. Mixes music + voice-over (auto ducking) + native food sound (ASMR) + SFX,
     normalises to -14 LUFS / -1.5 dBTP (TikTok loudness).
  4. Writes <output>.manifest.json (cut times, text boxes) for qc.py.

Plan format: see references/plan-schema.md.  Requires ffmpeg + Pillow;
librosa (optional) for automatic beat detection.
"""
import argparse, json, math, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import textcard  # noqa: E402
from meme_lib import meme_path, meme_info  # noqa: E402

W, H, FPS = 1080, 1920, 30

# ---------------------------------------------------------------- colour grades
SHARP = "unsharp=5:5:0.5:5:5:0"
GRADES = {
    # Default. Measured on the reference videos: warm cast (Cr up, Cb down),
    # +15-20% saturation, gentle S-contrast, highlights kept soft (not clipped).
    "appetite_warm": "eq=contrast=1.06:saturation=1.08:gamma=0.98,"
                     "colorbalance=rs=0.02:bs=-0.03:rm=0.035:bm=-0.035:rh=0.025:bh=-0.03,"
                     "vibrance=intensity=0.12," + SHARP,
    # Hotpot / crawfish / kimchi / chilli: reds & oranges pop, yellows golden.
    "red_spicy": "eq=contrast=1.07:saturation=1.1:gamma=0.97,"
                 "selectivecolor=reds=0 -0.06 0.06 0:yellows=0 0 0.12 0,"
                 "colorbalance=rm=0.04:bm=-0.035:rh=0.02:bh=-0.02,"
                 "vibrance=intensity=0.14," + SHARP,
    # Night street food, BBQ, neon: lifted shadows, warm highlights, slightly cool shadows.
    "night_glow": "curves=master='0/0.035 0.25/0.24 0.75/0.79 1/0.97',"
                  "eq=contrast=1.05:saturation=1.08,"
                  "colorbalance=rs=-0.02:bs=0.03:rh=0.045:gh=0.01:bh=-0.045,"
                  "vibrance=intensity=0.14," + SHARP,
    # Bright cafe / brunch / dessert / pasta by the window: airy, clean, a bit warm.
    "bright_cafe": "eq=brightness=0.03:contrast=0.97:saturation=1.04:gamma=1.05,"
                   "colorbalance=rm=0.02:bm=-0.02:rh=0.015:bh=-0.012,"
                   "vibrance=intensity=0.1," + SHARP,
    # Old-Chinese / Korean decor, cinematic: warm mids, teal shadows, grain, vignette.
    "moody_film": "eq=contrast=1.08:saturation=0.97:gamma=1.04,"
                  "colorbalance=rs=-0.04:gs=0.01:bs=0.05:rm=0.05:bm=-0.05:rh=0.04:bh=-0.03,"
                  "noise=alls=5:allf=t,vignette=angle=PI/5," + SHARP,
    # Sushi, salad, matcha, seafood on ice: clean greens, neutral-cool whites.
    "fresh_clean": "eq=contrast=1.05:saturation=1.06:brightness=0.015,"
                   "selectivecolor=greens=-0.08 0 0.06 0:cyans=-0.05 0 0 0,"
                   "colorbalance=rm=0.015:bh=0.015,vibrance=intensity=0.15," + SHARP,
    # Dark cinematic warm (@utcungdidau): matte highlights (~Y 122), low key (~Y 80), warm, soft saturation.
    # Measured on the reference: Y 79-83, top 10% 117-138, Cr 137-141. Food still reads warm and appetising.
    "cine_dark": "eq=contrast=1.0:saturation=1.18:gamma=0.9,curves=master='0/0.025 0.5/0.43 1/0.74',"
                 "colorbalance=bs=0.015:rm=0.05:bm=-0.045:rh=0.06:bh=-0.06,vignette=angle=PI/5",
    # ---- spa / beauty
    # Soft Korean-spa look: lifted blacks, lower contrast, gentle glow, peachy-pink skin, calm greens.
    "spa_soft": "eq=contrast=0.94:brightness=0.025:saturation=0.96:gamma=1.04,"
                "colorbalance=rs=0.01:bs=0.02:rm=0.015:gm=-0.005:bm=0.005:rh=0.02:bh=0.01,"
                "curves=master='0/0.045 0.5/0.52 1/0.975',"
                "split[sg0][sg1];[sg1]gblur=sigma=14[sg2];[sg0][sg2]blend=all_mode=screen:all_opacity=0.12",
    # Clean clinic look: bright, neutral-cool whites, crisp.
    "spa_clean": "eq=brightness=0.035:contrast=1.02:saturation=0.97:gamma=1.03,"
                 "colorbalance=rs=-0.01:bs=0.015:rh=-0.005:bh=0.012,unsharp=5:5:0.4:5:5:0",
    # Candle / herbal / massage room: warm amber, deep but soft shadows.
    "spa_candle": "eq=contrast=1.02:saturation=1.03:gamma=1.02,"
                  "colorbalance=rs=0.02:bs=-0.03:rm=0.04:bm=-0.04:rh=0.03:bh=-0.03,"
                  "curves=master='0/0.04 0.6/0.6 1/0.96',vignette=angle=PI/6",
    "none": "null",
}

HDR_TONEMAP = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,"
               "tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")


def run(cmd, quiet=True):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                       encoding="utf-8", errors="replace")
    if p.returncode != 0:
        sys.stderr.write("\n".join(p.stderr.splitlines()[-25:]) + "\n")
        raise SystemExit(f"command failed: {' '.join(cmd[:6])} ...")
    return p.stdout


def probe(path):
    if not os.path.isfile(path):
        raise SystemExit(f"Lỗi: không thấy file: {path}")
    out = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", path])
    j = json.loads(out or "{}")
    if not j.get("streams"):
        raise SystemExit(f"Lỗi: file không đọc được (hỏng hoặc không phải video/ảnh): {path}")
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
    info = {"dur": float(j["format"].get("duration", 0) or 0), "has_audio": a is not None, "is_image": False}
    if v:
        info["w"], info["h"] = int(v["width"]), int(v["height"])
        info["hdr"] = v.get("color_transfer") in ("arib-std-b67", "smpte2084")
        info["is_image"] = v.get("codec_name") in ("png", "mjpeg", "webp", "bmp") and info["dur"] < 0.1
    return info


def db(x):
    return 10 ** (x / 20.0)


# ---------------------------------------------------------------- beat grid
def beat_grid(music, total_hint=180):
    """seconds (timeline-relative) of every beat after music.start"""
    start = float(music.get("start", 0))
    if music.get("bpm"):
        period = 60.0 / float(music["bpm"])
        first = float(music.get("first_beat", start)) - start
        while first < 0:
            first += period
        return [first + k * period for k in range(int(total_hint / period) + 2)]
    try:
        import librosa, numpy as np
    except ImportError:
        print("! librosa not installed: pip install librosa  (or give music.bpm). Using 100 BPM.")
        return [k * 0.6 for k in range(int(total_hint / 0.6) + 2)]
    tmp = tempfile.mktemp(suffix=".wav")
    run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-ss", str(start), "-t", str(total_hint), "-i", music["src"],
         "-ac", "1", "-ar", "22050", tmp])
    y, sr = librosa.load(tmp, sr=22050)
    os.remove(tmp)
    tempo, frames = librosa.beat.beat_track(y=y, sr=sr, units="frames")
    bt = librosa.frames_to_time(frames, sr=sr).tolist()
    print(f"  music tempo ~{float(np.atleast_1d(tempo)[0]):.0f} BPM, {len(bt)} beats")
    return bt


def schedule(plan, grid):
    """assign start/dur to every clip; beats-based clips snap to the grid"""
    g = [0.0] + [b for b in grid if b > 0.12]
    t, gi = 0.0, 0
    for c in plan["clips"]:
        if "beats" in c and g:
            n = int(c["beats"])
            while gi < len(g) and g[gi] < t - 0.02:
                gi += 1
            j = min(gi + n, len(g) - 1)
            end = g[j] if j > gi else t + n * 0.6
            gi = j
        else:
            d0 = c.get("dur")
            if d0 is None and c.get("meme"):
                mi = meme_info(c["meme"])
                d0 = mi.get("dur", 1.5) if mi else 1.5
            end = t + float(d0 if d0 is not None else 1.2)
            if plan.get("beat_sync") and g:
                near = min(g, key=lambda b: abs(b - end))
                if abs(near - end) < 0.35 and near > t + 0.3:
                    end = near
        c["_start"], c["_dur"] = round(t, 4), round(end - t, 4)
        t = end
    return t


# ---------------------------------------------------------------- clip segment
def move_filter(move, dur, focus):
    """camera move on a 1080x1920 frame using zoompan on a 2x canvas (smooth)"""
    fx, fy = focus
    N = max(1, int(round(dur * FPS)))
    if move in (None, "none"):
        return ""
    if move == "push_in":
        z = f"1+0.045*on/{N}"
    elif move == "pull_out":
        z = f"1.045-0.045*on/{N}"
    elif move == "punch":  # quick zoom hit at the cut then settle (beat accent)
        z = f"1+0.13*max(0,1-on/{int(FPS*0.3)})^2"
    elif move in ("pan_left", "pan_right", "pan_up", "pan_down"):
        z = "1.1"
    else:
        return ""
    x = f"(iw-iw/zoom)*{fx}"
    y = f"(ih-ih/zoom)*{fy}"
    if move == "pan_left":
        x = f"(iw-iw/zoom)*(0.85-0.7*on/{N})"
    if move == "pan_right":
        x = f"(iw-iw/zoom)*(0.15+0.7*on/{N})"
    if move == "pan_up":
        y = f"(ih-ih/zoom)*(0.85-0.7*on/{N})"
    if move == "pan_down":
        y = f"(ih-ih/zoom)*(0.15+0.7*on/{N})"
    return (f"scale={W*2}:{H*2}:flags=bicubic,zoompan=z='{z}':x='{x}':y='{y}':d=1:s={W}x{H}:fps={FPS},")


LAYOUTS = {  # cells (x, y, w, h) with 6 px white gutters
    "grid4": [(6, 6, 531, 951), (543, 6, 531, 951), (6, 963, 531, 951), (543, 963, 531, 951)],
    "split_lr": [(6, 6, 531, 1908), (543, 6, 531, 1908)],
    "split_tb": [(6, 6, 1068, 951), (6, 963, 1068, 951)],
    # 2 clips stacked full-width on BLACK with a 220 px band in the middle for the caption
    # (Đi Ăn Thôi / Zeroism). Put the caption of this clip at y 0.5 -> it sits inside the band.
    "split_band": [(0, 0, 1080, 850), (0, 1070, 1080, 850)],
}
LAYOUT_BG = {"split_band": "black"}


def make_layout_segment(c, i, plan, tmpdir, crf):
    """2x2 grid / split screen: several clips playing at once on a white board"""
    cells = LAYOUTS[c["layout"]]
    dur = c["_dur"]
    gname = c.get("grade") or plan.get("grade", "appetite_warm")
    grade = GRADES.get(gname, gname)
    cmd = ["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "lavfi", "-t", str(dur + 0.2), "-i",
           f"color=c={LAYOUT_BG.get(c['layout'], 'white')}:s={W}x{H}:r={FPS}", "-f", "lavfi", "-t", str(dur + 0.2), "-i", "anullsrc=r=48000:cl=stereo"]
    fc, last = [], "[0:v]"
    for k, (cell, item) in enumerate(zip(cells, c["srcs"])):
        item = item if isinstance(item, dict) else {"src": item}
        info = probe(item["src"])
        if info["is_image"]:
            cmd += ["-loop", "1", "-framerate", str(FPS), "-t", str(dur + 0.2), "-i", item["src"]]
        else:
            cmd += ["-ss", str(item.get("in", 0)), "-t", str(dur + 0.2), "-i", item["src"]]
        x, y, w, h = cell
        pre = HDR_TONEMAP + "," if info.get("hdr") else ""
        fc.append(f"[{k+2}:v]{pre}setpts=PTS-STARTPTS,scale={w}:{h}:force_original_aspect_ratio=increase,"
                  f"crop={w}:{h},fps={FPS},{grade.replace('[sg', f'[sg{k}x')},setsar=1[c{k}]")
        fc.append(f"{last}[c{k}]overlay={x}:{y}:eof_action=repeat[g{k}]")
        last = f"[g{k}]"
    fc.append(f"{last}format=yuv420p,trim=duration={dur}[v]")
    fc.append(f"[1:a]atrim=duration={dur}[a]")
    out = os.path.join(tmpdir, f"seg_{i:03d}.mov")
    cmd += ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast",
            "-crf", str(crf), "-pix_fmt", "yuv420p", "-r", str(FPS), "-g", str(FPS), "-c:a", "pcm_s16le", "-ar", "48000",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", out + ".part.mov"]
    run(cmd)
    os.replace(out + ".part.mov", out)
    return out


def make_meme_segment(c, i, plan, tmpdir, crf):
    """full-screen meme cutaway: meme video fitted 9:16 over a blurred copy of itself, own audio kept, no grade"""
    mi = meme_info(c["meme"])
    src = mi["file"]
    dur = c["_dur"]
    gain = c.get("audio_db", 0)
    info = probe(src)
    fc = (f"[0:v]setpts=PTS-STARTPTS,fps={FPS},split[m0][m1];"
          f"[m0]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=sigma=40,eq=brightness=-0.12[bgm];"
          f"[m1]scale={W}:{H}:force_original_aspect_ratio=decrease[fgm];"
          f"[bgm][fgm]overlay=(W-w)/2:(H-h)/2,tpad=stop_mode=clone:stop_duration={dur},trim=duration={dur},setsar=1,format=yuv420p[v];")
    if info["has_audio"]:
        fc += f"[0:a]aresample=48000,aformat=channel_layouts=stereo,volume={db(gain)},apad,atrim=duration={dur}[a]"
    else:
        fc += f"[1:a]atrim=duration={dur}[a]"
    out = os.path.join(tmpdir, f"seg_{i:03d}.mov")
    run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-ss", str(c.get("in", 0)), "-i", src, "-f", "lavfi", "-t", str(dur + 0.2),
         "-i", "anullsrc=r=48000:cl=stereo", "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264",
         "-preset", "veryfast", "-crf", str(crf), "-pix_fmt", "yuv420p", "-r", str(FPS), "-g", str(FPS), "-c:a", "pcm_s16le",
         "-ar", "48000", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", out + ".part.mov"])
    os.replace(out + ".part.mov", out)
    return out


def meme_fx_filters(fx, dur, focus):
    """self-made meme effects on normal footage (no copyright)"""
    fx_x, fx_y = focus
    N = max(1, int(round(dur * FPS)))
    if fx == "freeze_zoom":  # play 45%, then freeze + slow zoom + desaturate (record-scratch moment)
        p = round(dur * 0.45, 3)
        P = int(p * FPS)
        return [f"trim=duration={p},tpad=stop_mode=clone:stop_duration={dur}",
                f"scale={W*2}:{H*2},zoompan=z='if(lt(on,{P}),1,min(1.28,1+0.28*(on-{P})/{max(1, N-P)}))':"
                f"x='(iw-iw/zoom)*{fx_x}':y='(ih-ih/zoom)*{fx_y}':d=1:s={W}x{H}:fps={FPS}",
                f"hue=s='if(lt(t,{p}),1,0.55)'"]
    if fx == "dramatic_zoom":  # snap zoom to the focus point in 0.25 s and hold
        return [f"scale={W*2}:{H*2},zoompan=z='min(1.55,1+0.55*on/8)':x='(iw-iw/zoom)*{fx_x}':y='(ih-ih/zoom)*{fx_y}':"
                f"d=1:s={W}x{H}:fps={FPS}"]
    if fx == "shake":
        return [f"scale={int(W*1.08)}:{int(H*1.08)},crop={W}:{H}:x='(iw-ow)/2+16*sin(n*1.9)':y='(ih-oh)/2+14*cos(n*2.6)'"]
    if fx == "bw":
        return ["hue=s=0", "vignette=angle=PI/4"]
    return []


def make_segment(c, i, plan, tmpdir, crf=16):
    if c.get("layout"):
        return make_layout_segment(c, i, plan, tmpdir, crf)
    if c.get("meme"):
        return make_meme_segment(c, i, plan, tmpdir, crf)
    src = c["src"]
    info = probe(src)
    dur = c["_dur"]
    speed = float(c.get("speed", 1.0))
    src_in = float(c.get("in", 0))
    need = dur * speed
    if not info["is_image"] and not c.get("_no_stab"):
        # chống rung (stabilize.py): đo rung tay, chỉ xử lý khi cần; bản đã chống rung được cache
        import stabilize
        try:
            s_src, s_in, s_info = stabilize.for_clip(c, plan, need, pre=(HDR_TONEMAP + ",") if info.get("hdr") else "")
        except Exception as e:  # noqa: BLE001 - never block a render because of stabilisation
            print(f"  ! chống rung lỗi ở clip {i}: {e} -> dùng bản gốc")
            s_src, s_in, s_info = src, src_in, None
        c["_stab"] = s_info
        if s_info and s_info.get("stabilized"):
            print(f"  chống rung clip {i} ({os.path.basename(src)}): rung {s_info.get('jitter', '?')}% -> chế độ {s_info['mode']}")
            src, src_in = s_src, s_in
            info = probe(src)
    gname = c.get("grade") or plan.get("grade", "appetite_warm")
    grade = GRADES.get(gname, gname)  # preset name, or a raw ffmpeg filter chain
    exp = float(c.get("exposure", 0))
    focus = c.get("focus", [0.5, 0.5])
    vf = []
    if info.get("hdr"):
        vf.append(HDR_TONEMAP)
    vf.append(f"setpts=(PTS-STARTPTS)/{speed}" if not info["is_image"] else "setpts=PTS-STARTPTS")
    fit = c.get("fit", plan.get("fit", "cover"))
    if fit == "letterbox_blur" and not info["is_image"] and info.get("w", 0) > info.get("h", 1):
        # horizontal footage kept whole, centred on a dark blurred copy of itself (thuyết minh / re-voice style)
        ly = float(c.get("frame_y", plan.get("frame_y", 0.42)))
        vf.append(f"split[lbA][lbB];[lbB]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                  f"boxblur=28:3,eq=brightness=-0.22:saturation=0.7[lbG];[lbA]scale={W}:-2:flags=lanczos[lbF];"
                  f"[lbG][lbF]overlay=0:'{ly}*{H}-h/2'")
    else:
        # cover-crop to 9:16 around the focus point
        vf.append(f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos")
        vf.append(f"crop={W}:{H}:(iw-{W})*{focus[0]}:(ih-{H})*{focus[1]}")
    vf.append(f"fps={FPS}")
    mfx = meme_fx_filters(c.get("meme_fx"), dur, focus)
    mv = c.get("move", plan.get("default_move", "push_in"))
    if mfx:
        vf += mfx
        if c.get("meme_fx") in ("freeze_zoom", "dramatic_zoom"):
            mv = "none"
    m = move_filter(mv, dur, focus)
    if m:
        vf.append(m.rstrip(","))
    if exp:
        vf.append(f"eq=brightness={exp}")
    if plan.get("_emotion_grade_add") and not c.get("meme"):
        vf.append(plan["_emotion_grade_add"])
    strength = float(c.get("grade_strength", plan.get("grade_strength", 1.0)))
    if strength >= 0.99 or grade == "null":
        vf.append(grade)
    else:  # mix graded + ungraded (footage that is already vivid, e.g. iPhone "Vivid" mode)
        vf.append(f"split[gp0][gp1];[gp1]{grade}[gp2];[gp0][gp2]blend=all_mode=normal:all_opacity={strength:.2f}")
    for bi, b in enumerate(c.get("blur", [])):
        bx, by, bw, bh = (b["box"] if isinstance(b, dict) else b)
        k = int(b.get("strength", 22)) if isinstance(b, dict) else 22
        X, Y, BW, BH = int(bx * W), int(by * H), max(8, int(bw * W)), max(8, int(bh * H))
        vf.append(f"split[bl{bi}a][bl{bi}b];[bl{bi}b]crop={BW}:{BH}:{X}:{Y},boxblur={k}:2[bl{bi}c];"
                  f"[bl{bi}a][bl{bi}c]overlay={X}:{Y}")
    fx = c.get("fx")
    if fx == "flash":
        vf.append("fade=in:st=0:d=0.13:color=white")
    if fx == "dip":
        vf.append("fade=in:st=0:d=0.2:color=black")
    if c.get("fade_out"):
        vf.append(f"fade=out:st={max(0, dur-0.35)}:d=0.35")
    vf.append("setsar=1,format=yuv420p")
    vf.append(f"trim=duration={dur}")
    out = os.path.join(tmpdir, f"seg_{i:03d}.mp4")
    cmd = ["ffmpeg", "-nostdin", "-y", "-v", "error"]
    if info["is_image"]:
        cmd += ["-loop", "1", "-framerate", str(FPS), "-t", str(dur + 0.2), "-i", src]
    else:
        if src_in + need > info["dur"] + 0.05:
            print(f"  ! clip {i} ({os.path.basename(src)}) is shorter than needed "
                  f"({info['dur']:.2f}s < in {src_in}+{need:.2f}); last frame will hold")
            vf.insert(-1, f"tpad=stop_mode=clone:stop_duration={need}")
        cmd += ["-ss", str(src_in), "-t", str(need + 0.1), "-i", src]
    cmd += ["-f", "lavfi", "-t", str(dur + 0.2), "-i", "anullsrc=r=48000:cl=stereo"]
    keep = info["has_audio"] and not info["is_image"]
    if keep:
        at = []
        s = speed
        while s > 2.0:
            at.append("atempo=2.0"); s /= 2
        while s < 0.5:
            at.append("atempo=0.5"); s /= 0.5
        at.append(f"atempo={s}")
        gain = c.get("audio_db")
        a_chain = f"[0:a]aresample=48000,aformat=channel_layouts=stereo,{','.join(at)}" + (f",volume={db(gain)}" if gain is not None else "")
        afo = float(c.get("audio_fade_out") or 0)
        if afo > 0:   # nhịp lặng trước khoảnh khắc chính
            a_chain += f",apad,atrim=duration={dur},afade=t=out:st={max(0, dur - afo):.3f}:d={afo:.3f},asetpts=PTS-STARTPTS[a]"
        else:
            a_chain += f",apad,atrim=duration={dur},asetpts=PTS-STARTPTS[a]"
    else:
        a_chain = f"[1:a]atrim=duration={dur}[a]"
    fc = f"[0:v]{','.join(vf)}[v];{a_chain}"
    cmd += ["-filter_complex", fc, "-map", "[v]", "-map", "[a]",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf), "-pix_fmt", "yuv420p",
            "-r", str(FPS), "-g", str(FPS), "-c:a", "pcm_s16le", "-ar", "48000",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
            out.replace(".mp4", ".part.mov")]
    run(cmd)
    final = out.replace(".mp4", ".mov")
    os.replace(cmd[-1], final)
    return final


# ---------------------------------------------------------------- time refs
def tref(v, clips, end=False):
    """number | "c3" (start of clip 3) | "c3e" (end of clip 3) | "c3+0.4" """
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip()
    off = 0.0
    for sign in ("+", "-"):
        if sign in s[1:]:
            k = s.rindex(sign)
            off = float(s[k:]); s = s[:k]
            break
    if s.startswith("c"):
        idx = int(s[1:].rstrip("e"))
        c = clips[idx]
        base = c["_start"] + (c["_dur"] if s.endswith("e") else 0)
        return base + off
    if s == "end":
        last = clips[-1]
        return last["_start"] + last["_dur"] + off
    return float(s) + off


# ---------------------------------------------------------------- text overlays
def make_card(t, sp, styles, fix=None):
    """render one text item -> (RGBA image, role, default y, info). fix = style override for auto-fixes"""
    info = {}
    if "image" in t:  # any PNG graphic: sticker, doodle, fake search screen, tier list, logo
        from PIL import Image as _I
        img = _I.open(t["image"]).convert("RGBA")
        sc = float(t.get("scale", 1.0))
        if sc != 1.0:
            img = img.resize((max(1, int(img.width * sc)), max(1, int(img.height * sc))))
        return img, t.get("role", "label"), 0.5, info
    if "block" in t:
        parts, roles = [], []
        for p in t["block"]:
            if "row" in p:  # horizontal row inside the block
                rp = []
                for q in p["row"]:
                    ov = dict(q.get("override") or {})
                    if fix:
                        ov.update({k: v for k, v in fix.items() if not k.startswith("_")})
                    rp.append((textcard.style_for(styles, sp, q["role"], ov), q["text"]))
                parts.append((None, textcard.render_row(rp, p.get("gap", 36))))
                roles.append(p["row"][0]["role"])
                continue
            ov = dict(p.get("override") or {})
            if fix:
                ov.update(fix)
            parts.append((textcard.style_for(styles, sp, p["role"], ov), p["text"]))
            roles.append(p["role"])
        img = textcard.render_block(parts, gap=t.get("gap", 0))
        info["part_lines"] = list(zip(roles, img.info.get("lines", [1] * len(roles))))
        st0 = textcard.style_for(styles, sp, roles[0])
        info["tilted"] = any((textcard.style_for(styles, sp, r_) or {}).get("rotate") or (textcard.style_for(styles, sp, r_) or {}).get("arc")
                             for r_ in roles if r_)
        info["anim"] = st0.get("anim") if roles[0] == "title" else None
        y = st0.get("y", 0.3) + 0.04
        return img, roles[0], y, info
    ov = dict(t.get("override") or {})
    if fix:
        ov.update(fix)
    st = textcard.style_for(styles, sp, t["role"], ov)
    img = textcard.render(t["text"], st)
    info["lines"] = img.info.get("lines", 1)
    info["tilted"] = bool(st.get("rotate") or st.get("arc"))
    info["x"] = st.get("x", 0.5)
    info["text_color"] = st.get("color", "#FFFFFF")
    info["has_bg"] = bool(st.get("bg"))
    info["anim"] = st.get("anim")
    return img, t["role"], st.get("y", 0.3), info


# chuyển động chữ đa dạng kiểu CapCut: mỗi role có một bộ, chọn xoay vòng theo nội dung -> không video nào "một màu"
ROLE_ANIMS = {
    "title": ["stamp", "bounce", "zoom_in", "pop"], "end_title": ["bounce", "zoom_in", "stamp"],
    "dish": ["slide_left", "pop", "slide_right", "stamp"], "label": ["stamp", "pop", "shake"], "stamp": ["stamp", "shake"],
    "kicker": ["wipe", "slide_right", "rise"], "caption": ["rise", "fade", "wipe", "rise"], "dish_desc": ["rise", "fade"],
    "subtitle": ["rise", "wipe", "fade"], "minus": ["shake", "rise"], "note": ["pop", "spin_in"], "pov": ["wipe", "rise"],
}
_ANIM_STATE = {"mix": True, "seed": ""}


def _auto_anim(role, t, k):
    if not _ANIM_STATE["mix"]:
        return "pop" if role in ("title", "dish", "end_title", "stamp", "label") else "fade"
    opts = ROLE_ANIMS.get(role)
    if not opts:
        return "fade"
    import zlib
    h = zlib.crc32(f"{_ANIM_STATE['seed']}|{role}|{k}".encode())
    return opts[h % len(opts)]


def place_card(img, t, role, y_def, info, k, tmpdir, start, end, x_def=0.5):
    if img.width > W - 40:  # keep inside frame
        r = (W - 40) / img.width
        img = img.resize((int(img.width * r), int(img.height * r)))
    x = t.get("x", info.get("x", x_def))
    y = t.get("y", y_def)
    # optical centring: put the centre of the solid glyphs (not of the shadow halo) on the target
    vb = textcard.visual_box(img) if "image" not in t else (0, 0, img.width, img.height)
    vcx, vcy = (vb[0] + vb[2]) / 2, (vb[1] + vb[3]) / 2
    cx = x * W + (img.width / 2 - vcx)
    cy = y * H + (img.height / 2 - vcy)
    if not t.get("allow_offsafe") and role not in ("watermark", "decor"):
        # tự vừa vùng an toàn: khối chữ quá to/lệch -> thu nhỏ đều rồi dời vào trong (y 200–1450, x 60–1020,
        # nửa dưới tránh cột nút phải x > 0.88W). Không bắt sếp sửa tay những lỗi máy tự sửa được.
        vw, vh = vb[2] - vb[0], vb[3] - vb[1]
        top_y = cy - img.height / 2 + vb[1]
        low = top_y + vh > H * 0.48
        maxw = (W * 0.88 - 66) if low else 948
        sc = min(1.0, maxw / max(vw, 1), 1230 / max(vh, 1))
        if sc < 0.995:
            img = img.resize((max(1, int(img.width * sc)), max(1, int(img.height * sc))))
            vb = textcard.visual_box(img) if "image" not in t else (0, 0, img.width, img.height)
            vcx, vcy = (vb[0] + vb[2]) / 2, (vb[1] + vb[3]) / 2
            cx = x * W + (img.width / 2 - vcx)
            cy = y * H + (img.height / 2 - vcy)
            print(f"  tự thu nhỏ chữ x{sc:.2f} cho vừa vùng an toàn: '{str(t.get('text') or role)[:30]}'")
        x0 = cx - img.width / 2 + vb[0]; x1 = cx - img.width / 2 + vb[2]
        y0 = cy - img.height / 2 + vb[1]; y1 = cy - img.height / 2 + vb[3]
        dy = (210 - y0) if y0 < 210 else ((1440 - y1) if y1 > 1440 else 0)
        right = (W * 0.88 - 6) if (y1 + dy) > H * 0.48 else 1014
        dx = (66 - x0) if x0 < 66 else ((right - x1) if x1 > right else 0)
        if dx or dy:
            cx += dx; cy += dy
            if abs(dy) > 4 or abs(dx) > 4:
                print(f"  tự dời chữ ({dx:+.0f},{dy:+.0f}) px vào vùng an toàn: '{str(t.get('text') or role)[:30]}'")
    p = os.path.join(tmpdir, f"txt_{k:03d}.png")
    img.save(p)
    box = (cx - img.width / 2 + vb[0], cy - img.height / 2 + vb[1], cx - img.width / 2 + vb[2], cy - img.height / 2 + vb[3])
    return {"png": p, "start": start, "end": end, "cx": cx, "cy": cy, "w": img.width, "h": img.height, "box": box,
            "anim": t.get("anim", info.get("anim") or _auto_anim(role, t, k)),
            "role": role, "image": "image" in t, "custom_y": "y" in t, "allow_offsafe": t.get("allow_offsafe", False),
            "lines": info.get("lines", 1), "part_lines": info.get("part_lines"), "item": t, "tilted": info.get("tilted", False),
            "text_color": info.get("text_color"), "has_bg": info.get("has_bg"),
            "text": t.get("text") or " / ".join(p_.get("text") or " ".join(q["text"] for q in p_["row"]) for p_ in t.get("block", []))}


CAPTION_ROLES = {"caption", "dish_desc", "minus", "tip", "price", "question", "cta", "pov", "note"}


def _clip_frame(c, w=270, h=480):
    """mid frame of a clip, cover-cropped to 9:16 like the render (grey + saturation), or None"""
    import numpy as np
    if c.get("meme") or c.get("layout") or not c.get("src") or not os.path.exists(c["src"]):
        return None
    info = probe(c["src"])
    if info["is_image"]:
        t = 0
    else:
        t = float(c.get("in", 0)) + c["_dur"] * float(c.get("speed", 1.0)) / 2
    fx, fy = c.get("focus", [0.5, 0.5])
    vf = (f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}:(iw-{w})*{fx}:(ih-{h})*{fy},format=rgb24")
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t}", "-i", c["src"], "-frames:v", "1",
                          "-vf", vf, "-f", "rawvideo", "-"], capture_output=True).stdout
    if len(raw) < w * h * 3:
        return None
    return np.frombuffer(raw[: w * h * 3], np.uint8).reshape(h, w, 3).astype(np.float32)


def quiet_anchors(plan):
    """bố cục kiểu video mẫu: caption ở 1/3 trên, nằm trên KHOẢNG TRỐNG phía trên món, cùng 1 độ cao cả video.
    -> (global_y, {clip_index: y}) ; đo độ 'bận' (cạnh + độ bão hoà màu = món ăn) của từng dải ngang."""
    import numpy as np
    cand = [round(0.13 + 0.02 * i, 2) for i in range(14)]          # 0.13 … 0.39
    per = {}
    for k, c in enumerate(plan["clips"]):
        a = _clip_frame(c)
        if a is None:
            continue
        g = a.mean(2)
        e = np.abs(np.diff(g, axis=0))[:, :-1] + np.abs(np.diff(g, axis=1))[:-1, :]
        sat = (a.max(2) - a.min(2))[:-1, :-1] / 255.0
        busy = e * (0.6 + sat)                                     # food = textured + saturated
        H, W = busy.shape
        mid = busy[:, int(W * 0.1):int(W * 0.9)]
        per[k] = [float(mid[int((y - 0.045) * H):int((y + 0.045) * H)].mean()) for y in cand]
    if not per:
        return None, {}
    norm = {k: np.array(v) / (np.mean(v) + 1e-6) for k, v in per.items()}
    prior = np.array([abs(y - 0.23) for y in cand]) * 1.2              # mẫu thật: trung vị caption y ≈ 0.24
    tot = np.mean(list(norm.values()), axis=0) + prior
    gi = int(np.argmin(tot))
    out = {}
    for k, v in norm.items():
        if v[gi] > 1.5 * v.min() + 0.25:                              # this shot is busy at the anchor: nearest quiet band
            near = [i for i in range(len(cand)) if abs(cand[i] - cand[gi]) <= 0.1]
            out[k] = cand[min(near, key=lambda i: v[i] + prior[i])]
    return cand[gi], out


def build_cards(plan, styles, tmpdir, total):
    preset = plan.get("style", "review_bold")
    cards = []
    # preset đặt phụ đề ở nửa dưới có chủ ý (trend phụ đề 1/4 dưới: genz_box, aesthetic_serif…) -> giữ nguyên
    low_caps = float(styles.get(preset, {}).get("caption", {}).get("y", 0.3)) > 0.5
    auto_layout = plan.get("layout", "auto") == "auto" and not str(preset).startswith("spa_") and not low_caps
    g_y, per_clip = quiet_anchors(plan) if auto_layout else (None, {})
    if g_y is not None:
        plan["_layout"] = {"caption_y": g_y, "moved": per_clip}
        print(f"  bố cục: caption đặt ở y={g_y} (khoảng trống phía trên món); "
              f"{len(per_clip)} cảnh bận ở độ cao đó -> dời nhẹ")
    texts = list(plan.get("texts", []))
    if plan.get("watermark"):
        texts.append({"role": "watermark", "text": plan["watermark"], "start": 0, "end": total, "anim": "none"})
    for k, t in enumerate(texts):
        if "meme" in t:
            continue  # video overlays are handled by the final pass
        start = tref(t.get("start", 0), plan["clips"])
        end = min(tref(t.get("end", start + 2.5), plan["clips"]), total)
        if end - start < 0.1:
            continue
        sp = t.get("style", preset)
        img, role, y_def, info = make_card(t, sp, styles)
        if g_y is not None and "block" not in t and role in CAPTION_ROLES and "y" not in t \
                and not (t.get("override") or {}).get("y"):
            ci = max([i for i, c_ in enumerate(plan["clips"]) if c_["_start"] <= start + 0.01] or [0])
            y_def = per_clip.get(ci, g_y)
        c = place_card(img, t, role, y_def, info, k, tmpdir, start, end)
        c["k"], c["sp"] = k, sp
        first_role = (t["block"][0].get("role") or t["block"][0]["row"][0]["role"]) if "block" in t else t.get("role")
        st0 = styles.get(sp, {}).get(first_role, {}) if first_role else {}
        c["idle"] = t.get("idle", st0.get("idle"))
        c["phase"] = (k * 0.37) % 1
        cards.append(c)
        if t.get("decor", st0.get("decor")) == "sparkles":
            cards += sparkle_decor(c, k, tmpdir)
    return cards


def sparkle_decor(c, k, tmpdir):
    """4 outline sparkles around a title that pop in and twinkle (Đi Ăn Thôi 'QUÁN NƯỚNG HÀN')"""
    from PIL import Image, ImageDraw, ImageFilter
    x0, y0, x1, y1 = c["box"]
    w, h = x1 - x0, y1 - y0
    spots = [(x0 - 0.045 * w, y0 + 0.45 * h, 74), (x0 + 0.03 * w, y0 + 0.02 * h, 46),
             (x1 + 0.035 * w, y0 + 0.62 * h, 64), (x1 - 0.02 * w, y0 + 0.08 * h, 40)]
    out = []
    for j, (sx, sy, s) in enumerate(spots):
        sx = min(max(sx, 40 + s / 2), W - 40 - s / 2)
        im = Image.new("RGBA", (s + 20, s + 20), (0, 0, 0, 0))
        dd = ImageDraw.Draw(im)
        cxx, cyy, R_, r_ = (s + 20) / 2, (s + 20) / 2, s * 0.48, s * 0.13
        pts = []
        for q in range(8):
            a = -math.pi / 2 + q * math.pi / 4
            rr = R_ if q % 2 == 0 else r_
            pts.append((cxx + rr * math.cos(a), cyy + rr * math.sin(a)))
        dd.polygon(pts, outline=(255, 255, 255, 255), width=max(2, s // 16))
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        sh.putalpha(im.split()[3].point(lambda v: int(v * 0.5)))
        sh = sh.filter(ImageFilter.GaussianBlur(3))
        fin = Image.new("RGBA", im.size, (0, 0, 0, 0))
        fin.alpha_composite(sh, (1, 2)); fin.alpha_composite(im)
        p = os.path.join(tmpdir, f"spark_{k:03d}_{j}.png")
        fin.save(p)
        out.append({"png": p, "start": c["start"] + 0.12 + 0.06 * j, "end": c["end"], "cx": sx, "cy": sy,
                    "w": fin.width, "h": fin.height, "box": (sx - s / 2, sy - s / 2, sx + s / 2, sy + s / 2),
                    "anim": "pop", "role": "decor", "image": True, "text": "", "idle": ["twinkle"],
                    "phase": 0.31 * j, "k": k, "sp": c["sp"], "item": {}})
    return out


def expand_typing(plan, cards, styles, tmpdir):
    """anim "type": the text appears letter by letter with a cursor (utcungdidau hook "Trời mưa|").
    Each step is a separate card rendered on the SAME canvas/crop as the full text, so letters never jump."""
    import math as _m
    out = []
    for c in cards:
        t = c.get("item") or {}
        mode = c.get("anim")
        if mode not in ("type", "words", "letters") or "block" in t or "image" in t or "text" not in t:
            out.append(c); continue
        toks = textcard.parse_runs(t["text"], "{")
        n = sum(1 for tk in toks if tk[0] in ("ch", "icon"))
        if mode == "words":
            # hiện từng từ (kiểu CapCut 'Have A Creative Week', 'I keep it moving'): mốc = cuối mỗi từ
            ks, ci = [], 0
            for i, tk in enumerate(toks):
                if tk[0] in ("ch", "icon"):
                    ci += 1
                    nxt = toks[i + 1] if i + 1 < len(toks) else ("br", None, False)
                    if nxt[0] == "br" or (nxt[0] == "ch" and nxt[1] == " "):
                        ks.append(ci)
            ks = [k for k in ks if k < n][:12]
            per = min(0.32, max(0.16, (c["end"] - c["start"]) * 0.5 / max(1, len(ks) + 1)))
            sched = [(k, per) for k in ks]
        else:
            steps = max(2, min(n, 16))
            typing = min(1.1 if mode == "type" else 0.8, (0.07 if mode == "type" else 0.05) * n, (c["end"] - c["start"]) * 0.5)
            sched = [(_m.ceil(s * n / steps), typing / steps) for s in range(1, steps)]
        full = textcard.render(t["text"], textcard.style_for(styles, c["sp"], t["role"], {**(t.get("override") or {}), **(c.get("fix") or {})}))
        crop = full.info.get("crop")
        t0 = c["start"]
        for s, (k, dt) in enumerate(sched, 1):
            fix = {**(c.get("fix") or {}), "_reveal": k, "_crop": crop}
            if mode != "type":
                fix["cursor"] = False
            img, role, y_def, info = make_card(t, c["sp"], styles, fix)
            p = os.path.join(tmpdir, f"txt_{c['k']:03d}_t{s:02d}.png")
            img.save(p)
            out.append({**c, "png": p, "start": t0, "end": t0 + dt, "anim": "none", "typing_step": True})
            t0 += dt
        out.append({**c, "start": t0, "anim": "pop" if mode == "letters" else "none", "typed_from": c["start"]})
    return out


def contrast_autofix(plan, cards, styles, tmpdir):
    """Look at the graded frame behind every light-coloured text. If the background is
    bright/busy there, re-render the text with a stronger shadow, and if still weak, with a
    soft dark pill behind it. Prints every fix (no silent changes)."""
    from PIL import Image, ImageStat
    cache = {}
    fixed = 0
    for c in cards:
        if c["image"] or c["role"] == "watermark" or c.get("has_bg") or c["item"].get("no_autofix"):
            continue
        col = (c.get("text_color") or "#FFFFFF").lstrip("#")
        tl = (0.299 * int(col[0:2], 16) + 0.587 * int(col[2:4], 16) + 0.114 * int(col[4:6], 16)) / 255
        if c["item"].get("block"):
            tl = 1.0  # blocks are light text in every preset
        if tl < 0.6:
            continue
        mt = round(c["start"] + min(0.5, (c["end"] - c["start"]) / 2), 1)
        if mt not in cache:
            try:
                cache[mt] = graded_frame(plan, mt, tmpdir)
            except (SystemExit, Exception):
                cache[mt] = None  # missing/broken source: lint reports it
        fr = cache[mt]
        if fr is None:
            continue
        x0, y0, x1, y1 = [int(v) for v in c["box"]]
        x0, y0, x1, y1 = max(0, x0 - 10), max(0, y0 - 10), min(W, x1 + 10), min(H, y1 + 10)
        if x1 - x0 < 4 or y1 - y0 < 4:
            continue
        reg = fr.crop((x0, y0, x1, y1)).convert("L")
        st = ImageStat.Stat(reg)
        mean = st.mean[0] / 255
        hist = reg.histogram()
        bright = sum(hist[200:]) / max(1, sum(hist))
        c["bg_luma"] = round(mean, 2)
        level = None
        if mean > 0.72 or bright > 0.35:
            level = "pill"
        elif mean > 0.58 or bright > 0.18:
            level = "shadow"
        if not level:
            continue
        fix = {"shadow": [0, 3, 16, 0.95, "#000000"]}
        if level == "pill":
            fix["bg"] = ["#000000", 0.34, 26, 22]
        img, role, y_def, info = make_card(c["item"], c["sp"], styles, fix)
        nc = place_card(img, c["item"], role, y_def, info, c["k"], tmpdir, c["start"], c["end"])
        nc.update({"k": c["k"], "sp": c["sp"], "bg_luma": c["bg_luma"], "autofix": level, "fix": fix})
        c.clear(); c.update(nc)
        fixed += 1
        print(f"  auto-fix chữ khó đọc (nền sáng {mean:.2f}) -> {'nền mờ' if level == 'pill' else 'bóng đậm'}: '{c['text'][:40]}'")
    return fixed


def check_collisions(cards):
    """warn when two texts are on screen at the same time and their boxes touch,
    and when a text leaves the TikTok safe area (right rail / bottom caption zone)."""
    vis = [c for c in cards if c["role"] != "watermark"]
    for i in range(len(vis)):
        a = vis[i]
        x0, x1 = a["cx"] - a["w"] / 2, a["cx"] + a["w"] / 2
        y0, y1 = a["cy"] - a["h"] / 2, a["cy"] + a["h"] / 2
        if y1 > 1450 or y0 < 200 or x0 < 60 or x1 > 1020 or (x1 > W * 0.88 and y1 > H * 0.48):
            print(f"  ! text '{a['text'][:30]}' leaves the safe zone (y {y0:.0f}-{y1:.0f}, x {x0:.0f}-{x1:.0f})")
        for b in vis[i + 1:]:
            if min(a["end"], b["end"]) - max(a["start"], b["start"]) <= 0.05:
                continue
            if {a["role"], b["role"]} == {"dish", "dish_desc"}:
                continue  # designed as a stacked pair (dish name + description)
            if abs(a["cx"] - b["cx"]) * 2 < (a["w"] + b["w"]) * 0.9 and abs(a["cy"] - b["cy"]) * 2 < (a["h"] + b["h"]) * 0.8:
                print(f"  ! texts overlap {max(a['start'], b['start']):.2f}-{min(a['end'], b['end']):.2f}s: "
                      f"'{a['text'][:25]}' / '{b['text'][:25]}'  -> change start/end or y")


def overlay_graph(cards, first_input):
    parts, last = [], "[base]"
    for n, c in enumerate(cards):
        i = first_input + n
        d = c["end"] - c["start"]
        chain = f"[{i}:v]format=rgba"
        an = c["anim"]
        if an == "wipe":      # quét lộ chữ trái -> phải (CapCut "Wipe")
            chain += ",geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='if(lt(X,W*min(1,T/0.38)),alpha(X,Y),0)'"
        if an == "flicker":   # nhấp nháy như đèn neon bật
            chain += ",geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='alpha(X,Y)*if(lt(T,0.42),lt(mod(T*1000,140),70)+0.15,1)'"
        if an == "spin_in":   # xoay vào -20° -> 0
            chain += (",pad=iw*1.3:ih*1.6:(ow-iw)/2:(oh-ih)/2:color=black@0,"
                      "rotate=a='-0.35*pow(max(0,1-t/0.32),2)':c=none")
        # idle motion = small continuous movement that keeps the eye on the text (Đi Ăn Thôi style)
        idle = c.get("idle") or []
        idle = [idle] if isinstance(idle, str) else list(idle)
        ph = float(c.get("phase", 0.0))
        if "wiggle" in idle:  # tiny rocking +-1.7 deg (rotate before any per-frame scale)
            chain += (f",pad=iw+40:ih+40:20:20:color=black@0,rotate=a='0.03*sin(2*PI*(t+{c['start']:.3f}+{ph})/1.8)'"
                      f":c=none")
        if "swing" in idle:  # pendulum +-5 deg, like a hanging sign ("Hẹn hò người iu" - @toiladansaigon)
            chain += (f",pad=iw*1.25:ih*1.6:(ow-iw)/2:(oh-ih)/2:color=black@0,rotate=a='0.09*sin(2*PI*(t+{c['start']:.3f}+{ph})/1.4)'"
                      f":c=none")
        factors = []
        if c["anim"] == "pop":
            p = "min(1,t/0.24)"
            factors.append(f"(0.55+0.45*(1+2.70158*pow({p}-1,3)+1.70158*pow({p}-1,2)))")
        if c["anim"] == "stamp":     # đóng dấu: từ 190% đập xuống 100% (hơi nảy)
            p = "min(1,t/0.2)"
            factors.append(f"(1+0.9*pow(1-{p},3)-0.06*sin(PI*{p})*lt(t,0.2))")
        if c["anim"] in ("zoom_in", "spin_in"):   # phóng to từ 20 %
            p = "min(1,t/0.3)"
            factors.append(f"(0.2+0.8*(1-pow(1-{p},3)))")
        if "pulse" in idle:   # nhịp tim: phồng 6 % mỗi 0,8 s (giá, sale, deal)
            factors.append(f"(1+0.06*pow(max(0,sin(2*PI*(t+{c['start']:.3f})/0.8)),8))")
        if "breathe" in idle:  # 'breathing' +-2.8 %
            factors.append(f"(1+0.028*sin(2*PI*(t+{c['start']:.3f}+{ph})/2.2))")
        if "twinkle" in idle:  # sparkles: shrink/grow like a blinking star
            factors.append(f"(0.62+0.45*abs(sin(PI*(t+{ph})/1.25)))")
        if factors:
            chain += f",scale=w='trunc(iw*{'*'.join(factors)}/2)*2':h=-2:eval=frame"
        if c["anim"] in ("pop", "stamp", "zoom_in", "spin_in", "bounce", "shake"):
            chain += ",fade=in:st=0:d=0.06:alpha=1"
        elif c["anim"] in ("slide_left", "slide_right"):
            chain += ",fade=in:st=0:d=0.12:alpha=1"
        elif c["anim"] in ("fade", "slide", "rise"):
            chain += ",fade=in:st=0:d=0.18:alpha=1"
        if c["anim"] != "none" and d > 0.5:
            chain += f",fade=out:st={d-0.14:.3f}:d=0.14:alpha=1"
        chain += f",setpts=PTS-STARTPTS+{c['start']:.3f}/TB[t{n}]"
        parts.append(chain)
        ys = f"{c['cy']:.1f}-h/2"
        xs = f"{c['cx']:.1f}-w/2"
        T0 = f"(t-{c['start']:.3f})"
        if c["anim"] == "bounce":   # rơi từ trên xuống, nảy 2 lần
            ys += f"-150*pow(max(0,1-{T0}/0.6),2)*abs(cos(2.5*PI*min(1,{T0}/0.6)))"
        if c["anim"] == "rise":
            ys += f"+70*pow(max(0,1-{T0}/0.32),3)"
        if c["anim"] == "slide_left":   # trượt vào từ phải
            xs += f"+380*pow(max(0,1-{T0}/0.3),3)"
        if c["anim"] == "slide_right":  # trượt vào từ trái
            xs += f"-380*pow(max(0,1-{T0}/0.3),3)"
        if c["anim"] == "shake":    # rung mạnh rồi tắt dần (câu sốc, giá rẻ)
            xs += f"+14*sin({T0}*90)*max(0,1-{T0}/0.45)"
        if "jiggle" in idle:        # rung nhẹ liên tục kiểu sticker
            xs += "+2.5*sin(t*31)"
            ys += "+2*sin(t*23)"
        if c["anim"] == "slide":
            ys += f"+46*pow(max(0,1-(t-{c['start']:.3f})/0.28),2)"
        if "float" in idle:  # gentle up/down drift, same phase for every typing step -> no jumps
            ys += f"+7*sin(2*PI*t/2.4+{ph * 6.283:.3f})"
        out = f"[o{n}]"
        parts.append(f"{last}[t{n}]overlay=x='{xs}':y='{ys}':eval=frame:eof_action=pass:"
                     f"enable='between(t,{c['start']:.3f},{c['end']:.3f})'{out}")
        last = out
    return parts, last


# ---------------------------------------------------------------- sfx
CHEAP_WORDS = ("bình dân", "rẻ", "hạt dẻ", "xu ", "xu\n", "k/", "chỉ còn")


def auto_sfx(plan, cards):
    """Sound-design layer.
    "cyhub" (default, the house rule): whoosh + boom on the title, soft pop on each caption,
        swish on section changes (clips with "section": true), pop/boing on notes, labels and
        stickers, kaching on cheap-price lines, ding on the end card.
    "light": only title whoosh, dish pop, end ding.   false: none."""
    mode = plan.get("auto_sfx", "cyhub")
    if not mode:
        return []
    ev = []
    title_done = False
    for c in cards:
        r, st = c["role"], c["start"]
        if r in ("title", "kicker") and st < 1 and not title_done and not plan.get("intro_sfx"):
            ev += [{"name": "whoosh", "at": max(0, st - 0.08), "gain_db": -11},
                   {"name": "boom", "at": st + 0.12, "gain_db": -15}]
            title_done = True
        elif r == "end_title":
            ev.append({"name": "ding", "at": st, "gain_db": -13, "_prio": 3})
        elif r == "watermark":
            continue
        elif r == "decor":
            if c["png"].endswith("_0.png"):
                ev.append({"name": "sparkle", "at": st, "gain_db": -16})
            continue
        elif c.get("typing_step"):
            if mode == "cyhub":
                ev.append({"name": "tick", "at": st, "gain_db": -20})
            continue
        elif c.get("typed_from") is not None:
            continue
        elif mode == "cyhub":
            low = c["text"].lower()
            if any(w in low for w in CHEAP_WORDS):
                ev.append({"name": "kaching", "at": st, "gain_db": -12})
            elif r in ("note", "label", "bubble") or c.get("image"):
                ev.append({"name": "boing" if r == "label" else "pop", "at": st, "gain_db": -13})
            elif r in ("caption", "dish", "dish_desc") and any(o is not c and o["text"] == c["text"] and abs(o["end"] - st) < 0.1 for o in cards):
                continue  # same caption continued on the next shot: no second pop
            elif r in ("caption", "dish", "dish_desc"):
                if r == "dish_desc" and any(abs(o["start"] - st) < 0.05 and o["role"] == "dish" for o in cards):
                    continue
                ev.append({"name": "pop", "at": st, "gain_db": -16})
        elif r == "dish":
            ev.append({"name": "pop", "at": st, "gain_db": -13})
    for c in plan["clips"]:
        if c.get("section") and c["_start"] > 0.5 and mode == "cyhub":
            ev.append({"name": "swoosh_s", "at": max(0, c["_start"] - 0.1), "gain_db": -14})
        if c.get("fx") == "flash":
            ev.append({"name": "whoosh", "at": max(0, c["_start"] - 0.12), "gain_db": -13})
        if c.get("move") == "punch":
            ev.append({"name": "boom", "at": c["_start"], "gain_db": -16})
        mfx = c.get("meme_fx")
        if mfx == "freeze_zoom":
            ev.append({"name": "record_scratch", "at": c["_start"] + c["_dur"] * 0.45 - 0.05, "gain_db": -9})
        elif mfx == "dramatic_zoom":
            ev.append({"name": "vine_boom", "at": c["_start"], "gain_db": -8})
        elif mfx == "shake":
            ev.append({"name": "boom", "at": c["_start"], "gain_db": -12})
        elif mfx == "bw":
            ev.append({"name": "sad_trombone", "at": c["_start"], "gain_db": -12})
    return ev


def sfx_path(name):
    """bundled real SFX -> team SFX library -> synthesised kit (see sfx_lib.py)"""
    import sfx_lib
    return sfx_lib.resolve(name)


def sfx_gain(name, default=-10):
    import sfx_lib
    it = sfx_lib.sfx_info(name)
    return it.get("gain_db", default) if it else default


def food_and_intro_sfx(plan):
    """intro trend sound at 0 s (+ pop at the first cut after it) and per-clip food ASMR SFX"""
    ev = []
    intro = plan.get("intro_sfx")
    if intro:
        ev.append({"name": intro, "at": 0.0, "gain_db": plan.get("intro_gain_db", sfx_gain(intro, -6))})
        if intro == "intro_trend" and plan.get("intro_pop", True):
            cuts = [c["_start"] for c in plan["clips"] if c["_start"] >= 2.4]
            if cuts:
                ev.append({"name": "intro_pop", "at": max(0, min(cuts) - 0.05), "gain_db": sfx_gain("intro_pop", -8)})
    for c in plan["clips"]:
        fs = c.get("food_sfx")
        if not fs:
            continue
        for k, name in enumerate(fs if isinstance(fs, list) else [fs]):
            off = c.get("food_sfx_at", 0.05)
            off = off[k] if isinstance(off, list) else off + k * 0.4
            ev.append({"name": name, "at": c["_start"] + off, "gain_db": c.get("food_sfx_gain_db", sfx_gain(name, -6))})
    return ev


# ---------------------------------------------------------------- pro SFX pass
MEME_SFX = {"vine_boom", "record_scratch", "sad_trombone", "bonk", "airhorn", "dun_dun_dun", "slide_down", "slide_up",
            "crickets", "drumroll", "tada"}
UI_SFX = {"pop", "boing", "tick", "ding", "kaching", "sparkle", "click", "cute_pop", "boing_cute", "ting", "bell_cute"}
CUTE_PRESETS = {"cute_hand", "C_cute_arc", "pastel_pop", "sparkle_float", "I_doodle", "D_vibe_hand"}
CUTE_MAP = {"pop": "cute_pop", "boing": "boing_cute", "ding": "bell_cute", "sparkle": "twinkle", "whoosh": "pew_tiny",
            "swoosh_s": "bubble_trail", "boom": "heart_pop", "kaching": "bell_cute", "tick": "ting"}


def auto_food_foley(plan, cards):
    """chọn foley theo chữ đang hiện trên clip + tên file/tags của clip (make_foley.FOLEY keywords).
    Kiểu dân chuyên: chỉ cảnh có động tác thật (rót, rưới, bẻ, xèo, sôi), không quá 1 âm / 2 clip."""
    mode = plan.get("auto_food_sfx", "auto")
    if not mode or str(plan.get("style", "")).startswith("spa_"):
        return []
    import make_foley
    rules = [(n, re.compile(r"(?<!\w)(" + kw + r")(?!\w)", re.I)) for n, (_f, _c, _g, _u, kw) in make_foley.FOLEY.items() if kw]
    ev, last_k, count = [], -9, {}
    skip_roles = {"watermark", "kicker", "title", "subtitle", "end_title", "end_line", "decor"}
    for k, c in enumerate(plan["clips"]):
        if k == 0 or c.get("food_sfx") or c.get("meme") or c.get("food_sfx") is False or k - last_k < 2:
            continue
        a0, a1 = c["_start"] + 0.15, c["_start"] + c["_dur"] - 0.15
        on = " ".join(x["text"] for x in cards if x["role"] not in skip_roles and x["start"] < a1 and x["end"] > a0)
        hint = " ".join(str(c.get(f, "")) for f in ("tags", "action")) + " " + os.path.basename(c.get("src", "")).replace("_", " ")
        for n, rx in sorted(rules, key=lambda r: count.get(r[0], 0)):   # prefer a sound not used yet
            if count.get(n, 0) >= 2:
                continue
            if rx.search(hint) or rx.search(on):
                count[n] = count.get(n, 0) + 1
                ev.append({"name": n, "at": c["_start"] + float(c.get("food_sfx_at", 0.12)), "_prio": 3, "_auto": True})
                last_k = k
                break
    return ev


def pro_sfx(plan, events):
    """lớp SFX kiểu edit chuyên nghiệp (đo từ 14 video mẫu + quy tắc dựng):
    - tầng ưu tiên: lệnh sfx trong plan (4) > meme / foley món / hook (3) > chuyển đoạn (2) > âm UI pop/ting (1)
    - mật độ: âm UI cách nhau >= 2.2 s, mọi âm cách nhau >= 0.35 s, trung bình <= 1 âm / 1.4 s
    - meme: 4 s quanh âm meme không có âm UI (để meme 'đắt'), 2 âm meme cách nhau >= 6 s
    - preset cute -> bộ âm cute; mỗi lần dùng xoay biến thể (~2, ~3) + lệch cao độ ±4% cho tự nhiên"""
    if plan.get("sfx_style", "pro") != "pro":
        return events
    import random
    import sfx_lib
    rng = random.Random(str(plan.get("_variant") or plan.get("output", "")))
    cute = plan.get("sfx_theme") == "cute" or (plan.get("sfx_theme") is None and plan.get("style") in CUTE_PRESETS)
    out = []
    for e in events:
        e = dict(e)
        n = e.get("name")
        if "_prio" not in e:
            e["_prio"] = 4 if e.get("_explicit") else (3 if (n in MEME_SFX or e["at"] < 1.0 or n not in UI_SFX | {"swoosh_s", "whoosh", "boom"})
                                                      else (2 if n in ("swoosh_s", "whoosh", "boom", "ding") else 1))
        e.setdefault("at", 0.0)
        if cute and n in CUTE_MAP and not e.get("_explicit"):
            e["name"] = CUTE_MAP[n]
        out.append(e)
    out.sort(key=lambda e: (-e["_prio"], e["at"]))
    kept = []
    # meme video clips carry their own sound: keep UI sounds and other memes away from them
    memes = [c["_start"] for c in plan.get("clips", []) if c.get("meme")]
    total = plan.get("_total", 60)
    for e in out:
        at, pr = e["at"], e["_prio"]
        if pr < 4:
            if at >= 1.0 and any(abs(at - k["at"]) < 0.35 for k in kept):   # hook combo (whoosh + boom) is allowed
                continue
            if any(k.get("name") == e.get("name") and abs(at - k["at"]) < 0.6 for k in kept):
                continue
            if e.get("name") in MEME_SFX:
                if any(abs(at - m) < 6 for m in memes):
                    continue
                memes.append(at)
            if pr == 1 and (any(abs(at - k["at"]) < float(plan.get("_ui_gap", 2.2)) for k in kept if k["_prio"] == 1) or any(abs(at - m) < 4 for m in memes)):
                continue
            if pr <= 2 and len(kept) >= max(4, total / 1.4):
                continue
        kept.append(e)
    used = {}
    for e in kept:
        base = e.get("name")
        if not base or e.get("src"):
            continue
        k = used.get(base, 0); used[base] = k + 1
        v = f"{base}~{k % 3 + 1}" if k % 3 else base
        if sfx_lib.sfx_info(v):
            e["name"] = v
        if not e.get("_explicit"):
            e["_rate"] = round(rng.uniform(0.96, 1.04), 3)
    return sorted(kept, key=lambda e: e["at"])


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("--preview", action="store_true", help="write still frames of each text moment, no video")
    ap.add_argument("--only-segments", action="store_true")
    ap.add_argument("--keep-temp", action="store_true")
    ap.add_argument("--draft", action="store_true", help="fast low-quality render for checking timing")
    ap.add_argument("--force", action="store_true", help="render even if the lint gate FAILs (only when the user accepts it)")
    ap.add_argument("--lint-only", action="store_true", help="run the pre-render checks and stop")
    ap.add_argument("--no-autofix", action="store_true", help="do not auto-fix low-contrast text")
    ap.add_argument("--no-music", action="store_true",
                    help="cut to the music's beat but leave the music out (add the trending sound inside the TikTok app)")
    a = ap.parse_args()

    plan_dir = os.path.dirname(os.path.abspath(a.plan))
    with open(a.plan, encoding="utf-8") as f:
        plan = json.load(f)
    os.chdir(plan_dir)  # relative paths in plan are relative to the plan file
    styles = textcard.load_styles(plan.get("styles_file"))
    out = plan.get("output", "out.mp4")
    if os.path.dirname(out):
        os.makedirs(os.path.dirname(out), exist_ok=True)
    if a.no_music:
        out = os.path.splitext(out)[0] + "_nomusic.mp4"
    music = plan.get("music")
    grid = beat_grid(music, 240) if music and (plan.get("beat_sync") or any("beats" in c for c in plan["clips"])) else []
    import emotion
    emotion.apply(plan)
    _ANIM_STATE["mix"] = plan.get("anim_mix", True)
    _ANIM_STATE["seed"] = str(plan.get("_variant") or plan.get("variant") or plan.get("output", ""))   # khoảnh khắc chính, nhịp lặng, mạch cảm xúc (không đổi thời lượng clip)
    total = schedule(plan, grid)
    if plan.get("max_duration"):
        total = min(total, plan["max_duration"])
    print(f"timeline {total:.2f}s, {len(plan['clips'])} clips, median shot "
          f"{sorted(c['_dur'] for c in plan['clips'])[len(plan['clips'])//2]:.2f}s")

    tmpdir = tempfile.mkdtemp(prefix="tfe_", dir=plan_dir)
    try:
        import lint, remix
        base_styles = styles
        seed0 = remix.seed_for(plan)
        # house rule: every video looks different from the template -> try remixed looks, keep the first that lints clean
        tries = ([seed0 + k * 7919 for k in range(5)] if seed0 is not None else []) + [None]
        mw = []
        for t in plan.get("texts", []):
            if "meme" in t:
                mi = meme_info(t["meme"]) or {}
                ms = tref(t.get("start", 0), plan["clips"])
                me = tref(t["end"], plan["clips"]) if "end" in t else ms + float(t.get("dur", mi.get("dur", 1.5)))
                if t.get("mode", "greenscreen" if mi.get("green") else "pip") == "greenscreen":
                    off = (t.get("y", 0.5) - 0.5) * H
                    mw.append((ms, me, 0.32 * H + off, 0.46 * H + off, t["meme"]))
                else:
                    sc = float(t.get("scale", 0.42)); cy = t.get("y", 0.6) * H
                    mw.append((ms, me, cy - sc * H / 2, cy + sc * H / 2, t["meme"]))
        plan["_meme_windows"] = mw
        for seed in tries:
            styles, notes = remix.remix(base_styles, plan.get("style", "review_bold"), seed)
            cards = build_cards(plan, styles, tmpdir, total)
            if not a.no_autofix and plan.get("autofix", True):
                contrast_autofix(plan, cards, styles, tmpdir)
            fails, warns = lint.lint(plan, styles, cards)
            layout_keys = ("chữ đè", "ra ngoài vùng", "dòng", "meme '", "lỗi phông", "lỗi font", "lệch")
            if seed is None or not any(any(k in f for k in layout_keys) for f in fails):
                break  # no layout error (content errors are not caused by the remix)
            lf = next(f for f in fails if any(k in f for k in layout_keys))
            print(f"  biến thể #{seed} làm lỗi bố cục ({lf[:60]}...) -> thử biến thể khác")
        plan["_variant"] = {"seed": seed, "notes": notes}
        if seed is None:
            print("  biến thể: preset gốc" + (" ('variant': false)" if seed0 is None else " (các biến thể đều lỗi bố cục)"))
        else:
            print(f"  biến thể #{seed}: " + "; ".join(notes))
        lint.report(fails, warns, "LINT (trước khi render)")
        if a.lint_only:
            raise SystemExit(1 if fails else 0)
        cards = expand_typing(plan, cards, styles, tmpdir)
        if fails and not a.force:
            if a.preview:
                print("  (preview vẫn xuất để xem lỗi)")
                preview(plan, cards, out, tmpdir)
            raise SystemExit("DỪNG: sửa các lỗi [FAIL] trong plan rồi chạy lại (hoặc --force nếu sếp chấp nhận).")
        if a.preview:
            preview(plan, cards, out, tmpdir)
            return
        segs = []
        for i, c in enumerate(plan["clips"]):
            print(f"  seg {i:02d} {c['_start']:6.2f}s +{c['_dur']:.2f}s  {c.get('layout') or ('meme:' + c['meme'] if c.get('meme') else os.path.basename(c['src']))}", flush=True)
            segs.append(make_segment(c, i, plan, tmpdir, crf=26 if a.draft else 16))
        lst = os.path.join(tmpdir, "list.txt")
        with open(lst, "w", encoding="utf-8") as f:
            for s in segs:
                f.write(f"file '{os.path.basename(s)}'\n")
        base = os.path.join(tmpdir, "base.mov")
        run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", base])
        if a.only_segments:
            a.keep_temp = True
            print("segments in", tmpdir); return

        # ------------- final pass: overlays + audio mix
        cmd = ["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", base]
        import karaoke
        kcard, _ = karaoke.build_track(plan, tmpdir, total, run)
        if kcard:
            cards.append(kcard)
        for c in cards:
            if c.get("video"):
                cmd += ["-i", c["png"]]
            else:
                cmd += ["-loop", "1", "-framerate", str(FPS), "-t", f"{c['end']-c['start']+0.05:.3f}", "-i", c["png"]]
        nin = 1 + len(cards)
        fc = ["[0:v]null[base0]"]
        last = "[base0]"
        meme_audio = []
        for mk, t in enumerate(x for x in plan.get("texts", []) if "meme" in x):
            mi = meme_info(t["meme"])
            st_ = tref(t.get("start", 0), plan["clips"])
            md = float(t.get("dur", mi.get("dur", 1.5)))
            en_ = min(total, tref(t["end"], plan["clips"]) if "end" in t else st_ + md)
            cmd += ["-t", f"{en_-st_+0.05:.3f}", "-i", mi["file"]]
            ii = nin; nin += 1
            mode = t.get("mode", "greenscreen" if mi.get("green") else "pip")
            ch = f"[{ii}:v]setpts=PTS-STARTPTS,fps={FPS},format=rgba"
            if mi.get("green"):
                ch += ",colorkey=0x00FF00:0.32:0.08"
            if mode == "pip":
                sc = float(t.get("scale", 0.42))
                ch += f",scale={int(W*sc)}:-2,pad=iw+12:ih+12:6:6:white@1"
                x_, y_ = t.get("x", 0.72), t.get("y", 0.6)
                pos = f"x='{x_*W:.0f}-w/2':y='{y_*H:.0f}-h/2'"
            else:
                sc = float(t.get("scale", 1.0))
                ch += f",scale={int(W*sc)}:{int(H*sc)}:force_original_aspect_ratio=decrease"
                pos = f"x='{t.get('x', 0.5)*W:.0f}-w/2':y='{t.get('y', 0.5)*H:.0f}-h/2'"
            fc.append(ch + f",setpts=PTS+{st_:.3f}/TB[mm{mk}]")
            fc.append(f"{last}[mm{mk}]overlay={pos}:eof_action=pass:enable='between(t,{st_:.3f},{en_:.3f})'[mo{mk}]")
            last = f"[mo{mk}]"
            if probe(mi["file"])["has_audio"] and not t.get("mute"):
                ms = int(st_ * 1000)
                fc.append(f"[{ii}:a]aresample=48000,aformat=channel_layouts=stereo,volume={db(t.get('audio_db', -2))},"
                          f"atrim=duration={en_-st_:.3f},adelay={ms}|{ms}[ma{mk}]")
                meme_audio.append(f"[ma{mk}]")
        fc.append(f"{last}null[base]")
        vparts, vlast = overlay_graph(cards, 1)
        fc += vparts
        fc.append(f"{vlast}trim=duration={total:.3f},setpts=PTS-STARTPTS[vout]")

        mix = []
        has_music = bool(music and music.get("src")) and music.get("mix", True) and not a.no_music
        clip_gain = plan.get("clip_audio_db", -16 if has_music else 0)
        if a.no_music:
            clip_gain = plan.get("clip_audio_db_nomusic", -6)
        fc.append(f"[0:a]volume={db(clip_gain)}[nat]"); mix.append("[nat]")
        mix += meme_audio
        vo = plan.get("voiceover")
        if has_music:
            cmd += ["-ss", str(music.get("start", 0)), "-i", music["src"]]
            mi = nin; nin += 1
            fo = float(music.get("fade_out", 1.2))
            fc.append(f"[{mi}:a]aresample=48000,aformat=channel_layouts=stereo,volume={db(music.get('gain_db', -3))},"
                      f"atrim=duration={total:.3f},afade=t=in:d=0.05,afade=t=out:st={max(0,total-fo):.3f}:d={fo}[mus]")
        if vo and vo.get("src"):
            cmd += ["-i", vo["src"]]
            vi = nin; nin += 1
            fc.append(f"[{vi}:a]aresample=48000,aformat=channel_layouts=stereo,"
                      f"adelay={int(float(vo.get('at',0))*1000)}|{int(float(vo.get('at',0))*1000)},"
                      f"highpass=f=80,acompressor=threshold=0.08:ratio=3:attack=5:release=120,"
                      f"volume={db(vo.get('gain_db', 0))},apad,atrim=duration={total:.3f},asplit=2[vo][vosc]")
            if has_music:
                fc.append(f"[mus][vosc]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=350:makeup=1[musd]")
                mix.append("[musd]")
            else:
                fc.append("[vosc]anullsink")
            mix.append("[vo]")
        elif has_music:
            mix.append("[mus]")
        plan["_total"] = total
        events = pro_sfx(plan, auto_sfx(plan, cards) + food_and_intro_sfx(plan) + auto_food_foley(plan, cards)
                         + [dict(e, _explicit=True) for e in plan.get("sfx", [])])
        events = emotion.quiet_sfx(plan, events)
        plan["_sfx_events"] = [{k: e.get(k) for k in ("name", "src", "at", "gain_db", "_rate")} for e in events]
        for k, e in enumerate(events):
            p = sfx_path(e.get("src") or e["name"])
            if not p:
                continue
            at = tref(e["at"], plan["clips"])
            cmd += ["-i", p]
            si = nin; nin += 1
            ms = max(0, int(at * 1000))
            g = e.get("gain_db", sfx_gain(e.get("src") or e["name"], -10))
            rt = e.get("_rate")
            pitch = f"asetrate={int(48000 * rt)},aresample=48000," if rt and abs(rt - 1) > 0.004 else ""
            fc.append(f"[{si}:a]aresample=48000,{pitch}aformat=channel_layouts=stereo,volume={db(g)},"
                      f"adelay={ms}|{ms}[sx{k}]")
            mix.append(f"[sx{k}]")
        fc.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:dropout_transition=0,"
                  f"atrim=duration={total:.3f},loudnorm=I=-14:TP=-1.5:LRA=11,"
                  f"aresample=192000,alimiter=limit=0.7:level=0:attack=1:release=40,aresample=48000,afade=t=in:st=0:d=0.03[aout]")
        script = os.path.join(tmpdir, "graph.txt")
        with open(script, "w", encoding="utf-8") as f:
            f.write(";\n".join(fc))
        cmd += ["-filter_complex_script", script, "-map", "[vout]", "-map", "[aout]",
                "-c:v", "libx264", "-preset", "veryfast" if a.draft else "slow", "-crf", "26" if a.draft else "15",
                "-profile:v", "high", "-level", "4.2", "-pix_fmt", "yuv420p", "-r", str(FPS),
                "-maxrate", "18M", "-bufsize", "36M", "-g", str(FPS * 2),
                "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
                "-t", f"{total:.3f}", out + ".part.mp4"]
        print("  final mix ...", flush=True)
        run(cmd)
        master = os.path.splitext(out)[0] + "_master.mp4"
        os.replace(out + ".part.mp4", master)
        if a.draft:
            os.replace(master, out)
        else:  # house rule: render CRF 15 (master), deliver CRF 21 veryfast; never compress further
            run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", master, "-c:v", "libx264", "-preset", "veryfast",
                 "-crf", "21", "-profile:v", "high", "-pix_fmt", "yuv420p", "-color_primaries", "bt709",
                 "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "copy", "-movflags", "+faststart", out + ".part.mp4"])
            os.replace(out + ".part.mp4", out)
        write_manifest(plan, cards, total, out)
        print("done ->", os.path.abspath(out), "" if a.draft else f"(master: {os.path.basename(master)})")
        if not a.draft:
            import qc
            ok = qc.run_qc(out)
            if not ok:
                bad = os.path.splitext(out)[0] + "_QC_FAILED.mp4"
                os.replace(out, bad)
                os.replace(out + ".manifest.json", bad + ".manifest.json")
                raise SystemExit(f"QC FAIL -> đã đổi tên thành {os.path.basename(bad)}. KHÔNG gửi file này; sửa rồi render lại.")
    finally:
        if not a.keep_temp:
            shutil.rmtree(tmpdir, ignore_errors=True)


def write_manifest(plan, cards, total, out):
    man = {"duration": total, "style": plan.get("style"), "grade": plan.get("grade"),
           "emotion": (plan.get("emotion") or {}).get("arc") if isinstance(plan.get("emotion"), dict) else None,
           "cuts": [c["_start"] for c in plan["clips"]],
           "clips": [{k: c.get(k) for k in ("src", "in", "speed", "focus", "_start", "_dur", "layout", "meme", "meme_fx", "_stab")}
                     for c in plan["clips"]],
           "grade_ok_none": plan.get("grade_ok_none", False),
           "variant": plan.get("_variant"), "voice": plan.get("voice", "reviewer"), "sfx": plan.get("_sfx_events"),
           "texts": [{**{k: c.get(k) for k in ("start", "end", "cx", "cy", "w", "h", "role", "text", "anim", "box", "autofix", "tilted")}}
                     for c in cards]}
    with open(out + ".manifest.json", "w", encoding="utf-8") as f:
        json.dump(man, f, ensure_ascii=False, indent=1)


def graded_frame(plan, mt, tmpdir):
    """the graded 1080x1920 frame (no text) that will be on screen at timeline time mt"""
    from PIL import Image
    clip = next((c for c in plan["clips"] if c["_start"] <= mt < c["_start"] + c["_dur"]), plan["clips"][-1])
    if clip.get("layout"):
        first = clip["srcs"][0]
        clip = dict(clip, **(first if isinstance(first, dict) else {"src": first}))
    if clip.get("meme"):
        clip = dict(clip, src=meme_path(clip["meme"]))
    info = probe(clip["src"])
    st = float(clip.get("in", 0)) + (mt - clip["_start"]) * float(clip.get("speed", 1))
    st = min(st, max(0, info["dur"] - 0.05)) if info["dur"] else st
    gname = clip.get("grade") or plan.get("grade", "appetite_warm")
    grade = GRADES.get(gname, gname)
    focus = clip.get("focus", [0.5, 0.5])
    vf = ([HDR_TONEMAP] if info.get("hdr") else []) + [
        f"scale={W}:{H}:force_original_aspect_ratio=increase", f"crop={W}:{H}:(iw-{W})*{focus[0]}:(ih-{H})*{focus[1]}", grade]
    fr = os.path.join(tmpdir, f"gf_{mt:07.2f}.png")
    cmd = ["ffmpeg", "-nostdin", "-y", "-v", "error"] + ([] if info["is_image"] else ["-ss", f"{max(0, st):.3f}"]) + \
          ["-i", clip["src"], "-frames:v", "1", "-vf", ",".join(vf), fr]
    run(cmd)
    return Image.open(fr).convert("RGB")


def preview(plan, cards, out, tmpdir):
    """one still per text moment, graded + all texts at that moment -> <out>_preview/"""
    from PIL import Image
    pdir = os.path.splitext(out)[0] + "_preview"
    os.makedirs(pdir, exist_ok=True)
    moments = sorted({round(c["start"] + min(0.6, (c["end"] - c["start"]) / 2), 2) for c in cards if c["role"] != "watermark"})
    for mt in moments:
        im = graded_frame(plan, mt, tmpdir).convert("RGBA")
        for c in cards:
            if c["start"] <= mt <= c["end"]:
                card = Image.open(c["png"])
                im.alpha_composite(card, (int(c["cx"] - c["w"] / 2), int(c["cy"] - c["h"] / 2)))
        p = os.path.join(pdir, f"t{mt:06.2f}.jpg")
        im.convert("RGB").save(p, quality=90)
    print("preview stills ->", pdir)


if __name__ == "__main__":
    main()
