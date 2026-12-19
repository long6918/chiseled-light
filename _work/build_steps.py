# -*- coding: utf-8 -*-
"""Key-step figures (detail crops) - two 1920x1080 plates with three panels each."""
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, "_work")
import render as R

sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
SERIF = "C:/Windows/Fonts/NotoSerifSC-VF.ttf"
SANS = "C:/Windows/Fonts/NotoSansSC-VF.ttf"


def F(p, s):
    try:
        return ImageFont.truetype(p, s)
    except Exception:
        return ImageFont.load_default()


spec = json.load(open("_work/spec_final.json", encoding="utf-8"))
sc = dict([s for s in spec["scenes"] if s["no"] == 2][0])

raw = Image.open(sc["out"]).convert("RGB")
fixed = R.patch_corner(raw.copy())
iw, ih = fixed.size
s = max(R.W / iw, R.H / ih)
big = fixed.resize((int(iw * s) + 1, int(ih * s) + 1), Image.LANCZOS)
x, y = (big.width - R.W) // 2, (big.height - R.H) // 2
up = big.crop((x, y, x + R.W, y + R.H))
sharp = up.filter(ImageFilter.UnsharpMask(2.1, 98, 3))
a = R.grade(sharp, sat=1.04, contrast=0.17)
graded = Image.fromarray(a.astype(np.uint8))
rng = np.random.default_rng(1002)
sl = R.scan_lines(graded, color=tuple(sc["accent"]), strength=0.4)
arr = np.asarray(graded, np.float32)
arr = arr + sl * (1 - arr / 255.0) * 0.9
scan = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
part = R.add_particles(scan, sc["particles"], tuple(sc["accent"]), rng)
rng2 = np.random.default_rng(7)
part_boost = R.add_particles(scan, int(sc["particles"] * 1.8), tuple(sc["accent"]), rng2, strength=2.4)
fin = R.finish(part, rng, grain=3.2, vig=0.20)
plate = R.typography(fin.convert("RGBA"), sc).convert("RGB")
badge = R.ai_badge(plate)

BOX_CORNER = (1420, 830, 1900, 1080)   # bottom-right corner: watermark A/B
BOX_DETAIL = (760, 150, 1360, 488)     # carved bird detail
BOX_LABEL = (30, 690, 710, 1080)       # museum label block


def crop(im, box):
    k = im.width / float(R.W)
    b = tuple(int(v * k) for v in box)
    return im.crop(b)


PANELS_A = [(crop(raw, BOX_CORNER), "01　AI 原始输出", "pollinations.ai（sana）1024×576 原始帧，右下角为服务水印"),
            (crop(fixed, BOX_CORNER), "02　角标修补与构图校正", "镜像修补服务水印，按 16:9 重新取景"),
            (crop(up, BOX_DETAIL), "03　放大至 1920×1080", "Lanczos 重采样 + 反锐化掩模，保留刻线高频")]
PANELS_B = [(crop(scan, BOX_DETAIL), "04　刻线梯度提取", "灰度梯度取 99.3 分位作为“刻线种子”"),
            (crop(part_boost, BOX_DETAIL), "05　点云发光（粒子层增强示意）", "点云加性合成 + 9px bloom，暗部偏青"),
            (crop(badge, BOX_LABEL), "06　版式与 AI 标识", "博物馆标签排印，右下 34px“AI生成”标识")]


def figure(panels, out, title, sub):
    W, H = 1920, 1080
    im = Image.new("RGB", (W, H), (12, 13, 15))
    d = ImageDraw.Draw(im)
    d.text((80, 96), title, font=F(SERIF, 42), fill=(240, 242, 244))
    d.text((80, 158), sub, font=F(SANS, 22), fill=(150, 160, 168))
    pw, ph, gap = 580, 326, 40
    x0 = (W - (3 * pw + 2 * gap)) // 2
    for i, (img, head, note) in enumerate(panels):
        xx = x0 + i * (pw + gap)
        yy = 300
        im.paste(img.convert("RGB").resize((pw, ph), Image.LANCZOS), (xx, yy))
        d.rectangle([xx, yy, xx + pw - 1, yy + ph - 1], outline=(58, 66, 72), width=1)
        d.text((xx, yy + ph + 22), head, font=F(SANS, 25), fill=(232, 236, 240))
        line, lines = "", []
        for ch in note:
            line += ch
            if len(line) >= 24:
                lines.append(line); line = ""
        if line:
            lines.append(line)
        ty = yy + ph + 60
        for ln in lines:
            d.text((xx, ty), ln, font=F(SANS, 19), fill=(146, 154, 162))
            ty += 28
    d.text((80, H - 96), "《凿光》CHISELED LIGHT · 过程档案　｜　NO.02 刻线里的光尘 局部", font=F(SANS, 20), fill=(110, 118, 126))
    os.makedirs("04_过程档案", exist_ok=True)
    im.save(out, quality=93, subsampling=1)
    print("saved", out)


figure(PANELS_A, "04_过程档案/关键步骤_A_生成与校正.jpg", "关键步骤 A｜生成与校正",
       "AI 底图 → 水印修补 → 16:9 放大：对应赛事“AI 使用过程档案 / 修改痕迹”要求")
figure(PANELS_B, "04_过程档案/关键步骤_B_点云与版式.jpg", "关键步骤 B｜转译与编排",
       "刻线点云 → 分离色调 → 标签与 AI 标识：人工二次创作的三步")
