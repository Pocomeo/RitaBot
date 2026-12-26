#!/usr/bin/env python3
"""Foreign-language accents (Hàn / Trung / Nhật / Nga / Thái / Ý / Pháp...) matched to the restaurant type.

  python lang_lib.py suggest "quán nướng Hàn Quốc quận 1"   -> cuisine, phrases with meaning, fonts it renders in
  python lang_lib.py list                                   -> every cuisine and phrase
  python lang_lib.py check "맛있다! ngon quá"                -> which foreign words are in the checked library

Phrases live in assets/lang_accents.json (meanings checked). The engine draws each script with a display
font that matches the role font (textcard.SCRIPT_FONTS), so a plan only writes the text:
  {"role": "accent", "text": "맛있다!", ...}  then the Vietnamese meaning nearby.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import textcard  # noqa: E402

_DB = None


def db():
    global _DB
    if _DB is None:
        with open(os.path.join(HERE, "..", "assets", "lang_accents.json"), encoding="utf-8") as f:
            _DB = json.load(f)
    return _DB


def detect_cuisine(desc):
    """-> list of (cuisine key, score) best first, from a free-text description of the place"""
    d = " " + (desc or "").lower() + " "
    out = []
    for k, c in db()["cuisines"].items():
        sc = sum(len(kw) for kw in c["keywords"] if re.search(r"(?<!\w)" + re.escape(kw) + r"(?!\w)", d))
        if sc:
            out.append((k, sc))
    return sorted(out, key=lambda x: -x[1])


def foreign_runs(text):
    """non-Latin foreign runs (Hangul, Han, Kana, Cyrillic, Thai) + Latin library phrases found in text"""
    t = re.sub(r":[a-z_0-9]+:", " ", text or "")
    runs, cur, cur_sc = [], "", None
    for ch in t:
        sc = textcard.script_of(ch)
        grp = lambda x: "cjk" if x in ("han", "kana") else x  # noqa: E731  Japanese mixes kanji + kana
        if sc and cur_sc and grp(sc) != grp(cur_sc):
            if cur.strip(" -.,~"):
                runs.append((cur.strip(" .,~"), cur_sc))
            cur, cur_sc = "", None
        if sc == "kana" and cur_sc == "han":
            cur_sc = "kana"
        if sc or (cur and (ch in " !?-.,~" or ch.isdigit())):
            cur += ch
            cur_sc = cur_sc or sc
        else:
            if cur.strip(" -.,~"):
                runs.append((cur.strip(" .,~"), cur_sc))
            cur, cur_sc = "", None
    if cur.strip(" -.,~"):
        runs.append((cur.strip(" .,~"), cur_sc))
    low = t.lower()
    for k, c in db()["cuisines"].items():
        if c["lang"] in ("ko", "zh", "ja", "ru", "th"):
            continue
        for p in c["phrases"]:
            core = p["text"].strip("¡!¿? ").lower()
            if re.search(r"(?<!\w)" + re.escape(core) + r"(?!\w)", low):
                runs.append((p["text"], "latin:" + k))
    return runs


def phrase_index():
    idx = {}
    for k, c in db()["cuisines"].items():
        for p in c["phrases"]:
            idx[p["text"].strip("!?¡¿ ")] = (k, p)
    return idx


def known(run):
    core = run.strip("!?¡¿ ")
    idx = phrase_index()
    if core in idx:
        return idx[core]
    for key, v in idx.items():  # part of a checked phrase is fine (e.g. "맛있다" inside "맛있다!")
        if len(core) >= 2 and (core in key or (key in core and len(key) >= 0.7 * len(core))):
            return v
    return None


def banned(text):
    low = (text or "").lower()
    hits = []
    for w in db()["banned_foreign"]:
        wl = w.lower()
        if textcard.script_of(w[0]) in ("han", "kana", "hangul", "thai"):
            if wl in low:
                hits.append(w)
        elif re.search(r"(?<!\w)" + re.escape(wl) + r"(?!\w)", low):
            hits.append(w)
    return hits


def cuisine_of_script(sc):
    return {"hangul": "korean", "han": "chinese", "kana": "japanese", "cyrillic": "russian", "thai": "thai"}.get(sc)


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    cmd = sys.argv[1]
    if cmd == "suggest":
        desc = " ".join(sys.argv[2:])
        hits = detect_cuisine(desc)
        if not hits:
            print("Quán Việt / không rõ mô hình -> KHÔNG cần ngoại ngữ (hoặc ghi rõ: Hàn, Trung, Nhật, Nga, Thái, Ý, Pháp...)")
            return
        for k, _ in hits[:2]:
            c = db()["cuisines"][k]
            print(f"== {c['label']} ({c['lang']})")
            for p in c["phrases"]:
                say = f" [{p['say']}]" if p.get("say") else ""
                print(f"  {p['text']:<22}{say:<28} = {p['vi']:<28} ({p.get('use', '')})")
        print("\nLuật: 1–2 câu/video làm điểm nhấn, luôn có nghĩa tiếng Việt gần đó, mỗi video chọn câu khác.")
    elif cmd == "list":
        for k, c in db()["cuisines"].items():
            print(f"{k:9} {c['label']}: " + " · ".join(p["text"] for p in c["phrases"]))
    elif cmd == "check":
        txt = " ".join(sys.argv[2:])
        for r, sc in foreign_runs(txt):
            k = known(r)
            print(f"  {r!r} ({sc}) -> " + (f"OK [{k[0]}] = {k[1]['vi']}" if k else "NGOÀI THƯ VIỆN - kiểm lại nghĩa"))
        b = banned(txt)
        if b:
            print("  TỪ CẤM:", ", ".join(b))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
