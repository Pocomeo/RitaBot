#!/usr/bin/env python3
"""Every video different from the template: a seeded REMIX of the preset.

House rule: no two delivered videos may look like copies of the same template. render.py calls
remix() on the chosen preset before drawing any text, so the same preset gives a different look
per video (font of the same mood, accent colour, size, position, entrance + idle motion, tilt).

plan.json:
  "variant": "auto"   (default) seed from the output name + hook text -> stable for re-renders of
                      one video, different between videos
  "variant": 7        fixed seed (try another number to get another look)
  "variant": false    exact preset (only when the client's brand guide must be copied 1:1)

Only the preset's look changes, never the words, the grade or the house rules; lint runs on the
remixed look and render.py retries another seed if a remix breaks a layout rule.
"""
import copy, random, zlib

# fonts of the same mood that all draw full Vietnamese, with the weight to use for variable fonts
POOLS = {
    "bold": [("BeVietnamPro-Black.ttf", None), ("BeVietnamPro-ExtraBold.ttf", None), ("Montserrat-VF.ttf", 900),
             ("Raleway-VF.ttf", 900)],
    "condensed": [("Anton-Regular.ttf", None), ("Oswald-VF.ttf", 700), ("BarlowCondensed-ExtraBold.ttf", None)],
    "round": [("Baloo2-VF.ttf", 800), ("Coiny-Regular.ttf", None), ("PaytoneOne-Regular.ttf", None),
              ("Grandstander-VF.ttf", 800), ("Nunito-VF.ttf", 900), ("Sigmar-Regular.ttf", None)],
    "hand": [("Mali-Bold.ttf", None), ("Itim-Regular.ttf", None), ("Pangolin-Regular.ttf", None),
             ("PatrickHand-Regular.ttf", None), ("Sriracha-Regular.ttf", None)],
    "script": [("Pacifico-Regular.ttf", None), ("Lobster-Regular.ttf", None), ("DancingScript-VF.ttf", 700),
               ("GreatVibes-Regular.ttf", None), ("Allura-Regular.ttf", None), ("Charm-Regular.ttf", None)],
    "serif": [("PlayfairDisplay-VF.ttf", 800), ("Lora-VF.ttf", 700), ("Prata-Regular.ttf", None),
              ("CormorantGaramond-VF.ttf", 700)],
}
# moods that can stand in for each other on a food title (hand/script/serif stay in their own family)
COMPAT = {"bold": ["bold", "condensed", "round"], "condensed": ["condensed", "bold"], "round": ["round", "bold"]}
# appetising accent colours (all readable with the house dark shadow)
FOOD_ACCENTS = ["#FFE066", "#FFC93C", "#FF9F43", "#FF7B54", "#FFB4C8", "#9BE7A0", "#8FD3FF", "#F5D71E", "#FFD8A8"]
SPA_ACCENTS = ["#F1D7A4", "#FFD3DE", "#E8C7A0", "#CDE7D8", "#F3DDB3", "#E9D5FF"]
DISPLAY_ROLES = ("title", "end_title", "dish")
HL_ROLES = ("caption", "dish_desc", "minus", "subtitle", "end_line", "pov", "accent")


def seed_for(plan):
    v = plan.get("variant", "auto")
    if v is False or v in ("off", "none", 0):
        return None
    if isinstance(v, int) and not isinstance(v, bool):
        return v
    first = next((t for t in plan.get("texts", []) if "text" in t or "block" in t), {})
    key = (plan.get("output", "out.mp4") + "|" + plan.get("style", "") + "|" + str(first.get("text") or first.get("block")))
    return zlib.crc32(key.encode("utf-8")) % 100000


def _is_light(hexcol):
    h = hexcol.lstrip("#")[:6]
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b > 225


