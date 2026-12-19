# -*- coding: utf-8 -*-
"""漫画化 v3：保形 + 明亮 + 逐图调色。

v1 平涂过重 → 形没了；v2 提亮 → 颜色被冲掉。
v3 折中：保留 v2 的“细节线 + 少量色阶”，按图单独定饱和度，
并把整组亮度自动校到目标值（约 122），使八张摆在一起是同一套明度。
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
TARGET = 122.0

# 逐图调色：sat 决定这一张的颜色强度（冷调砖石压低，暖调彩塑抬高）
TUNE = {
    "01": dict(sat=1.52, gamma=0.78),
    "02": dict(sat=1.22, gamma=0.84),
    "03": dict(sat=1.46, gamma=0.78),
    "04": dict(sat=1.16, gamma=0.84),
    "05": dict(sat=1.56, gamma=0.80),
    "06": dict(sat=1.34, gamma=0.84),
    "07": dict(sat=1.26, gamma=0.85),
    "08": dict(sat=1.50, gamma=0.82),
}


def flatten(im, shrink=4):
    w, h = im.size
    s = im.resize((max(1, w // shrink), max(1, h // shrink)), Image.LANCZOS)
    return s.resize((w, h), Image.BICUBIC)


def tonal(im, gamma=0.8, lo=0.2, hi=1.0):
    a = np.asarray(im, np.float32) / 255.0
    a = np.clip((a - 0.02) / 0.96, 0, 1) ** gamma
    a = lo + a * (hi - lo)
    return Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8))


def quant(im, n=16):
    return im.quantize(colors=n, method=Image.MEDIANCUT,
                       dither=Image.Dither.NONE).convert("RGB")


def edges(src, thresh=34.0):
    g = np.asarray(src.convert("L").filter(ImageFilter.GaussianBlur(0.6)), np.float32)
    gx = np.zeros_like(g); gy = np.zeros_like(g)
    gx[:, 1:-1] = g[:, 2:] - g[:, :-2]
    gy[1:-1, :] = g[2:, :] - g[:-2, :]
    m = np.clip(np.sqrt(gx * gx + gy * gy) / thresh, 0, 1) ** 1.15
    return np.clip(m, 0, 1)


def apply_ink(base, mask, strength=0.82, tint=(26, 22, 19)):
    a = np.asarray(base, np.float32)
    t = np.array(tint, np.float32)
    k = mask[:, :, None] * strength
    return Image.fromarray(np.clip(a * (1 - k) + t * k, 0, 255).astype(np.uint8))


def halftone(im, strength=0.09, size=5.0):
    w, h = im.size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = math.radians(25)
    u = xx * math.cos(a) + yy * math.sin(a)
    v = -xx * math.sin(a) + yy * math.cos(a)
    dd = (np.cos(2 * math.pi * u / size) + np.cos(2 * math.pi * v / size)) * 0.25 + 0.5
    d = np.clip((dd - 0.55) * 4.0, 0, 1)
    arr = np.asarray(im, np.float32)
    lum = arr.mean(2, keepdims=True) / 255.0
    mask = np.clip(1 - np.abs(lum - 0.55) * 3.0, 0, 1)
    return Image.fromarray(np.clip(arr * (1 - d[:, :, None] * mask * strength), 0, 255).astype(np.uint8))


def render(path, w, lo, gamma, sat, bright, ncol, th, ink, dot):
    im = Image.open(path).convert("RGB")
    if im.width != w:
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    flat = flatten(im, 6)
    flat = tonal(flat, gamma, lo, 1.0)
    flat = ImageEnhance.Color(flat).enhance(sat)
    flat = ImageEnhance.Brightness(flat).enhance(bright)
    flat = ImageEnhance.Contrast(flat).enhance(1.05)
    flat = quant(flat, ncol)
    out = apply_ink(flat, edges(im, th), ink, tint=(38, 32, 28))
    out = halftone(out, dot, 5.0)
    a = np.asarray(out, np.float32)
    return Image.fromarray(np.clip(a * 0.965 + PAPER * 0.035, 0, 255).astype(np.uint8))


def make(path, w=1280, ncol=20, bright=1.04, th=50, ink=0.55, dot=0.07, key=None):
    cfg = TUNE.get(key, dict(sat=1.15, gamma=0.84))
    lo, hi = 0.02, 0.65
    best = None
    for _ in range(9):                       # 二分 lo，把均值逼到 TARGET
        mid = (lo + hi) / 2
        img = render(path, 480, mid, cfg["gamma"], cfg["sat"], bright, ncol, th, ink, dot)
        m = float(np.asarray(img, np.float32).mean())
        if best is None or abs(m - TARGET) < abs(best[0] - TARGET):
            best = (m, mid)
        if m < TARGET:
            lo = mid
        else:
            hi = mid
    return render(path, w, best[1], cfg["gamma"], cfg["sat"], bright, ncol, th, ink, dot)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "test"
    if mode == "test":
        ims = []
        for k, fn in MAP.items():
            im = make(os.path.join(SRC, fn), w=640, key=k)
            ims.append(im)
            print(k, "meanL=%.0f" % np.asarray(im, np.float32).mean())
        w, h = ims[0].size
        g = Image.new("RGB", (4 * w, 2 * h), (20, 20, 22))
        for i, im in enumerate(ims):
            g.paste(im, ((i % 4) * w, (i // 4) * h))
        out = os.path.join(ROOT, "_work", "anime_test", "v3_all.jpg")
        g.save(out, quality=90)
        print("saved", out, g.size)
    else:
        outdir = os.path.join(ROOT, "05_H5演示", "img_c")
        for k, fn in MAP.items():
            im = make(os.path.join(SRC, fn), w=1280, key=k)
            im.save(os.path.join(outdir, k + ".jpg"), quality=88, optimize=True, progressive=True)
            print("v3", k, "meanL=%.0f" % np.asarray(im, np.float32).mean(),
                  os.path.getsize(os.path.join(outdir, k + ".jpg")) // 1024, "KB")
