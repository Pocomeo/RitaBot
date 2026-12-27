#!/usr/bin/env python3
"""Check the bundled fonts and download the optional CJK/Korean fonts used for
kicker lines (e.g. "小哥火锅", "호치민 2군").  All fonts are Google Fonts (SIL OFL).

  python setup_fonts.py          # download missing optional fonts
  python setup_fonts.py --check  # only report

Fonts go to ~/.cache/tiktok-food-review-edit/fonts (textcard.py searches there too).
If the network is blocked, kicker lines fall back to the style's `fallback` font,
which cannot draw Chinese/Korean: then write the kicker in Vietnamese/English.
"""
import os, sys, urllib.request

BASE = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
OPTIONAL = {
    "NotoSansSC-VF.ttf": "notosanssc/NotoSansSC%5Bwght%5D.ttf",
    "NotoSansKR-VF.ttf": "notosanskr/NotoSansKR%5Bwght%5D.ttf",
    "NotoSansJP-VF.ttf": "notosansjp/NotoSansJP%5Bwght%5D.ttf",
}
HERE = os.path.dirname(os.path.abspath(__file__))
BUNDLED = os.path.join(os.path.dirname(HERE), "assets", "fonts")
CACHE = os.path.expanduser("~/.cache/tiktok-food-review-edit/fonts")


def main():
    os.makedirs(CACHE, exist_ok=True)
    print("bundled:", len([f for f in os.listdir(BUNDLED) if f.endswith(".ttf")]), "fonts in", BUNDLED)
    for name, rel in OPTIONAL.items():
        dst = os.path.join(CACHE, name)
        if os.path.exists(dst):
            print("ok     ", name); continue
        if "--check" in sys.argv:
            print("missing", name); continue
        try:
            print("fetch  ", name, "...", end=" ", flush=True)
            urllib.request.urlretrieve(BASE + rel, dst + ".part")
            os.replace(dst + ".part", dst)
            print("done")
        except Exception as e:
            print("FAILED", e)


if __name__ == "__main__":
    main()
