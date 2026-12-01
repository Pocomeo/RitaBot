#!/usr/bin/env python3
"""Meme library: the house collection of short meme clips to drop into food/spa videos.

Two sources, one id namespace:
  1. BUILT-IN cards (assets/memes/cards/*.mp4): self-made animated text memes on
     green screen with their SFX ("VÀI PHÚT SAU...", "THÔI XONG", "ĐIỂM TRỪ NHỎ"...).
     No copyright risk -> safe for client / business accounts. Regenerate: `make-cards`.
  2. USER library (default ~/CyHub-Memes, or env TFE_MEME_LIB): real meme clips the
     team downloads (green-screen or normal). `add` normalises + tags them.

  python meme_lib.py list [--tag hai]            all memes (built-in + user)
  python meme_lib.py search "bất ngờ"            by id / title / tags / when-to-use
  python meme_lib.py add clip.mp4 --id oi_doi_oi --title "Ối dồi ôi" --tags "bất ngờ,khen" \
        [--in 0.5 --out 2.1] [--green auto|yes|no] [--use "khi món ngon bất ngờ"]
  python meme_lib.py import-folder ~/Downloads/memes --tags "chưa phân loại"
  python meme_lib.py sheet                       contact sheet of every meme (look before choosing)
  python meme_lib.py card "ĐỢI XÍU..." --id doi_xiu --kind pov --sfx drumroll   make a new card
  python meme_lib.py make-cards                  (re)build all built-in cards
  python meme_lib.py catalog                     trend formats worth collecting (references/meme-catalog.md)

In plan.json:
  clips:  {"meme": "thoi_xong", "beats": 3}                       full-screen cutaway (meme audio kept)
  texts:  {"meme": "vai_phut_sau", "start": "c6", "mode": "greenscreen"}   keyed over the footage
          {"meme": "oi_doi_oi", "start": 4.2, "mode": "pip", "x": 0.72, "y": 0.62, "scale": 0.42}
"""
import argparse, glob, json, os, re, shutil, subprocess, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
BUILTIN_DIR = os.path.join(SKILL, "assets", "memes", "cards")
BUILTIN_JSON = os.path.join(SKILL, "assets", "memes", "builtin.json")
USER_LIB = os.environ.get("TFE_MEME_LIB", os.path.expanduser("~/CyHub-Memes"))
USER_JSON = os.path.join(USER_LIB, "library.json")

