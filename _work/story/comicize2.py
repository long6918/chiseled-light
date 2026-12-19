# -*- coding: utf-8 -*-
"""漫画化 v2：保形优先。

v1 的毛病是「平涂+网点」下得太重，浮雕的形制读不出来了。
v2 换成动画赛璐璐的做法：
  ① 降采样再放大 → 压掉照片颗粒、留下大色块（但形还在）
  ② 提亮 + 提饱和 → 动画配色
  ③ 少量色阶量化 → 平涂
  ④ 从**原图**取边缘 → 细而准的墨线（形由线来保证）
  ⑤ 网点只点在平涂区，很轻
"""
import os, sys, math
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.path.join(ROOT, "01_作品", "无字版")
MAP = {"01": "01_屋脊上的光.jpg", "02": "02_刻线里的光尘.jpg", "03": "03_木纹电路.jpg",
       "04": "04_石狮的裂缝.jpg", "05": "05_鳌鱼与宝珠.jpg", "06": "06_门里的天际线.jpg",
       "07": "07_CBD 下的长卷.jpg", "08": "08_剥落，升向广州塔.jpg"}
PAPER = np.array([250, 245, 232], np.float32)


def flatten(im, shrink=4):
    w, h = im.size
    s = im.resize((max(1, w // shrink), max(1, h // shrink)), Image.LANCZOS)
    return s.resize((w, h), Image.BICUBIC)


def tonal(im, gamma=0.85, lo=0.05, hi=1.0):
    a = np.asarray(im, np.float32) / 255.0
    a = np.clip((a - 0.02) / 0.96, 0, 1) ** gamma
    a = lo + a * (hi - lo)
    return Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8))


def lift_screen(im, k=0.40, tone=PAPER):
    """滤色提亮：黑往纸色靠，色相基本保住。"""
    a = np.asarray(im, np.float32) / 255.0
    b = (np.asarray(tone, np.float32) / 255.0) * k
    out = 1.0 - (1.0 - a) * (1.0 - b)
    return Image.fromarray(np.clip(out * 255, 0, 255).astype(np.uint8))


def hsv_lift(im, vpow=0.55, sat=1.45):
    """只在 V 上抬明度，再补 S —— 不发灰。"""
    hsv = im.convert("HSV")
    h, s, v = hsv.split()
    lutv = [min(255, int(round(255 * ((x / 255.0) ** vpow)))) for x in range(256)]
    luts = [min(255, int(round(x * sat))) for x in range(256)]
    return Image.merge("HSV", (h, s.point(luts), v.point(lutv))).convert("RGB")


def quant(im, n=16, dither=Image.Dither.NONE):
    q = im.quantize(colors=n, method=Image.MEDIANCUT, dither=dither)
    return q.convert("RGB")


def edges(src, thresh=34.0, soft=1.15, thin=True):
    g = np.asarray(src.convert("L").filter(ImageFilter.GaussianBlur(0.6)), np.float32)
    gx = np.zeros_like(g); gy = np.zeros_like(g)
    gx[:, 1:-1] = g[:, 2:] - g[:, :-2]
    gy[1:-1, :] = g[2:, :] - g[:-2, :]
    m = np.clip(np.sqrt(gx * gx + gy * gy) / thresh, 0, 1) ** soft
    if not thin:
        m = np.maximum.reduce([np.roll(m, k, ax) for k in (-1, 0, 1) for ax in (0, 1)])
    return np.clip(m, 0, 1)


def apply_ink(base, mask, strength=0.92, tint=(30, 26, 22)):
    a = np.asarray(base, np.float32)
    t = np.array(tint, np.float32)
    k = mask[:, :, None] * strength
    return Image.fromarray(np.clip(a * (1 - k) + t * k, 0, 255).astype(np.uint8))


def screen_dots(w, h, size=5.0, angle=25):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = math.radians(angle)
    u = xx * math.cos(a) + yy * math.sin(a)
    v = -xx * math.sin(a) + yy * math.cos(a)
    dd = (np.cos(2 * math.pi * u / size) + np.cos(2 * math.pi * v / size)) * 0.25 + 0.5
    return np.clip((dd - 0.55) * 4.0, 0, 1)


def halftone(im, strength=0.13, size=5.0):
    w, h = im.size
    arr = np.asarray(im, np.float32)
    lum = arr.mean(2, keepdims=True) / 255.0
    mask = np.clip(1 - np.abs(lum - 0.55) * 3.0, 0, 1)     # 只在中间调
    d = screen_dots(w, h, size)
    return Image.fromarray(np.clip(arr * (1 - d[:, :, None] * mask * strength), 0, 255).astype(np.uint8))


def make(path, w=1280, shrink=4, ncol=16, gamma=0.85, lo=0.05, sat=1.18, bright=1.10,
         th=34, ink=0.9, dot=0.13):
    im = Image.open(path).convert("RGB")
    if im.width != w:
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)

    flat = flatten(im, shrink)
    flat = tonal(flat, gamma, 0.02, 1.0)
    flat = hsv_lift(flat, lo, sat)
    flat = ImageEnhance.Color(flat).enhance(1.05)
    flat = ImageEnhance.Brightness(flat).enhance(bright)
    flat = ImageEnhance.Contrast(flat).enhance(1.06)
    flat = quant(flat, ncol)

    line = edges(im, th, 1.15, thin=True)          # 线从原图来，形才准
    out = apply_ink(flat, line, ink)
    out = halftone(out, dot, 5.0)

    a = np.asarray(out, np.float32)
    out = Image.fromarray(np.clip(a * 0.96 + PAPER * 0.04, 0, 255).astype(np.uint8))
    return out


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "test"
    if mode == "test":
        keys = ["01", "02", "04", "06"]
        rows = []
        for k in keys:
            src = Image.open(os.path.join(SRC, MAP[k])).convert("RGB")
            src = src.resize((640, 360), Image.LANCZOS)
            cur = Image.open(os.path.join(ROOT, "05_H5演示", "img_c", k + ".jpg")).convert("RGB").resize((640, 360), Image.LANCZOS)
            new = make(os.path.join(SRC, MAP[k]), w=640).resize((640, 360), Image.LANCZOS)
            rows.append((src, cur, new))
        g = Image.new("RGB", (640 * 3, 360 * len(rows)), (20, 20, 22))
        for i, r in enumerate(rows):
            for j, im in enumerate(r):
                g.paste(im, (j * 640, i * 360))
        out = os.path.join(ROOT, "_work", "anime_test", "compare.jpg")
        g.save(out, quality=90)
        print("saved", out, g.size)
    else:
        outdir = os.path.join(ROOT, "05_H5演示", "img_c")
        for k, fn in MAP.items():
            im = make(os.path.join(SRC, fn))
            im.save(os.path.join(outdir, k + ".jpg"), quality=88, optimize=True, progressive=True)
            print("v2", k, os.path.getsize(os.path.join(outdir, k + ".jpg")) // 1024, "KB")
