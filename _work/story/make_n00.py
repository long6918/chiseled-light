# -*- coding: utf-8 -*-
"""N00 扉页 v3：浅网点天光 + 朱红朝日 + 一条薄墨脊，下半留纸给标题。"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "05_H5演示", "img_c", "00.jpg")

W, H = 960, 760
PAPER = (246, 239, 224)
INK = (24, 22, 19)
RED = (196, 64, 46)
GOLD = (200, 162, 50)
S = 2
w, h = W * S, H * S


def dots_layer(dens, step=8 * S):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = (xx % step) - step / 2
    v = (yy % step) - step / 2
    r = np.sqrt(u * u + v * v)
    return np.clip((step * 0.47 * np.sqrt(np.clip(dens, 0, 1)) - r) / (S * 1.15), 0, 1)


def sky(img, cx=0.72, cy=0.26, strength=0.34):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx = xx / w - cx
    dy = (yy / h - cy) * (h / w)
    dist = np.sqrt(dx * dx + dy * dy)
    dens = np.clip((0.54 - dist) * 2.4, 0, 1) ** 1.9
    a = (dots_layer(dens) * strength)[:, :, None]
    arr = np.asarray(img, np.float32)
    return Image.fromarray((arr * (1 - a) + np.array(INK, np.float32) * a).astype(np.uint8))


def disc(img, cx, cy, rad, color, soft=0.7):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / rad
    dens = np.clip((dist - 0.42) / 0.58, 0, 1) ** 1.3
    dotm = dots_layer(dens, 6 * S)
    inside = (dist <= 1.0).astype(np.float32)
    m = (inside * (1 - dotm * soft))[:, :, None]
    la = np.asarray(Image.new("RGB", (w, h), color), np.float32)
    pa = np.asarray(img, np.float32)
    return Image.fromarray((la * m + pa * (1 - m)).astype(np.uint8))


def ridge(img):
    d = ImageDraw.Draw(img)
    top = h * 0.795
    thick = h * 0.048
    n = 60

    def ytop(x):
        t = x / w
        sag = math.sin(t * math.pi) * 0.010 * h
        lift = 0.0
        if t < .14:
            lift = (0.14 - t) / .14 * 0.055 * h
        if t > .86:
            lift = (t - .86) / .14 * 0.085 * h
        return top + sag - lift

    up = [(w * i / n, ytop(w * i / n)) for i in range(n + 1)]
    dn = [(x, y + thick) for x, y in reversed(up)]
    d.polygon(up + dn, fill=INK)

    for t, sc in [(0.24, .9), (0.37, .75), (0.50, 1.05), (0.63, .8), (0.76, .95)]:
        x = w * t
        y = ytop(x)
        hh = 26 * sc * S
        ww = 9 * sc * S
        d.polygon([(x - ww, y + 2 * S), (x - ww * .45, y - hh * .72),
                   (x, y - hh), (x + ww * .45, y - hh * .72),
                   (x + ww, y + 2 * S)], fill=INK)
    return img


img = Image.new("RGB", (w, h), PAPER)
img = sky(img, 0.70, 0.24, 0.17)
img = disc(img, int(w * 0.705), int(h * 0.245), int(w * 0.135), RED, 0.72)
img = disc(img, int(w * 0.828), int(h * 0.155), int(w * 0.042), GOLD, 0.5)
img = ridge(img)
img = img.filter(ImageFilter.GaussianBlur(0.3))

arr = np.asarray(img, np.float32)
rng = np.random.default_rng(11)
img = Image.fromarray(np.clip(arr + rng.normal(0, 2.6, (h, w, 1)), 0, 255).astype(np.uint8))
img = img.resize((W, H), Image.LANCZOS)
img.save(OUT, quality=88, optimize=True, progressive=True)
print("saved", OUT, os.path.getsize(OUT) // 1024, "KB", img.size,
      "meanL=%.0f" % np.asarray(img, np.float32).mean())
