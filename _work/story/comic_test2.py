# -*- coding: utf-8 -*-
"""漫画化·方向测试。"""
import os, sys, math
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.path.join(ROOT, "01_作品", "无字版", "01_屋脊上的光.jpg")
OUT = os.path.join(ROOT, "_work", "comic_test")

PAPER = np.array([250, 244, 231], np.float32)
INK = np.array([26, 22, 20], np.float32)
VERM = np.array([196, 62, 42], np.float32)
INDI = np.array([32, 72, 106], np.float32)
GOLD = np.array([201, 162, 39], np.float32)


def load():
    im = Image.open(SRC).convert("RGB")
    return im.resize((1024, 576), Image.LANCZOS)


def flatten(im, med=9, blur=1.4):
    return im.filter(ImageFilter.MedianFilter(med)).filter(ImageFilter.GaussianBlur(blur))


def tone(a, gamma=0.55, black=0.04, white=0.98):
    x = (a / 255.0 - black) / (white - black)
    x = np.clip(x, 0, 1) ** gamma
    return x * 255


def posterize(im, levels=5):
    a = np.asarray(im, np.float32) / 255.0
    a = np.round(a * (levels - 1)) / (levels - 1)
    return Image.fromarray((a * 255).astype(np.uint8))


def edge_mask(im, thresh=30, soft=1.2):
    g = np.asarray(im.filter(ImageFilter.GaussianBlur(0.8)), np.float32).mean(2)
    gx = np.zeros_like(g); gy = np.zeros_like(g)
    gx[:, 1:-1] = g[:, 2:] - g[:, :-2]
    gy[1:-1, :] = g[2:, :] - g[:-2, :]
    m = np.sqrt(gx * gx + gy * gy) / thresh
    m = np.clip(m, 0, 1) ** soft
    m = np.maximum.reduce([np.roll(m, k, ax) for k in (-1, 0, 1) for ax in (0, 1)])
    return np.clip(m, 0, 1)


def add_ink(im, mask, strength=1.0):
    a = np.asarray(im, np.float32)
    k = 1.0 - mask[:, :, None] * strength
    return Image.fromarray(np.clip(a * k, 0, 255).astype(np.uint8))


def screen_dots(w, h, size=4.0, angle=30, cover=0.0):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = math.radians(angle)
    u = xx * math.cos(a) + yy * math.sin(a)
    v = -xx * math.sin(a) + yy * math.cos(a)
    d = (np.cos(2 * math.pi * u / size) + np.cos(2 * math.pi * v / size)) * 0.25 + 0.5
    return np.clip((d - (0.5 + cover)) * 3.4, 0, 1)


def duotone(im, dark, light=PAPER, levels=3, heavy=True):
    g = np.asarray(im.convert("L"), np.float32) / 255.0
    g = np.clip((g - 0.06) / 0.9, 0, 1) ** 0.7
    g = np.round(g * (levels - 1)) / (levels - 1)
    t = g[:, :, None]
    return Image.fromarray((dark[None, None, :] * (1 - t) + light[None, None, :] * t).astype(np.uint8))


def halftone_shade(im, dark, size=4.2, angle=30, strength=0.55):
    """暗部用网点表现，模拟单色漫画的网屏。"""
    g = np.asarray(im.convert("L"), np.float32) / 255.0
    w, h = im.size
    dots = screen_dots(w, h, size, angle, cover=0.42)
    shade = np.clip((1 - g) * 1.5, 0, 1) * dots
    base = np.asarray(im, np.float32)
    out = base * (1 - shade[:, :, None] * strength) + dark[None, None, :] * shade[:, :, None] * strength
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def paper_mix(im, amt=0.10):
    a = np.asarray(im, np.float32)
    return Image.fromarray(np.clip(a * (1 - amt) + PAPER * amt, 0, 255).astype(np.uint8))


# ---------------------------------------------------------------- 四种方向
def va_cel():
    im = flatten(load(), 9, 1.2)
    a = tone(np.asarray(im, np.float32), 0.62, 0.03)
    im = Image.fromarray(a.astype(np.uint8))
    # 提饱和
    hsv = im.convert("HSV"); h, s, v = hsv.split()
    s = s.point(lambda x: min(255, int(x * 1.55)))
    v = v.point(lambda x: min(255, int(x * 1.12)))
    im = Image.merge("HSV", (h, s, v)).convert("RGB")
    im = posterize(im, 5)
    im = add_ink(im, edge_mask(im, 26, 1.0), 1.0)
    return paper_mix(im, 0.06)


def vb_verm():
    im = flatten(load(), 7, 1.0)
    im = duotone(im, VERM)
    im = halftone_shade(im, INK, 4.4, 32, 0.6)
    im = add_ink(im, edge_mask(im, 30, 1.1), 0.9)
    return paper_mix(im, 0.04)


def vc_indigo():
    im = flatten(load(), 7, 1.0)
    im = duotone(im, INDI)
    im = halftone_shade(im, INK, 4.0, 45, 0.7)
    im = add_ink(im, edge_mask(im, 28, 1.1), 0.95)
    return paper_mix(im, 0.05)


def vd_twoink():
    """双色：暗部走靛青，亮部走朱红 + 金，网点过渡。"""
    im = flatten(load(), 9, 1.2)
    g = np.asarray(im.convert("L"), np.float32) / 255.0
    g = np.clip((g - 0.05) / 0.92, 0, 1) ** 0.62
    tt = np.round(g * 3) / 3
    t = tt[:, :, None]
    # 暗→靛青深，中→朱红，亮→纸
    lo = INDI * 0.55 + INK * 0.45
    mid = VERM
    art = np.where(t < 0.34, lo[None, None, :] * (1 - t * 2.4) + mid[None, None, :] * (t * 2.4),
                   mid[None, None, :] * (1 - (t - 0.34) * 1.6) + PAPER[None, None, :] * ((t - 0.34) * 1.6))
    out = Image.fromarray(np.clip(art, 0, 255).astype(np.uint8))
    out = halftone_shade(out, INK, 4.4, 30, 0.42)
    out = add_ink(out, edge_mask(out, 24, 0.95), 1.0)
    return paper_mix(out, 0.03)


if __name__ == "__main__":
    vs = [va_cel(), vb_verm(), vc_indigo(), vd_twoink()]
    w, h = vs[0].size
    g = Image.new("RGB", (2 * w, 2 * h), (30, 30, 32))
    for i, v in enumerate(vs):
        g.paste(v, ((i % 2) * w, (i // 2) * h))
    g.save(os.path.join(OUT, "grid02.jpg"), quality=90)
    print("ok", g.size)
