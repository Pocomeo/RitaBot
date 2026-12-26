#!/usr/bin/env python3
"""SFX library: real trending sound effects (bundled) + the team's own collection.

Lookup order used by render.py for any SFX name:
  1. a file path given directly
  2. bundled real SFX     assets/sfx/<name>.wav       (catalog: assets/sfx/catalog.json)
  3. team library         ~/CyHub-SFX/<name>.wav      (env TFE_SFX_LIB; catalog library.json)
  4. synthesised kit      make_sfx.py (whoosh, pop, ding, vine_boom, ...)

  python sfx_lib.py list [--cat an]                 every SFX with category, length, gợi ý dùng, gain
  python sfx_lib.py search "nhai"
  python sfx_lib.py split video.mp4 --out cuts/     cắt 1 video tổng hợp SFX thành từng âm (tách theo khoảng lặng)
                                                    + waveform sheet để nghe/xem rồi chọn
  python sfx_lib.py add cuts/seg_03.wav --name crunch_chips --cat an --use "cắn snack" --gain -6
  python sfx_lib.py add video.mp4 --start 3.86 --end 4.20 --name bite_x --cat an
  python sfx_lib.py preview out.wav                 ghép tất cả SFX thành 1 file để nghe thử
"""
import argparse, json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
BUNDLED = os.path.join(SKILL, "assets", "sfx")
USER_LIB = os.environ.get("TFE_SFX_LIB", os.path.expanduser("~/CyHub-SFX"))
SYNTH = os.path.expanduser("~/.cache/tiktok-food-review-edit/sfx")


def _load(path):
    try:
        return json.load(open(path, encoding="utf-8"))
    except Exception:
        return []


def catalog():
    items = {}
    try:
        sys.path.insert(0, HERE)
        from make_sfx import KIT
        for k in KIT:
            items[k] = {"name": k, "cat": "tổng hợp", "source": "synth", "file": os.path.join(SYNTH, k + ".wav"), "gain_db": -12}
    except Exception:
        pass
    try:
        from make_foley import FOLEY, variant_names
        for k, (_fn, cat, g, use, kw) in FOLEY.items():
            for vn in variant_names(k):
                items[vn] = {"name": vn, "cat": cat, "source": "foley", "file": os.path.join(SYNTH, vn + ".wav"),
                             "gain_db": g, "use": use if vn == k else f"biến thể của {k}", "tags": kw}
    except Exception:
        pass
    for m in _load(os.path.join(BUNDLED, "catalog.json")):
        m["file"] = os.path.join(BUNDLED, m["name"] + ".wav"); m["source"] = "bundled"; items[m["name"]] = m
    for m in _load(os.path.join(USER_LIB, "library.json")):
        m["file"] = os.path.join(USER_LIB, m["name"] + ".wav"); m["source"] = "team"; items[m["name"]] = m
    return items


def sfx_info(name):
    return catalog().get(name)


def resolve(name):
    """path of the SFX file (synthesises the kit on first use), or None"""
    if os.path.exists(name):
        return name
    it = catalog().get(name)
    if not it:
        return None
    if it["source"] == "foley" and not os.path.exists(it["file"]):
        subprocess.run([sys.executable, os.path.join(HERE, "make_foley.py"), "--out", SYNTH], check=True,
                       stdout=subprocess.DEVNULL)
    if it["source"] == "synth" and not os.path.exists(it["file"]):
        subprocess.run([sys.executable, os.path.join(HERE, "make_sfx.py"), "--out", SYNTH], check=True,
                       stdout=subprocess.DEVNULL)
    return it["file"] if os.path.exists(it["file"]) else None


def _vol(p):
    e = subprocess.run(["ffmpeg", "-nostdin", "-i", p, "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.search(r"max_volume: (-?[\d.]+)", e)[1]), float(re.search(r"mean_volume: (-?[\d.]+)", e)[1])


def normalise(src, dst, start=None, end=None):
    """cut (optional), 8 ms fade-in / 60 ms fade-out, 48 kHz stereo, peak -1.5 dBFS"""
    tmp = dst + ".tmp.wav"
    cut = (["-ss", str(start)] if start is not None else []) + (["-to", str(end)] if end is not None else [])
    dur = (end - start) if (start is not None and end is not None) else None
    fo = f",afade=t=out:st={max(0, dur - 0.06):.3f}:d=0.06" if dur else ""
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y"] + cut + ["-i", src, "-vn", "-af", f"afade=t=in:d=0.008{fo}",
                    "-ar", "48000", "-ac", "2", tmp], check=True)
    mx, _ = _vol(tmp)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", tmp, "-af", f"volume={-1.5 - mx:.2f}dB", "-c:a", "pcm_s16le", dst], check=True)
    os.remove(tmp)


