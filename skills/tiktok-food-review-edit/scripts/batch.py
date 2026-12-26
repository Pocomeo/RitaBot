#!/usr/bin/env python3
"""Mass production: render many plans in a row, check they are different enough from each
other, and print a numbered delivery table with the QC verdict of every video.

  python batch.py plans/*.json              lint all -> render all -> QC all
  python batch.py plans/*.json --lint-only  only check (fast) - do this first
  python batch.py plans/*.json --draft      fast timing check of every video

Cross-video rules (house rule: every video in a batch must feel different):
  FAIL  same opening clip segment or same end-card clip in two videos
  FAIL  same footage segment (same file, overlapping in-points) used in 2+ videos
  FAIL  same preset AND same variant seed (identical text look) in two videos
  WARN  same text preset in two videos (auto-remixed, but vary the hook/layout too)
  WARN  same hook text / same meme used in several videos
Only videos with QC PASS are listed as deliverable.
"""
import glob, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load(p):
    with open(p, encoding="utf-8") as f:
        j = json.load(f)
    j["_path"] = p
    return j


def seg_key(plan, c):
    if "src" not in c:
        return None
    src = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(plan["_path"])), c["src"]))
    return (src, round(float(c.get("in", 0)) / 1.5))  # 1.5 s buckets


def cross_check(plans):
    fails, warns = [], []
    opens, ends, used, presets, hooks, memes = {}, {}, {}, {}, {}, {}
    for p in plans:
        name = os.path.basename(p["_path"])
        cl = p["clips"]
        k0, k1 = seg_key(p, cl[0]), seg_key(p, cl[-1])
        if k0 in opens:
            fails.append(f"{name} mở đầu bằng cùng cảnh với {opens[k0]}")
        if k1 in ends:
            fails.append(f"{name} kết bằng cùng cảnh với {ends[k1]}")
        opens.setdefault(k0, name); ends.setdefault(k1, name)
        for c in cl:
            k = seg_key(p, c)
            if k and k in used and used[k] != name:
                fails.append(f"{name} dùng lại đoạn {os.path.basename(k[0])}@~{c.get('in', 0)}s của {used[k]}")
            if k:
                used.setdefault(k, name)
        st = p.get("style")
        import remix
        look = (st, remix.seed_for(p))
        if look in presets:
            fails.append(f"{name} giống hệt kiểu chữ của {presets[look]} (cùng preset '{st}', cùng biến thể) -> đổi 'variant' hoặc preset")
        elif any(k[0] == st for k in presets):
            warns.append(f"{name} cùng preset '{st}' với video khác (đã tự biến tấu font/màu/vị trí; nên đổi thêm hook/bố cục)")
        presets.setdefault(look, name)
        first = next((t for t in p.get("texts", []) if "block" in t or t.get("role") == "title"), None)
        if first:
            h = json.dumps(first.get("block") or first.get("text"), ensure_ascii=False)
            if h in hooks:
                warns.append(f"{name} trùng hook với {hooks[h]}")
            hooks.setdefault(h, name)
        for t in p.get("texts", []):
            if "meme" in t:
                memes.setdefault(t["meme"], []).append(name)
    for m, ns in memes.items():
        if len(ns) > 2:
            warns.append(f"meme '{m}' dùng ở {len(ns)} video ({', '.join(ns)}) - đổi bớt")
    return fails, warns


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = [a for a in sys.argv[1:] if a.startswith("--")]
    files = []
    for a in args:
        files += sorted(f for f in glob.glob(a) if not f.endswith(".manifest.json"))
    files = [f for f in files if "clips" in json.load(open(f, encoding="utf-8"))]
    if not files:
        raise SystemExit(__doc__)
    plans = [load(f) for f in files]
    fails, warns = cross_check(plans)
    print("== Kiểm tra cả lô (khác nhau giữa các video)")
    for m in fails:
        print("  [FAIL]", m)
    for m in warns:
        print("  [WARN]", m)
    if fails and "--force" not in flags:
        raise SystemExit("DỪNG: sửa lỗi trùng lặp giữa các video trước.")
    rows = []
    for n, (f, p) in enumerate(zip(files, plans), 1):
        print(f"\n== [{n}/{len(files)}] {f}")
        cmd = [sys.executable, os.path.join(HERE, "render.py"), f] + [x for x in flags if x in ("--lint-only", "--draft", "--no-music")]
        r = subprocess.run(cmd)
        out = os.path.join(os.path.dirname(os.path.abspath(f)), p.get("output", "out.mp4"))
        if "--lint-only" in flags:
            status = "LINT OK" if r.returncode == 0 else "LINT FAIL"
        elif os.path.exists(out) and r.returncode == 0:
            status = "PASS" if "--draft" not in flags else "DRAFT"
        else:
            status = "FAIL"
        rows.append((n, os.path.basename(f), p.get("style"), status, out if status == "PASS" else ""))
    print("\n== BẢNG BÀN GIAO")
    for n, name, st, status, out in rows:
        print(f"  {n:2}. {name:32} {st or '':16} {status:9} {out}")
    ok = sum(1 for r in rows if r[3] in ("PASS", "LINT OK", "DRAFT"))
    print(f"  {ok}/{len(rows)} đạt. Chỉ gửi các video PASS (sau khi đã mở _text_check.jpg và _qc_sheet.jpg).")


if __name__ == "__main__":
    main()
