#!/usr/bin/env python3
"""Kho CHỮ THẬT từ 14 video mẫu sếp gửi (assets/text_corpus.json) + bộ chấm "có giống mẫu không".

Viết chữ cho video = mở câu mẫu cùng vai trò ra, viết câu mới theo đúng khuôn đó (độ dài, cách ngắt 2 dòng,
cách khen bằng chi tiết), đổi chi tiết theo quán đang làm. Không chép nguyên câu của reviewer khác.

  python text_corpus.py show dish_desc            (mọi câu mẫu vai trò dish_desc)
  python text_corpus.py show caption bò           (câu mẫu có chữ "bò")
  python text_corpus.py near "Sốt sệt bám từng sợi mì"   (3 câu mẫu gần nhất để so giọng)
  python text_corpus.py style v05                 (ghi chú phong cách 1 video mẫu)
  python text_corpus.py check plan.json           (chấm độ giống mẫu: độ dài, trợ từ, văn sến, con số...)

Vai trò: hook_block, caption, dish_label, dish_desc, subtitle, minus, tip, price, cta, end_card, label.
Giải thích + khuôn câu: references/text-corpus.md
"""
import json, os, re, sys, unicodedata
from difflib import SequenceMatcher

HERE = os.path.dirname(os.path.abspath(__file__))
CORPUS = os.path.join(HERE, "..", "assets", "text_corpus.json")

# số đo từ 258 câu thật (bỏ hook/end card): trung vị 8 chữ/câu, p90 12 chữ; 30–65% câu có trợ từ/khẩu ngữ
MED_WORDS, P90_WORDS = 8, 12
LINE_MAX_WORDS = 9          # 1 dòng hiển thị trong mẫu hiếm khi quá 9 chữ (còn lại xuống dòng)
PARTICLE_MAX = 0.75         # >75% câu có nha/nè/á/luôn... = nhồi trợ từ, mẫu thật chỉ ~30%

# văn cảm xúc / văn sến: không câu nào trong 258 câu mẫu viết kiểu này
SAPPY = ["hạnh phúc", "chữa lành", "thanh xuân", "tâm hồn", "yêu thương", "ký ức", "kí ức", "bình yên", "vỡ òa",
         "vỡ oà", "rung động", "tan chảy", "trái tim", "con tim", "cảm xúc", "xao xuyến", "thổn thức", "dịu êm",
         "ngọt ngào như", "nỗi nhớ", "thương nhớ", "nhẹ lòng", "an yên", "ấm lòng", "sưởi ấm", "lắng đọng",
         "đong đầy", "trọn vẹn", "mộc mạc mà", "giản dị mà", "đậm tình", "nghĩa tình", "hồn quê", "chân ái của mọi"]
PARTICLES = re.compile(r"(?<!\w)(nha|nhen|nè|á|hen|luôn|lun|thiệt|xỉu|khum|thui|thoi|ha|nhé|nghen|ta|chời|trời ơi|"
                       r"ê|ủa|nhỉ|hông|okela|kkk|siu|iu|dzô)(?!\w)|>\.<|:\)\)|@@|!!!|~|(\w)\2+(?!\w)", re.I)
FACT = re.compile(r"\d|xu\b|k\b|gr\b|tầng|loại|người|phần|set|combo|tô|chén|đĩa|miếng|giờ|h\b|"
                  r"quận|hẻm|đường|sáng|trưa|tối|khuya", re.I)


def load():
    return json.load(open(CORPUS, encoding="utf-8"))


def _fold(t):
    t = unicodedata.normalize("NFD", (t or "").lower())
    return re.sub(r"\s+", " ", "".join(c for c in t if unicodedata.category(c) != "Mn").replace("đ", "d")).strip()


def show(role=None, kw=None, data=None):
    data = data or load()
    views = {v["id"]: v.get("stats", {}).get("views", 0) for v in data["videos"]}
    out = []
    for l in sorted(data["lines"], key=lambda l: -views.get(l["v"], 0)):
        if role and l["role"] != role:
            continue
        if kw and _fold(kw) not in _fold(l["text"]):
            continue
        out.append(l)
    return out


def near(text, k=3, role=None, data=None):
    data = data or load()
    f = _fold(text)
    sc = [(SequenceMatcher(None, f, _fold(l["text"])).ratio(), l) for l in data["lines"]
          if not role or l["role"] == role]
    return sorted(sc, key=lambda x: -x[0])[:k]


def _words(t):
    return re.findall(r"[^\W_]+", t or "")