def cmd_list(a):
    for m in sorted(catalog().values(), key=lambda m: (m["source"] != "bundled", m.get("cat", ""), m["name"])):
        if "~" in m["name"]:
            continue
        if a.cat and a.cat not in m.get("cat", ""):
            continue
        print(f"{m['name']:20} {m['source']:8} {m.get('cat', ''):10} {m.get('dur', 0) or 0:4.1f}s gain {m.get('gain_db', -10):>4}  {m.get('use', '')}")


def cmd_search(a):
    q = a.query.lower()
    for m in catalog().values():
        if q in " ".join(str(m.get(k, "")) for k in ("name", "title", "cat", "use", "tags")).lower():
            print(f"{m['name']:20} {m['source']:8} {m.get('title', '')} | {m.get('use', '')}")


def cmd_split(a):
    os.makedirs(a.out, exist_ok=True)
    e = subprocess.run(["ffmpeg", "-nostdin", "-i", a.file, "-af", f"silencedetect=n={a.noise}dB:d={a.gap}", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.file],
                               capture_output=True, text=True).stdout)
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", e)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", e)]
    segs, t = [], 0.0
    for s, en in zip(starts, ends + [dur]):
        if s - t > 0.12:
            segs.append((t, s))
        t = en
    if dur - t > 0.12:
        segs.append((t, dur))
    for i, (s, en) in enumerate(segs):
        p = os.path.join(a.out, f"seg_{i:02d}_{s:05.2f}-{en:05.2f}.wav")
        normalise(a.file, p, max(0, s - 0.03), en + 0.03)
        print(f"seg {i:02d}  {s:6.2f} -> {en:6.2f}  ({en - s:4.2f}s)  {p}")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", a.file, "-lavfi",
                    "showspectrumpic=s=1600x300:legend=1:scale=log:fscale=log:stop=12000", os.path.join(a.out, "spectrum.png")])
    print("-> xem spectrum.png + frame video ở từng mốc để đặt tên, rồi 'sfx_lib.py add' từng đoạn muốn giữ")


def cmd_add(a):
    os.makedirs(USER_LIB, exist_ok=True)
    name = re.sub(r"[^a-z0-9_]+", "_", a.name.lower())
    dst = os.path.join(USER_LIB, name + ".wav")
    normalise(a.file, dst, a.start, a.end)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", dst],
                               capture_output=True, text=True).stdout)
    lib = [m for m in _load(os.path.join(USER_LIB, "library.json")) if m["name"] != name]
    lib.append({"name": name, "title": a.title or name, "cat": a.cat, "use": a.use or "", "gain_db": a.gain,
                "dur": round(dur, 2), "source_note": a.note or ""})
    json.dump(lib, open(os.path.join(USER_LIB, "library.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"đã thêm SFX '{name}' ({dur:.2f}s) -> {dst}")


def cmd_preview(a):
    items = [m for m in catalog().values() if m["source"] != "synth" or a.all]
    files = [resolve(m["name"]) for m in items]
    files = [f for f in files if f]
    args = []
    for f in files:
        args += ["-i", f]
    n = len(files)
    fc = "".join(f"[{i}:a]apad=pad_dur=0.6[p{i}];" for i in range(n)) + "".join(f"[p{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1[a]"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y"] + args + ["-filter_complex", fc, "-map", "[a]", a.out], check=True)
    for m in items:
        print(" ", m["name"])
    print("->", a.out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("list"); p.add_argument("--cat"); p.set_defaults(fn=cmd_list)
    p = sp.add_parser("search"); p.add_argument("query"); p.set_defaults(fn=cmd_search)
    p = sp.add_parser("split"); p.add_argument("file"); p.add_argument("--out", default="sfx_cuts")
    p.add_argument("--noise", type=float, default=-55); p.add_argument("--gap", type=float, default=0.08); p.set_defaults(fn=cmd_split)
    p = sp.add_parser("add"); p.add_argument("file"); p.add_argument("--name", required=True); p.add_argument("--title")
    p.add_argument("--cat", default="khác"); p.add_argument("--use"); p.add_argument("--gain", type=float, default=-8)
    p.add_argument("--start", type=float); p.add_argument("--end", type=float); p.add_argument("--note"); p.set_defaults(fn=cmd_add)
    p = sp.add_parser("preview"); p.add_argument("out"); p.add_argument("--all", action="store_true"); p.set_defaults(fn=cmd_preview)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
