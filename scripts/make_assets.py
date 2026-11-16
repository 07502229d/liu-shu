#!/usr/bin/env python3
"""Generate PWA icons and the OG share image (dark felt + gold brand)."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
SANS = "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc"
def font(path, size):
    try: return ImageFont.truetype(path, size)
    except Exception: return ImageFont.truetype(SERIF, size)

def icon(size, path):
    img = Image.new("RGB", (size, size), "#0b3d2e")
    dr = ImageDraw.Draw(img)
    dr.rounded_rectangle([size*0.04, size*0.04, size*0.96, size*0.96], radius=size*0.16, outline="#c9a227", width=max(2, size//64))
    f = font(SERIF, int(size*0.52))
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
    dr.text((90, 120), "六叔", font=font(SERIF, 190), fill="#e8cf7a")
    dr.text((96, 360), "六合彩統計分析工具", font=font(SANS, 64), fill="#ffffff")
    dr.text((96, 460), "歷史結果 · 冷熱號碼 · 走勢 · 預算規劃", font=font(SANS, 42), fill="#cfd8d2")
    img.save(path)

icon(192, os.path.join(SITE, "icon-192.png"))
icon(512, os.path.join(SITE, "icon-512.png"))
og(os.path.join(SITE, "og-image.png"))
print("assets done")
