# -*- coding: utf-8 -*-
"""《凿光》八幅 → 明亮·暖调·网点的漫画分格底图。

不做“把照片画成线稿”（浮雕细节太密，减色必糊），只做三件事：
①把夜提成纸；②把色收成平涂；③叠网点与轻墨线。
漫画感主要由版面承担（纸底、墨框、对话框），图片只要“亮、平、有网”即可。
"""
import os, sys, math
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.path.join(ROOT, "01_作品", "无字版")
MAP = {"01": "01_屋脊上的光.jpg", "02": "02_刻线里的光尘.jpg", "03": "03_木纹电路.jpg",
       "04": "04_石狮的裂缝.jpg", "05": "05_鳌鱼与宝珠.jpg", "06": "06_门里的天际线.jpg",
       "07": "07_CBD 下的长卷.jpg", "08": "08_剥落，升向广州塔.jpg"}

PAPER = np.array([250, 244, 230], np.float32)


def curve(im, gamma=0.55, lo=0.30, hi=1.02, warm=0.10):
    """把 0—255 重映射到 lo—255，暗部抬到暖灰，不压成黑。"""
    a = np.asarray(im, np.float32) / 255.0
    x = np.clip(a ** gamma, 0, 1)
    x = lo + x * (hi - lo)
    x = np.clip(x, 0, 1)
    a = x * 255.0
    a = a * (1 - warm) + PAPER[None, None, :] * warm
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def soft_posterize(im, levels=7):
    """软量化：保留过渡，但把细节压成块。"""
    a = np.asarray(im, np.float32) / 255.0
    q = np.round(a * (levels - 1)) / (levels - 1)
    a = a * 0.35 + q * 0.65
    return Image.fromarray((a * 255).astype(np.uint8))


def halftone(im, size=4.4, angle=26, strength=0.34):
    w, h = im.size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = math.radians(angle)
    u = xx * math.cos(a) + yy * math.sin(a)
    v = -xx * math.sin(a) + yy * math.cos(a)
    d = (np.cos(2 * math.pi * u / size) + np.cos(2 * math.pi * v / size)) * 0.25 + 0.5
    d = np.clip((d - 0.5) * 3.2, 0, 1)
    arr = np.asarray(im, np.float32)
    lum = arr.mean(2, keepdims=True) / 255.0
    mask = np.clip(1 - np.abs(lum - 0.5) * 2.4, 0, 1)      # 只在中调出网
    return Image.fromarray(np.clip(arr * (1 - d[:, :, None] * mask * strength), 0, 255).astype(np.uint8))


def light_ink(im, thresh=52, strength=0.55):
    g = np.asarray(im.filter(ImageFilter.GaussianBlur(1.0)), np.float32).mean(2)
    gx = np.zeros_like(g); gy = np.zeros_like(g)
    gx[:, 1:-1] = g[:, 2:] - g[:, :-2]
    gy[1:-1, :] = g[2:, :] - g[:-2, :]
    m = np.clip(np.sqrt(gx * gx + gy * gy) / thresh, 0, 1) ** 1.2
    arr = np.asarray(im, np.float32)
    return Image.fromarray(np.clip(arr * (1 - m[:, :, None] * strength), 0, 255).astype(np.uint8))


def make(path, w=1280, gamma=0.52, lo=0.26, sat=1.30, bright=1.16,
         levels=7, dot=0.34, ink=0.55, warm=0.10):
    im = Image.open(path).convert("RGB")
    if im.width != w:
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im = im.filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(0.9))
    im = curve(im, gamma, lo, 1.02, warm)
    im = ImageEnhance.Color(im).enhance(sat)
    im = ImageEnhance.Brightness(im).enhance(bright)
    im = soft_posterize(im, levels)
    im = light_ink(im, 54, ink)
    im = halftone(im, 4.4, 26, dot)
    return im


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "test"
    if mode == "test":
        vs = [make(os.path.join(SRC, MAP[k])) for k in ("01", "04", "06", "08")]
        w, h = vs[0].size
        g = Image.new("RGB", (2 * w, 2 * h), (250, 244, 230))
        for i, v in enumerate(vs):
            g.paste(v, ((i % 2) * w, (i // 2) * h))
        out = os.path.join(ROOT, "_work", "comic_test", "grid04.jpg")
        g.resize((g.width // 2, g.height // 2), Image.LANCZOS).save(out, quality=90)
        print("ok", out)
    else:
        outdir = os.path.join(ROOT, "05_H5演示", "img_c")
        os.makedirs(outdir, exist_ok=True)
        for k, fn in MAP.items():
            im = make(os.path.join(SRC, fn))
            dst = os.path.join(outdir, k + ".jpg")
            im.save(dst, quality=86, optimize=True, progressive=True)
            arr = np.asarray(im, np.float32)
            print("comic", k, im.size, "meanL=%.0f" % arr.mean(), os.path.getsize(dst) // 1024, "KB")