def mau_issues(lines, data=None):
    """lines: [(role, text)] -> (fails, warns) so với chữ thật trong mẫu"""
    data = data or load()
    fails, warns = [], []
    body = [(r, t) for r, t in lines if r in ("caption", "dish_desc", "subtitle", "minus", "tip", "price", "pov", "bubble")
            and t and t.strip()]
    low_all = "\n".join(t.lower() for _, t in lines if t)
    sap = sorted({p for p in SAPPY if re.search(r"(?<!\w)" + re.escape(p) + r"(?!\w)", low_all)})
    if sap:
        (fails if len(sap) >= 2 else warns).append(
            f"văn cảm xúc sến: {', '.join(sap[:5])} -> 14 video mẫu không ai viết vậy; nói cái mình thấy/ăn được "
            f"(vd mẫu: 'Húp miếng canh nóng hổi\\nbao phê') - text-corpus.md §2")
    for r, t in body:
        flat = re.sub(r"\s*\n\s*", " ", t)
        n = len(_words(flat))
        if n > P90_WORDS + 4:
            warns.append(f"câu {n} chữ, mẫu thật trung vị {MED_WORDS}, tối đa ~{P90_WORDS}: '{flat[:40]}' -> cắt còn 1 ý")
        for ln in t.split("\n"):
            if len(_words(ln)) > LINE_MAX_WORDS + 2:
                warns.append(f"1 dòng {len(_words(ln))} chữ: '{ln[:36]}' -> mẫu ngắt 2 dòng, mỗi dòng 3–8 chữ "
                             f"(ý chính dòng 1, cảm nhận dòng 2)")
                break
        for s, l in near(flat, 1, data=data):
            if s >= 0.9 and len(flat) > 14:
                warns.append(f"chép gần nguyên câu mẫu {l['v']}: '{flat[:40]}' -> giữ khuôn, đổi chi tiết theo quán mình")
    if len(body) >= 5:
        part = sum(1 for _, t in body if PARTICLES.search(t)) / len(body)
        if part > PARTICLE_MAX:
            warns.append(f"nhồi trợ từ/teen code ({int(part * 100)}% câu) -> mẫu thật 30–65% câu có nha/nè/luôn/siu; "
                         f"còn lại là câu kể bình thường có chi tiết ('Không gian sân vườn\\nthoáng mát')")
        if not any(FACT.search(t) for _, t in body):
            warns.append("cả video không có con số/chi tiết thật (giá 50xu, 500gr, 3 tầng, đi 2 người, 17h-18h) "
                         "-> mẫu nào cũng có 2–4 con số")
        cap = [t for r, t in body if r != "subtitle"]
        twol = sum(1 for t in cap if "\n" in t.strip())
        if len(cap) >= 4 and twol / len(cap) < 0.3 and sum(len(_words(t)) for t in cap) / len(cap) > 7:
            warns.append("câu dài mà không ngắt dòng -> mẫu thật gần như câu nào cũng 2 dòng: 'ý chính\\ncảm nhận'")
    return fails, warns


def _plan_lines(p):
    out = []
    for t in p.get("texts", []):
        for q in (t.get("block") or [t]):
            for r in (q.get("row") or [q]):
                if r.get("text") and r.get("role") != "watermark":
                    out.append((r.get("role", "caption"), r["text"]))
    return out


def main():
    a = sys.argv[1:]
    if not a:
        raise SystemExit(__doc__)
    data = load()
    if a[0] == "show":
        for l in show(a[1] if len(a) > 1 else None, " ".join(a[2:]) or None, data):
            print(f"[{l['v']} {l['role']}] " + l["text"].replace("\n", " / "))
    elif a[0] == "near":
        for s, l in near(" ".join(a[1:]), 5, data=data):
            print(f"{s:.2f} [{l['v']} {l['role']}] " + l["text"].replace("\n", " / "))
    elif a[0] == "style":
        for v in data["videos"]:
            if v["id"] == a[1]:
                print(v.get("channel_id") or v["channel"], "|", v["topic"], "| xưng:", v["xung_ho"],
                      "| số liệu:", v.get("stats", "chưa có"))
                for s in v["style"]:
                    print(" -", s)
    elif a[0] == "check":
        p = json.load(open(a[1], encoding="utf-8"))
        f, w = mau_issues(_plan_lines(p), data)
        for m in f:
            print("  [FAIL]", m)
        for m in w:
            print("  [WARN]", m)
        print("  GIỐNG MẪU:", "FAIL" if f else ("xem WARN" if w else "PASS"))
        raise SystemExit(1 if f else 0)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
