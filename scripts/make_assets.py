#!/usr/bin/env python3
"""Generate PWA icons and the OG share image (dark felt + gold brand).

Font resolution is portable: search the system font directories first,
fall back to downloading Noto CJK from the googlefonts/noto-cjk repo
(build machines like Netlify's do not ship CJK fonts), and if no font
can be obtained but the committed PNGs already exist, keep them and
exit cleanly instead of failing the whole build.
"""
import glob
import os
import sys
import tempfile
import urllib.request

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    # Pillow missing (e.g. a CI runner where requirements were not installed):
    # the committed PNGs are the release assets — keep them and exit cleanly
    # instead of failing the whole build (same philosophy as the font fallback).
    import os as _os, sys as _sys
    _site = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "site")
    if all(_os.path.exists(_os.path.join(_site, n)) for n in ("icon-192.png", "icon-512.png", "og-image.png")):
        print("Pillow not available; keeping committed PNG assets")
        _sys.exit(0)
    raise

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")

FONT_PATTERNS = {
    "serif": [
        "/usr/share/fonts/**/NotoSerifCJK-Bold.ttc",
        "/usr/share/fonts/**/NotoSerifCJK-Bold.otf",
        "/usr/share/fonts/**/NotoSerifSC-Bold.otf",
    ],
    "sans": [
        "/usr/share/fonts/**/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/**/NotoSansCJK-Bold.otf",
        "/usr/share/fonts/**/NotoSansSC-Bold.otf",
    ],
}
FONT_URLS = {
    "serif": "https://raw.githubusercontent.com/googlefonts/noto-cjk/main/Serif/OTF/SimplifiedChinese/NotoSerifCJKsc-Bold.otf",
    "sans": "https://raw.githubusercontent.com/googlefonts/noto-cjk/main/Sans/OTF/SimplifiedChinese/NotoSansCJKsc-Bold.otf",
}
CACHE_DIR = os.path.join(tempfile.gettempdir(), "liushu-fonts")


def find_system_font(kind):
    if os.environ.get("LIUSHU_NO_FONTS"):
        return None
    for pattern in FONT_PATTERNS[kind]:
        for path in sorted(glob.glob(pattern, recursive=True)):
            return path
    return None


def download_font(kind):
    os.makedirs(CACHE_DIR, exist_ok=True)
    dest = os.path.join(CACHE_DIR, f"Noto-{kind}-Bold.otf")
    if os.path.exists(dest) and os.path.getsize(dest) > 1_000_000:
        return dest
    req = urllib.request.Request(FONT_URLS[kind], headers={"User-Agent": "liushu-build"})
    with urllib.request.urlopen(req, timeout=120) as resp, open(dest, "wb") as fh:
        fh.write(resp.read())
    return dest


def resolve_font(kind):
    if not os.environ.get("LIUSHU_FORCE_DOWNLOAD"):
        path = find_system_font(kind)
        if path:
            return path
    try:
        return download_font(kind)
    except Exception as exc:  # network unavailable etc.
        print(f"warning: could not download {kind} font: {exc}", file=sys.stderr)
        return None


SERIF_PATH = resolve_font("serif")
SANS_PATH = resolve_font("sans") or SERIF_PATH
if SERIF_PATH is None:
    SERIF_PATH = SANS_PATH

TARGETS = [
    os.path.join(SITE, "icon-192.png"),
    os.path.join(SITE, "icon-512.png"),
    os.path.join(SITE, "og-image.png"),
]

if SERIF_PATH is None:
    if all(os.path.exists(p) for p in TARGETS):
        print("no CJK font available; keeping committed PNG assets")
        sys.exit(0)
    sys.exit("error: no CJK font available and PNG assets are missing")

print(f"serif font: {SERIF_PATH}")
print(f"sans font: {SANS_PATH}")


def font(path, size):
    return ImageFont.truetype(path, size)


def icon(size, path):
    img = Image.new("RGB", (size, size), "#0b3d2e")
    dr = ImageDraw.Draw(img)
    dr.rounded_rectangle([size*0.04, size*0.04, size*0.96, size*0.96], radius=size*0.16, outline="#c9a227", width=max(2, size//64))
    f = font(SERIF_PATH, int(size*0.52))
    dr.text((size/2, size/2), "六叔", font=f, fill="#e8cf7a", anchor="mm")
    img.save(path)


def og(path):
    W, H = 1200, 630
    img = Image.new("RGB", (W, H), "#06231a")
    dr = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        dr.line([(0, y), (W, y)], fill=(int(11-(11-6)*t), int(61-(61-35)*t), int(46-(46-26)*t)))
    dr.rounded_rectangle([36, 36, W-36, H-36], radius=28, outline="#c9a227", width=4)
    dr.text((90, 120), "六叔", font=font(SERIF_PATH, 190), fill="#e8cf7a")
    dr.text((96, 360), "六合彩統計分析工具", font=font(SANS_PATH, 64), fill="#ffffff")
    dr.text((96, 460), "歷史結果 · 冷熱號碼 · 走勢 · 預算規劃", font=font(SANS_PATH, 42), fill="#cfd8d2")
    img.save(path)


icon(192, TARGETS[0])
icon(512, TARGETS[1])
og(TARGETS[2])
print("assets done")