# built-in cards: id, text, kind (style role), sfx, duration, tags, when to use
CARDS = [
    ("vai_phut_sau", "VÀI PHÚT SAU...", "pov", "swoosh_s", 1.6, "chuyển cảnh,thời gian", "nhảy từ lúc gọi món sang lúc món ra / ăn xong"),
    ("mot_tieng_sau", "MỘT TIẾNG SAU...", "pov", "swoosh_s", 1.6, "chuyển cảnh,thời gian", "ăn no / ngồi lâu / chờ món (điểm trừ nhẹ)"),
    ("doi_xiu", "ĐỢI XÍU...", "pov", "drumroll", 1.7, "hồi hộp", "trước khi mở nắp, cắt bánh, kéo phô mai"),
    ("ua_alo", "ỦA ALO?", "meme_top", "boing", 1.3, "bất ngờ,hài", "món to bất ngờ, giá rẻ bất ngờ, phần ăn quá nhiều"),
    ("thoi_xong", "THÔI XONG", "meme_top", "sad_trombone", 2.0, "hài,thất bại", "lỡ ăn hết, no căng, quên chụp hình"),
    ("het_cuu", "HẾT CỨU", "meme_top", "vine_boom", 1.4, "khen,ngon", "ngon tới mức 'hết cứu', nghiện"),
    ("choi_oi", "CHỜI ƠI!!!", "meme_top", "airhorn", 1.4, "khen,ngon,bất ngờ", "cắn miếng đầu, money shot"),
    ("plot_twist", "PLOT TWIST", "meme_top", "dun_dun_dun", 2.0, "bất ngờ", "món nhìn bình thường nhưng ngon, quán nhỏ mà xịn"),
    ("muoi_tren_muoi", "10/10 KHÔNG CÓ NHƯNG", "stamp", "tada", 1.5, "khen,chấm điểm", "chốt món ngon nhất"),
    ("diem_tru_nho", "ĐIỂM TRỪ NHỎ", "stamp", "bonk", 1.4, "chê nhẹ,khách quan", "mở ý chê: chờ lâu, chỗ ngồi chật, mưa..."),
    ("su_that_la", "SỰ THẬT LÀ...", "pov", "record_scratch", 1.6, "bất ngờ,khách quan", "lật kỳ vọng: 'tưởng mắc nhưng...'"),
    ("loading", "ĐANG TẢI ĐỘ NO...", "pov", "tick", 1.6, "hài,no", "ăn tới món thứ N"),
    ("bum", "BÙM!", "meme_top", "vine_boom", 1.1, "nhấn mạnh", "món ra bàn, mở nắp lẩu"),
    ("bat_ngo_chua", "BẤT NGỜ CHƯA", "meme_top", "dun_dun_dun", 1.8, "bất ngờ", "lộ giá, lộ phần ăn khổng lồ"),
    ("quen_quay", "ĂN XONG MỚI NHỚ CHƯA QUAY", "pov", "crickets", 2.2, "hài", "cảnh dĩa trống / ăn sạch"),
    ("no_cang", "NO CĂNG BỤNG", "meme_top", "slide_down", 1.5, "hài,no", "cuối bữa, ngả lưng"),
    ("mot_lat_sau", "MỘT LÁT SAU...", "pov", "swoosh_s", 1.5, "chuyển cảnh,thời gian", "giữa 2 món"),
    ("ra_hat_de", "RÁ HẠT DẺ", "stamp", "kaching", 1.4, "rá,bình dân", "lộ rá mềm (chỉ khi sếp đưa rá)"),
    ("ngon_xiu", "NGON XỈUUU", "meme_top", "vine_boom", 1.3, "khen,ngon", "reaction cắn thử"),
    ("khoan_da", "KHOAN ĐÃ...", "pov", "record_scratch", 1.5, "hồi hộp,khách quan", "dừng lại để nói lưu ý / điểm trừ"),
    ("nhan_vien_dinh", "NHÂN VIÊN DỄ THƯƠNG +1", "stamp", "tada", 1.4, "khen,dịch vụ", "nhân viên nướng giùm, tư vấn"),
    ("phai_quay_lai", "CHẮC CHẮN QUAY LẠI", "stamp", "tada", 1.5, "chốt,cta", "cuối video"),
    ("thu_gian_max", "THƯ GIÃN MAX ĐIỂM", "stamp", "sparkle", 1.6, "spa,khen", "spa: lúc nằm massage, gội đầu"),
    ("da_cang_bong", "DA CĂNG BÓNG CHƯA NÈ", "meme_top", "sparkle", 1.6, "spa,kết quả", "spa: soi gương sau liệu trình (không hứa hẹn y tế)"),
]


def load_index():
    items = {}
    if os.path.exists(BUILTIN_JSON):
        for m in json.load(open(BUILTIN_JSON, encoding="utf-8")):
            m["file"] = os.path.join(BUILTIN_DIR, os.path.basename(m["file"]))
            m["source"] = "built-in"
            items[m["id"]] = m
    if os.path.exists(USER_JSON):
        for m in json.load(open(USER_JSON, encoding="utf-8")):
            m["file"] = os.path.join(USER_LIB, os.path.basename(m["file"]))
            m["source"] = "user"
            items[m["id"]] = m
    return items


def meme_path(mid):
    it = load_index().get(mid)
    if not it:
        raise SystemExit(f"meme '{mid}' không có trong thư viện (python meme_lib.py list)")
    return it["file"]


def meme_info(mid):
    return load_index().get(mid)


def slug(s):
    s = unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")[:40] or "meme"


def is_green(path):
    """detect a chroma-green background (>30% strongly green pixels in the first second)"""
    try:
        import numpy as np
    except ImportError:
        return False
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", "0.3", "-i", path, "-frames:v", "1", "-vf",
                          "scale=64:64,format=rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
    if len(raw) < 64 * 64 * 3:
        return False
    a = np.frombuffer(raw[: 64 * 64 * 3], np.uint8).reshape(64, 64, 3).astype(int)
    g = (a[..., 1] > 150) & (a[..., 0] < 110) & (a[..., 2] < 110)
    return bool(g.mean() > 0.3)


