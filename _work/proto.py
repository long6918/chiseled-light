# -*- coding: utf-8 -*-
"""Plate prototype: photographic base -> scan overlay -> museum-label typography."""
import sys, json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)

W, H = 1920, 1080
SERIF = "C:/Windows/Fonts/NotoSerifSC-VF.ttf"
SANS = "C:/Windows/Fonts/NotoSansSC-VF.ttf"
SANS_B = "C:/Windows/Fonts/msyhbd.ttc"

def F(path, size, index=0):
    try:
        return ImageFont.truetype(path, size, index=index)
    except Exception:
        return ImageFont.load_default()

def draw_tracked(d, xy, text, font, fill, tracking=0):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=font, fill=fill)
        x += d.textlength(ch, font=font) + tracking

def fit_cover(img, w, h):
    iw, ih = img.size
    s = max(w / iw, h / ih)
    img = img.resize((int(iw * s + 0.5), int(ih * s + 0.5)), Image.LANCZOS)
    x = (img.width - w) // 2
    y = (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))

def scan_layer(img, color=(120, 235, 255), thr=48, strength=0.55):
    g = img.convert("L").filter(ImageFilter.GaussianBlur(1.0))
    e = g.filter(ImageFilter.FIND_EDGES)
    a = np.asarray(e, np.float32)
    a = np.clip((a - thr) / (255 - thr), 0, 1)
    a = (a ** 0.75)
    e2 = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))
    a2 = np.asarray(e2, np.float32) / 255.0
    lay = np.zeros((img.height, img.width, 3), np.float32)
    for i in range(3):
        lay[..., i] = a2 * color[i] * strength
    return lay

def grade(img, sat=0.85, contrast=0.20, lift=0.0, tint=(0.92, 0.99, 1.10)):
    a = np.asarray(img, np.float32) / 255.0
    s = a * a * (3 - 2 * a)
    a = a * (1 - contrast) + s * contrast
    lum = (0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2])[..., None]
    a = lum + (a - lum) * sat
    sh = np.clip(1 - lum * 1.8, 0, 1)
    a = a * (1 + (np.array(tint, np.float32) - 1) * sh * 0.7)
    a = a * (1 - lift) + lift
    return np.clip(a, 0, 1) * 255

def plate(src, no, title, sub, material, accent, out, dark=0.55):
    img = Image.open(src).convert("RGB")
    img = fit_cover(img, W, H)
    a = grade(img, sat=0.8, contrast=0.18)
    base = Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.UnsharpMask(2.0, 90, 3))
    sc = scan_layer(base, color=accent, thr=46, strength=0.5)
    comp = np.asarray(base, np.float32) + sc * (1 - np.asarray(base, np.float32) / 255.0)
    # darken overall + bottom gradient for type legibility
    comp = np.clip(comp * (1 - dark * 0.35), 0, 255)
    lay = Image.fromarray(comp.astype(np.uint8))
    grad = Image.new("L", (1, H), 0)
    gd = ImageDraw.Draw(grad)
    for y in range(H):
        t = max(0.0, (y - H * 0.45) / (H * 0.55))
        gd.point((0, y), fill=int(200 * (t ** 1.8)))
    grad = grad.resize((W, H))
    dark_layer = Image.new("RGB", (W, H), (8, 10, 14))
    lay = Image.composite(dark_layer, lay, grad.point(lambda v: int(v * 0.85)))
    d = ImageDraw.Draw(lay, "RGBA")

    # top-left series mark
    draw_tracked(d, (72, 62), "凿光  CHISELED LIGHT", F(SANS, 21), (235, 240, 245, 190), 5)
    d.line([(72, 100), (452, 100)], fill=(235, 240, 245, 70), width=1)
    draw_tracked(d, (72, 112), "广州浮雕 · 数字化转译系列", F(SANS, 19), (200, 210, 220, 140), 2)

    # bottom label
    y0 = H - 232
    d.line([(72, y0), (72 + 760, y0)], fill=(255, 255, 255, 60), width=1)
    d.text((72, y0 + 26), "NO.", font=F(SANS, 22), fill=(255, 255, 255, 150))
    d.text((122, y0 + 6), "%02d" % no, font=F(SERIF, 74), fill=(255, 255, 255, 240))
    d.text((72, y0 + 108), title, font=F(SERIF, 52), fill=(255, 255, 255, 245))
    d.text((72, y0 + 178), sub, font=F(SANS, 25), fill=(225, 232, 240, 205))
    label = material
    d.text((72 + d.textlength(title, font=F(SERIF, 52)) + 30, y0 + 128), label,
           font=F(SANS, 19), fill=(190, 210, 225, 160))
    # accent tick
    d.rectangle([72 - 0, y0 - 34, 132, y0 - 29], fill=(accent[0], accent[1], accent[2], 230))
    lay.save(out, quality=94, subsampling=1)
    print("saved", out)

if __name__ == "__main__":
    plate("_work/gen/t_c.jpg", 2, "刻线里的光尘", "祠堂墙面砖雕花鸟，刻线渗出数字光粒子",
          "青砖 · 挂线砖雕", (110, 226, 255), "_work/proto_plate.jpg")
