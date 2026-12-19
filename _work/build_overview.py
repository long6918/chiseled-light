# -*- coding: utf-8 -*-
"""Series overview poster 3840x2160 + key-steps figure."""
import sys, os, json, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
SERIF = "C:/Windows/Fonts/NotoSerifSC-VF.ttf"
SANS = "C:/Windows/Fonts/NotoSansSC-VF.ttf"


def F(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def tracked(d, xy, text, font, fill, tracking=0):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=font, fill=fill)
        x += d.textlength(ch, font=font) + tracking
    return x


spec = json.load(open("_work/spec_final.json", encoding="utf-8"))
scenes = spec["scenes"]

# ---------------------------------------------------------------- overview
W, H = 3840, 2160
bg = (10, 11, 13)
im = Image.new("RGB", (W, H), bg)
d = ImageDraw.Draw(im)

tracked(d, (140, 110), "凿光", F(SERIF, 118), (245, 245, 242), 14)
tracked(d, (470, 190), "CHISELED LIGHT", F(SANS, 44), (150, 200, 215), 16)
d.line([(142, 300), (1180, 300)], fill=(120, 140, 150), width=2)
tracked(d, (142, 330), "广州浮雕 · 数字化转译系列　/　以陈家祠砖雕、灰塑、木雕、石雕为母题", F(SANS, 34), (190, 198, 205), 2)

right = ["第六届粤港澳大湾区大学生艺术节", "数智创新类 · 人机协同视觉艺术", "文化遗产的数字化转译与活化"]
yy = 118
for t in right:
    tw = d.textlength(t, font=F(SANS, 30))
    d.text((W - 140 - tw, yy), t, font=F(SANS, 30), fill=(200, 206, 212))
    yy += 50

tile_w, tile_h = 860, 484
gap_x, gap_y = 44, 126
x0, y0 = 140, 430
for i, s in enumerate(scenes):
    r, c = divmod(i, 4)
    x = x0 + c * (tile_w + gap_x)
    y = y0 + r * (tile_h + gap_y)
    p = sorted(glob.glob("01_作品/[0-9][0-9]_%s.jpg" % s["title"]))
    if not p:
        continue
    th = Image.open(p[0]).convert("RGB").resize((tile_w, tile_h), Image.LANCZOS)
    im.paste(th, (x, y))
    d.rectangle([x, y, x + tile_w - 1, y + tile_h - 1], outline=(55, 62, 68), width=2)
    tracked(d, (x + 2, y + tile_h + 16), "NO.%02d" % s["no"], F(SANS, 24), (140, 195, 210), 3)
    d.text((x + 120, y + tile_h + 8), s["title"], font=F(SERIF, 40), fill=(238, 240, 242))
    d.text((x + 2, y + tile_h + 62), s["material"], font=F(SANS, 24), fill=(160, 168, 175))

# colour script strip
sy = 1688
d.line([(140, sy - 46), (W - 140, sy - 46)], fill=(60, 66, 72), width=2)
seg = (W - 280) / 8
tracked(d, (140, sy - 40), "色彩脚本　COLOR SCRIPT", F(SANS, 24), (150, 200, 215), 6)
for i, s in enumerate(scenes):
    c = tuple(s["accent"])
    d.rectangle([140 + i * seg, sy + 10, 140 + (i + 1) * seg - 6, sy + 64], fill=c)
    d.text((140 + i * seg + 2, sy + 76), "#%02X%02X%02X" % c, font=F(SANS, 22), fill=(150, 158, 165))

# three text columns
cols = [
    ("概念", "浮雕是“减法的光”：凿去处凹下，光掠过后，阴影把刻线写成字。系列转译的是光的走向，而非纹样外观。"),
    ("方法", "AI 生成材质与光影基底（40%）→ 算法提取刻线、点云发光 → 人工调色、排印与标识（60%）。"),
    ("合规", "每幅右下角“AI生成 AI-GENERATED”（34px）；EXIF 写入模型、seed 与 prompt 哈希；参考图不入画。"),
]
cy = 1800
for i, (title, body) in enumerate(cols):
    cx = 140 + i * ((W - 280) / 3)
    tracked(d, (cx, cy), title, F(SANS, 24), (150, 200, 215), 6)
    line, lines = "", []
    limit = 26
    for ch in body:
        line += ch
        if len(line) >= limit:
            lines.append(line); line = ""
    if line:
        lines.append(line)
    yy = cy + 40
    for ln in lines[:3]:
        d.text((cx, yy), ln, font=F(SANS, 22), fill=(172, 178, 184))
        yy += 31

d.line([(140, H - 130), (W - 140, H - 130)], fill=(60, 66, 72), width=2)
d.text((140, H - 104), "参赛单位：＿＿＿＿＿＿＿＿　　团队署名：＿＿＿＿＿＿＿＿　　2026.11", font=F(SANS, 26), fill=(150, 158, 165))
tw = d.textlength("《凿光》CHISELED LIGHT · 广州浮雕的八次显影", font=F(SANS, 26))
d.text((W - 140 - tw, H - 104), "《凿光》CHISELED LIGHT · 广州浮雕的八次显影", font=F(SANS, 26), fill=(150, 158, 165))

os.makedirs("02_总览", exist_ok=True)
im.save("02_总览/作品总览.jpg", quality=92, subsampling=1)
print("overview ok", im.size)
