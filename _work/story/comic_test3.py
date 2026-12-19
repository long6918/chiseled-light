# -*- coding: utf-8 -*-
"""漫画化·固定色板测试。"""
import os, sys, math
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.path.join(ROOT, "01_作品", "无字版", "01_屋脊上的光.jpg")
OUT = os.path.join(ROOT, "_work", "comic_test")

# 漫画色板：纸白 → 沙 → 金 → 朱红 → 青 → 靛 → 墨
PAL = [
    (250, 245, 232),  # 纸
    (236, 214, 176),  # 沙
    (226, 176, 96),   # 藤黄
    (201, 162, 39),   # 金
    (196, 78, 52),    # 朱红
    (150, 52, 44),    # 赭
    (58, 118, 112),   # 青绿
    (44, 78, 104),    # 靛
    (28, 24, 22),     # 墨
]
PAPER = np.array([250, 245, 232], np.float32)


def load(w=1024):
    im = Image.open(SRC).convert("RGB")
    return im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)


def lift(im, gamma=0.5, black=0.03, paper=0.35):
    a = np.asarray(im, np.float32)
    x = np.clip((a / 255.0 - black) / (1 - black), 0, 1) ** gamma
    a = x * 255
    # 向纸色靠，压掉“夜景”
    a = a * (1 - paper) + PAPER[None, None, :] * paper * (1 - x)  # 只提暗部
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def to_palette(im, pal, dither=Image.Dither.NONE):
    p = Image.new("P", (1, 1))
    flat = []
    for c in pal:
        flat += list(c)
    flat += [0] * (768 - len(flat))
    p.putpalette(flat)
    return im.quantize(palette=p, dither=dither).convert("RGB")


def edge(im, thresh=24, soft=1.0, grow=1):
    g = np.asarray(im.filter(ImageFilter.GaussianBlur(0.9)), np.float32).mean(2)
    gx = np.zeros_like(g); gy = np.zeros_like(g)
    gx[:, 1:-1] = g[:, 2:] - g[:, :-2]
    gy[1:-1, :] = g[2:, :] - g[:-2, :]
    m = np.clip(np.sqrt(gx * gx + gy * gy) / thresh, 0, 1) ** soft
    if grow:
        m = np.maximum.reduce([np.roll(m, k, ax) for k in (-1, 0, 1) for ax in (0, 1)])
    return np.clip(m, 0, 1)


def ink(im, mask, strength=0.94):
    a = np.asarray(im, np.float32)
    return Image.fromarray(np.clip(a * (1 - mask[:, :, None] * strength), 0, 255).astype(np.uint8))


def dots(im, size=4.6, angle=28, strength=0.30):
    w, h = im.size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = math.radians(angle)
    u = xx * math.cos(a) + yy * math.sin(a)
    v = -xx * math.sin(a) + yy * math.cos(a)
    d = (np.cos(2 * math.pi * u / size) + np.cos(2 * math.pi * v / size)) * 0.25 + 0.5
    d = np.clip((d - 0.52) * 3.6, 0, 1)
    arr = np.asarray(im, np.float32)
    lum = arr.mean(2, keepdims=True) / 255.0
    mask = np.clip(1 - np.abs(lum - 0.42) * 2.2, 0, 1)
    return Image.fromarray(np.clip(arr * (1 - d[:, :, None] * mask * strength), 0, 255).astype(np.uint8))


def build(gamma=0.5, paper=0.35, n=9, med=7, blur=1.1, th=24, dot=0.30, dither=False):
    im = load()
    im = im.filter(ImageFilter.MedianFilter(med)).filter(ImageFilter.GaussianBlur(blur))
    im = lift(im, gamma, 0.03, paper)
    # 提饱和再映射
    hsv = im.convert("HSV"); h, s, v = hsv.split()
    s = s.point(lambda x: min(255, int(x * 1.5)))
    im = Image.merge("HSV", (h, s, v)).convert("RGB")
    im = to_palette(im, PAL[:n], Image.Dither.FLOYDSTEINBERG if dither else Image.Dither.NONE)
    im = ink(im, edge(im, th, 1.0), 0.94)
    im = dots(im, 4.6, 28, dot)
    return im


if __name__ == "__main__":
    vs = [
        build(gamma=0.46, paper=0.42, n=9, med=7, blur=1.1, th=22, dot=0.26),
        build(gamma=0.52, paper=0.34, n=8, med=9, blur=1.4, th=26, dot=0.34),
        build(gamma=0.40, paper=0.50, n=9, med=5, blur=0.8, th=20, dot=0.18),
        build(gamma=0.58, paper=0.22, n=9, med=11, blur=1.8, th=30, dot=0.40, dither=True),
    ]
    w, h = vs[0].size
    g = Image.new("RGB", (2 * w, 2 * h), (30, 30, 32))
    for i, v in enumerate(vs):
        g.paste(v, ((i % 2) * w, (i // 2) * h))
    g.save(os.path.join(OUT, "grid03.jpg"), quality=90)
    print("ok", g.size)