def remix(styles, preset, seed):
    """-> (new styles dict, list of human-readable notes). styles is not modified."""
    import textcard
    S = copy.deepcopy(styles)
    if str(preset).startswith("mau_"):
        return S, ["mẫu chữ sếp gửi (mau_*): giữ y nguyên, không trộn biến thể"]
    if seed is None or preset not in S:
        return S, []
    P = S[preset]
    rnd = random.Random(seed)
    notes = []
    spa = preset.startswith("spa_")
    big = []
    FX = ("fill", "strokes", "extrude", "glow", "paper", "sticker", "card", "glitch", "marker", "burst", "sparks")
    designed = {r for r, st in P.items() if isinstance(st, dict) and any(st.get(k) for k in FX)}  # CapCut FX: giữ nguyên  # visible changes; at least 2 per video

    def do_font(force=False):
        swap = {}
        for role in DISPLAY_ROLES:
            st = P.get(role)
            if not st or not st.get("font") or role in designed:
                continue
            f = st["font"]
            if f not in swap:
                m = textcard.font_mood(f)
                pool = [x for mm in COMPAT.get(m, [m]) for x in POOLS.get(mm, []) if x[0] != f]
                swap[f] = rnd.choice(pool) if pool and (force or rnd.random() < 0.6) else None
            if swap[f]:
                nf, wt = swap[f]
                st["font"] = nf
                st.pop("fallback", None)
                if wt:
                    st["weight"] = wt
                else:
                    st.pop("weight", None)
        done = [f"{f[:-4]} -> {nf[0][:-4]}" for f, nf in swap.items() if nf]
        if done:
            notes.append("font tiêu đề " + ", ".join(done))
            big.append("font")
        return bool(done)

    def do_colour(force=False):
        if not (force or rnd.random() < 0.65):
            return False
        old = (P.get("caption") or {}).get("hl") or "#FFE066"
        new = rnd.choice([c for c in pal if c.upper() != old.upper()])
        for role in HL_ROLES:
            if role in P and P[role].get("hl"):
                P[role]["hl"] = new
        if "accent" in P:
            P["accent"]["color"] = new
        for role in DISPLAY_ROLES + ("kicker",):
            st = P.get(role)
            if st and st.get("color") and not _is_light(st["color"]) and st["color"].upper() == old.upper():
                st["color"] = new
        notes.append(f"màu nhấn {old} -> {new}")
        big.append("colour")
        return True

    def do_motion(force=False):
        if "title" not in P:
            return False
        ch = False
        # kiểu chữ học theo mẫu sếp (mau_*) giữ nguyên cách hiện chữ; gõ/hiện từng từ/từng chữ cũng giữ
        locked = preset.startswith("mau_") or P["title"].get("anim") in ("type", "words", "letters")
        if (rnd.random() < 0.5 or force) and not locked:
            P["title"]["anim"] = rnd.choice(["pop", "stamp", "bounce", "zoom_in", "slide", "spin_in"])
            ch = True
        if not P["title"].get("idle") and (force or rnd.random() < 0.4):
            P["title"]["idle"] = rnd.choice([["breathe"], ["float"], ["float", "breathe"]])
            ch = True
        if ch:
            notes.append(f"tiêu đề vào kiểu {P['title'].get('anim', 'pop')}"
                         + (f", nhún {'+'.join(P['title']['idle'])}" if P["title"].get("idle") else ""))
            big.append("motion")
        return ch

    def do_tilt(force=False):
        kk = P.get("kicker")
        if not kk or kk.get("rotate") or kk.get("arc") or not (force or rnd.random() < 0.4):
            return False
        kk["rotate"] = rnd.choice([-1, 1]) * rnd.randint(3, 8)
        notes.append(f"kicker nghiêng {kk['rotate']}°")
        big.append("tilt")
        return True

    def do_treat(force=False):
        """title treatment: coloured fill + dark outline / white + coloured outline / label box / case / spacing"""
        if not (force or rnd.random() < 0.7):
            return False
        roles = [r for r in ("title", "end_title") if r in P and r not in designed]
        if not roles:
            return False
        kinds = (["fill", "case", "spacing"] if spa else ["fill", "outline", "case", "spacing"]) + ([] if spa or any(P[r].get("arc") or P[r].get("bg") or P[r].get("line_bg")
                                                                         for r in roles) else ["box", "box"])
        kind = rnd.choice(kinds)
        acc = rnd.choice(pal)
        dark_box = rnd.random() < 0.5
        ink = rnd.choice(["#2B1608", "#1A1410", "#3A1020"])
        rim = rnd.choice(["#C2410C", "#B91C1C", "#9D174D", "#1E3A8A", "#14532D"])
        for r in roles:
            st = P[r]
            sz = st.get("size", 80)
            if kind == "fill" and spa:
                st["color"] = acc  # spa: soft colour, no heavy outline (shadow stays)
            elif kind == "fill":
                st["color"] = acc
                st["stroke"] = [max(4, round(sz * 0.07)), ink]
            elif kind == "outline":
                st["color"] = "#FFFFFF"
                st["stroke"] = [max(4, round(sz * 0.07)), rim]
            elif kind == "box":
                if dark_box:
                    st["line_bg"] = ["#111111", 0.82, round(sz * 0.22), round(sz * 0.12)]
                    st["color"] = "#FFFFFF"
                else:
                    st["line_bg"] = [acc, 0.95, round(sz * 0.22), round(sz * 0.12)]
                    st["color"] = "#1A1410"
                    st["shadow"] = [0, 2, 6, 0.35, "#000000"]
                st.pop("stroke", None)
            elif kind == "case":
                st["upper"] = not st.get("upper")
                if not st["upper"]:
                    st["size"] = round(sz * 1.08)
            elif kind == "spacing":
                st["tracking"] = st.get("tracking", 0) + rnd.choice([4, 6, 8])
        notes.append({"fill": f"tiêu đề tô màu {acc} viền đậm", "outline": "tiêu đề trắng viền màu", "box": "tiêu đề trong hộp nhãn",
                      "case": "đổi chữ hoa/thường tiêu đề", "spacing": "giãn chữ tiêu đề"}[kind])
        big.append("treat")
        return True

    pal = SPA_ACCENTS if spa else FOOD_ACCENTS
    ops = [do_font, do_colour, do_motion, do_tilt, do_treat]
    for op in ops:
        op()
    for op in rnd.sample(ops, len(ops)):  # guarantee at least 2 visible changes
        if len(big) >= 3:
            break
        if op.__name__.split("_")[1] not in " ".join(big):
            op(force=True)
    if "caption" in P:
        pass  # caption: render.py tự xoay vòng chuyển động theo từng câu (ROLE_ANIMS)
    # 3. size and position (whole hook block moves together so it keeps its proportions)
    k = rnd.uniform(0.94, 1.06)
    dy = rnd.uniform(-0.022, 0.022)
    for role in DISPLAY_ROLES + ("kicker", "kicker2", "kicker3", "subtitle", "accent"):
        st = P.get(role)
        if not st:
            continue
        if role in DISPLAY_ROLES + ("kicker",) and st.get("size"):
            st["size"] = round(st["size"] * k)
        if role != "dish" and isinstance(st.get("y"), (int, float)) and st["y"] < 0.5:
            st["y"] = round(min(0.6, max(0.13, st["y"] + dy)), 3)
    if "caption" in P and isinstance(P["caption"].get("y"), (int, float)):
        P["caption"]["y"] = round(P["caption"]["y"] + rnd.uniform(-0.015, 0.015), 3)
    notes.append(f"cỡ chữ tiêu đề x{k:.2f}, khối hook dời {dy * 1920:+.0f}px")
    return S, notes