def cmd_add(a):
    os.makedirs(USER_LIB, exist_ok=True)
    lib = json.load(open(USER_JSON, encoding="utf-8")) if os.path.exists(USER_JSON) else []
    mid = a.id or slug(a.title or os.path.splitext(os.path.basename(a.file))[0])
    out = os.path.join(USER_LIB, mid + ".mp4")
    trim = (["-ss", str(a.inp)] if a.inp else []) + (["-to", str(a.out)] if a.out else [])
    # normalise: H.264 + AAC, max 1080 on the long side, 30 fps, loudness -16 LUFS
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y"] + trim + ["-i", a.file, "-vf",
                    "scale='if(gt(iw,ih),min(1920,iw),-2)':'if(gt(iw,ih),-2,min(1920,ih))',fps=30,format=yuv420p",
                    "-af", "loudnorm=I=-16:TP=-1.5", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                    "-c:a", "aac", "-b:a", "160k", "-ar", "48000", out], check=True)
    green = {"yes": True, "no": False}.get(a.green, None)
    if green is None:
        green = is_green(out)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out],
                               capture_output=True, text=True).stdout or 0)
    lib = [m for m in lib if m["id"] != mid]
    lib.append({"id": mid, "title": a.title or mid, "file": os.path.basename(out), "tags": [t.strip() for t in (a.tags or "").split(",") if t.strip()],
                "use": a.use or "", "green": green, "dur": round(dur, 2), "license": a.license or "chưa rõ - chỉ dùng cho kênh cá nhân/KOL, tránh tài khoản doanh nghiệp"})
    json.dump(lib, open(USER_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"đã thêm '{mid}' ({dur:.1f}s, green={green}) -> {out}")


def cmd_list(a):
    items = load_index()
    for m in sorted(items.values(), key=lambda m: (m["source"], m["id"])):
        if a.tag and a.tag not in m.get("tags", []):
            continue
        print(f"{m['id']:22} {m['source']:8} {m.get('dur', 0):4.1f}s {'GS' if m.get('green') else '  '}  "
              f"{m.get('title', '')[:28]:28} | {', '.join(m.get('tags', []))} | {m.get('use', '')}")


def cmd_search(a):
    q = slug(a.query).replace("_", " ")
    for m in load_index().values():
        hay = slug(" ".join([m["id"], m.get("title", ""), " ".join(m.get("tags", [])), m.get("use", "")])).replace("_", " ")
        if all(w in hay for w in q.split()):
            print(f"{m['id']:22} {m['source']:8} {m.get('title', '')} | {m.get('use', '')}")


def cmd_sheet(a):
    items = list(load_index().values())
    if not items:
        raise SystemExit("thư viện trống")
    from PIL import Image, ImageDraw
    sys.path.insert(0, HERE)
    import textcard
    thumbs = []
    for m in items:
        tmp = os.path.join(USER_LIB if os.path.isdir(USER_LIB) else "/tmp", f".thumb_{m['id']}.png")
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", str(min(0.8, m.get("dur", 1) / 2)), "-i", m["file"],
                        "-frames:v", "1", "-vf", "scale=216:384:force_original_aspect_ratio=decrease,pad=216:384:(ow-iw)/2:(oh-ih)/2", tmp])
        im = Image.open(tmp).convert("RGB") if os.path.exists(tmp) else Image.new("RGB", (216, 384))
        lab = textcard.render(m["id"], {"font": "BeVietnamPro-Bold.ttf", "size": 22, "color": "#FFFF00", "max_w": 210,
                                        "shadow": [0, 2, 3, 1, "#000000"], "fit": False})
        im.paste(lab, (4, 384 - lab.height - 2), lab)
        thumbs.append(im)
    cols = 8
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (216 * cols, 384 * rows))
    for i, t in enumerate(thumbs):
        sheet.paste(t, ((i % cols) * 216, (i // cols) * 384))
    out = a.out or os.path.join(USER_LIB if os.path.isdir(USER_LIB) else ".", "meme_sheet.jpg")
    sheet.save(out, quality=88)
    print("contact sheet ->", out)


def make_card(mid, text, kind, sfx, dur, out_dir, preset="review_bold"):
    """green-screen 1080x1920 card: text pops + small shake, SFX on the hit"""
    sys.path.insert(0, HERE)
    import textcard
    from make_sfx import KIT, write
    S = textcard.load_styles()
    st = textcard.style_for(S, preset, kind)
    st.pop("y", None)
    st["size"] = st.get("size", 60) * {"pov": 1.7, "meme_top": 1.45, "stamp": 1.35}.get(kind, 1.3)
    st["max_w"] = 940
    png = os.path.join(out_dir, f".{mid}.png")
    img = textcard.render(text, st)
    img.save(png)
    sfx_wav = os.path.join(out_dir, f".{mid}.wav")
    write(sfx_wav, KIT[sfx]())
    y = 0.42 if kind != "meme_top" else 0.38
    p = "min(1,t/0.22)"
    fc = (f"color=c=0x00FF00:s=1080x1920:r=30:d={dur}[bg];"
          f"[1:v]format=rgba,scale=w='trunc(iw*(0.5+0.5*(1+2.70158*pow({p}-1,3)+1.70158*pow({p}-1,2)))/2)*2':h=-2:eval=frame[t];"
          f"[bg][t]overlay=x='(W-w)/2+if(lt(t,0.35),9*sin(t*90),0)':y='{y}*H-h/2+if(lt(t,0.35),7*cos(t*77),0)':eval=frame:shortest=0,"
          f"fade=out:st={dur-0.12}:d=0.12:color=0x00FF00,format=yuv420p[v];"
          f"[2:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=duration={dur},volume=0.9[a]")
    out = os.path.join(out_dir, f"{mid}.mp4")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc", "-loop", "1", "-framerate", "30",
                    "-t", str(dur), "-i", png, "-i", sfx_wav, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                    "-t", str(dur), "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-c:a", "aac", "-b:a", "128k", out], check=True)
    os.remove(png); os.remove(sfx_wav)
    return out


def cmd_make_cards(a):
    os.makedirs(BUILTIN_DIR, exist_ok=True)
    meta = []
    for mid, text, kind, sfx, dur, tags, use in CARDS:
        make_card(mid, text, kind, sfx, dur, BUILTIN_DIR)
        meta.append({"id": mid, "title": text, "file": f"{mid}.mp4", "tags": tags.split(","), "use": use,
                     "green": True, "dur": dur, "sfx": sfx, "license": "tự tạo - dùng thoải mái, kể cả tài khoản doanh nghiệp"})
        print("card", mid)
    json.dump(meta, open(BUILTIN_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def cmd_card(a):
    os.makedirs(USER_LIB, exist_ok=True)
    mid = a.id or slug(a.text)
    out = make_card(mid, a.text, a.kind, a.sfx, a.dur, USER_LIB)
    lib = json.load(open(USER_JSON, encoding="utf-8")) if os.path.exists(USER_JSON) else []
    lib = [m for m in lib if m["id"] != mid] + [{"id": mid, "title": a.text, "file": os.path.basename(out), "tags": ["tự tạo"],
                                                "use": a.use or "", "green": True, "dur": a.dur, "license": "tự tạo"}]
    json.dump(lib, open(USER_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("card ->", out)


def cmd_import(a):
    for f in sorted(glob.glob(os.path.join(a.folder, "*"))):
        if f.lower().endswith((".mp4", ".mov", ".webm", ".mkv", ".m4v")):
            cmd_add(argparse.Namespace(file=f, id=None, title=os.path.splitext(os.path.basename(f))[0], tags=a.tags,
                                       inp=None, out=None, green="auto", use="", license=None))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("add"); p.add_argument("file"); p.add_argument("--id"); p.add_argument("--title"); p.add_argument("--tags")
    p.add_argument("--in", dest="inp", type=float); p.add_argument("--out", type=float); p.add_argument("--green", default="auto")
    p.add_argument("--use"); p.add_argument("--license"); p.set_defaults(fn=cmd_add)
    p = sp.add_parser("list"); p.add_argument("--tag"); p.set_defaults(fn=cmd_list)
    p = sp.add_parser("search"); p.add_argument("query"); p.set_defaults(fn=cmd_search)
    p = sp.add_parser("sheet"); p.add_argument("--out"); p.set_defaults(fn=cmd_sheet)
    p = sp.add_parser("make-cards"); p.set_defaults(fn=cmd_make_cards)
    p = sp.add_parser("card"); p.add_argument("text"); p.add_argument("--id"); p.add_argument("--kind", default="meme_top",
                                                                                         choices=["meme_top", "pov", "stamp", "meme_bottom"])
    p.add_argument("--sfx", default="vine_boom"); p.add_argument("--dur", type=float, default=1.5); p.add_argument("--use")
    p.set_defaults(fn=cmd_card)
    p = sp.add_parser("import-folder"); p.add_argument("folder"); p.add_argument("--tags", default="chưa phân loại"); p.set_defaults(fn=cmd_import)
    p = sp.add_parser("catalog"); p.set_defaults(fn=lambda a: print(open(os.path.join(SKILL, "references", "meme-catalog.md"), encoding="utf-8").read()))
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
