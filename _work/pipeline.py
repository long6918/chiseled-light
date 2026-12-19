# -*- coding: utf-8 -*-
"""Post-production pipeline: watermark patch -> upscale -> grade -> procedural light particles
   -> grain/vignette -> export clean 1920x1080 + labelled submission copy."""
import sys, os, json, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont

sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)

W, H = 1920, 1080
FONT_MSYH = "C:/Windows/Fonts/msyh.ttc"
FONT_SONG = "C:/Windows/Fonts/simsun.ttc"

def font(path, size, index=0):
    try:
        return ImageFont.truetype(path, size, index=index)
    except Exception:
        return ImageFont.load_default()

# ---------------------------------------------------------------- watermark
def patch_corner(img, box_w=300, box_h=72, margin=6):
    """Mirror-copy a clean block over the generator watermark in the bottom-right corner."""
    w, h = img.size
    x0, y0 = w - box_w - margin, h - box_h - margin
    src = img.crop((x0 - box_w - 30, y0, x0 - 30, y0 + box_h)).transpose(Image.FLIP_LEFT_RIGHT)
    mask = Image.new("L", (box_w, box_h), 255)
    # feather the left/upper seams
    md = ImageDraw.Draw(mask)
    for i in range(24):
        md.line([(i, 0), (i, box_h)], fill=int(255 * i / 24))
    for i in range(16):
        md.line([(0, i), (box_w, i)], fill=int(255 * i / 16))
    img.paste(src, (x0, y0), mask)
    return img

# ---------------------------------------------------------------- grading
def smoothstep(t):
    return t * t * (3 - 2 * t)

def grade(arr, sat=1.06, contrast=0.16, shadow_tint=(0.94, 1.0, 1.10), high_tint=(1.07, 1.0, 0.93)):
    a = arr.astype(np.float32) / 255.0
    # S-curve contrast around 0.5
    s = smoothstep(np.clip(a, 0, 1))
    a = a * (1 - contrast) + s * contrast
    # split toning by luminance
    lum = (0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2])[..., None]
    sh = np.clip(1.0 - lum * 2.0, 0, 1)
    hi = np.clip(lum * 2.0 - 1.0, 0, 1)
    a = a * (1 + (np.array(shadow_tint, np.float32) - 1) * sh * 0.85)
    a = a * (1 + (np.array(high_tint, np.float32) - 1) * hi * 0.85)
    # saturation
    lum2 = (0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2])[..., None]
    a = lum2 + (a - lum2) * sat
    return np.clip(a, 0, 1) * 255.0

# ---------------------------------------------------------------- particles
def radial_sprite(r, color, power=2.2):
    size = r * 2 + 1
    y, x = np.mgrid[0:size, 0:size]
    d = np.sqrt((x - r) ** 2 + (y - r) ** 2) / r
    alpha = np.clip(1 - d, 0, 1) ** power
    sp = np.zeros((size, size, 4), np.float32)
    sp[..., 0] = color[0]
    sp[..., 1] = color[1]
    sp[..., 2] = color[2]
    sp[..., 3] = alpha * 255
    return sp

def add_particles(base, gray, count, accent, accent2, rng, strength=1.0):
    h, w = gray.shape
    gy, gx = np.gradient(gray.astype(np.float32))
    mag = np.hypot(gx, gy)
    mag = mag / (mag.max() + 1e-6)
    # candidate pixels: strong edges, mid-dark areas (carved grooves) preferred
    thr = np.percentile(mag, 99.2)
    ys, xs = np.where(mag > thr)
    if len(xs) == 0:
        return base
    order = rng.permutation(len(xs))[:count]
    layer = np.zeros((h, w, 4), np.float32)
    for i in order:
        x, y = int(xs[i]), int(ys[i])
        r = int(rng.choice([2, 3, 3, 4, 5, 7]))
        col = accent if rng.random() > 0.3 else accent2
        sp = radial_sprite(r, col, 2.4)
        x0, y0 = x - r, y - r
        x1, y1 = x0 + sp.shape[1], y0 + sp.shape[0]
        sx0, sy0 = max(0, -x0), max(0, -y0)
        dx0, dy0 = max(0, x0), max(0, y0)
        dx1, dy1 = min(w, x1), min(h, y1)
        if dx1 <= dx0 or dy1 <= dy0:
            continue
        sub = sp[sy0:sy0 + (dy1 - dy0), sx0:sx0 + (dx1 - dx0)]
        dst = layer[dy0:dy1, dx0:dx1]
        a = (sub[..., 3:4] / 255.0) * strength
        dst[..., :3] = dst[..., :3] + sub[..., :3] * a
        dst[..., 3:4] = np.clip(dst[..., 3:4] + sub[..., 3:4] * strength, 0, 255)
    # a few rising trails
    for _ in range(14):
        x = rng.integers(0, w); y = rng.integers(int(h * 0.25), h)
        steps = rng.integers(40, 110)
        dx = rng.normal(0, 0.7); dy = -rng.uniform(0.8, 2.2)
        alpha = rng.uniform(0.5, 1.0)
        for k in range(steps):
            xi, yi = int(x), int(y)
            if 0 <= xi < w and 0 <= yi < h:
                r = 1 if k % 3 else 2
                a = alpha * (1 - k / steps) ** 2
                yy, xx = np.mgrid[max(0, yi - r):min(h, yi + r + 1), max(0, xi - r):min(w, xi + r + 1)]
                d = np.sqrt((xx - x) ** 2 + (yy - y) ** 2)
                fall = np.clip(1 - d / (r + 0.6), 0, 1)
                layer[yy, xx, :3] += np.array(accent, np.float32) * fall[..., None] * a * 1.1
                layer[yy, xx, 3] = np.clip(layer[yy, xx, 3] + fall * a * 255, 0, 255)
            x += dx + rng.normal(0, 0.15); y += dy
    # bloom
    pil = Image.fromarray(np.clip(layer, 0, 255).astype(np.uint8), "RGBA")
    bloom = pil.filter(ImageFilter.GaussianBlur(9))
    comp = Image.alpha_composite(Image.alpha_composite(base.convert("RGBA"), bloom), pil)
    return comp.convert("RGB")

# ---------------------------------------------------------------- finish
def grain_and_vignette(img, rng, grain=4.0, vig=0.28):
    a = np.asarray(img, np.float32)
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    cx, cy = w / 2, h / 2
    d = np.sqrt(((xx - cx) / (w * 0.62)) ** 2 + ((yy - cy) / (h * 0.62)) ** 2)
    mask = np.clip(1 - vig * np.clip(d - 0.55, 0, 2) ** 1.5, 0, 1)[..., None]
    a = a * mask
    a = a + rng.normal(0, grain, (h, w, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def label_ai(img, no, total=8):
    """Mandatory visible 'AI生成' mark: glyph height >= 2.8% of the short side (>=31px)."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    fs = 34
    f = font(FONT_MSYH, fs)
    text = "AI生成  AI-GENERATED"
    tw = d.textlength(text, font=f)
    pad = 18
    x1, y1 = img.size[0] - 48, img.size[1] - 52
    x0, y0 = x1 - tw - pad, y1 - fs - pad * 0.5
    d.rounded_rectangle([x0 - 6, y0 - 6, x1 + 6, y1 + 6], radius=8, fill=(0, 0, 0, 96))
    d.text((x0, y0), text, font=f, fill=(255, 255, 255, 216))
    return Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")

# ---------------------------------------------------------------- main
def process(sc, rng):
    raw = Image.open(sc["out"]).convert("RGB")
    raw = patch_corner(raw)
    up = raw.resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2.2, percent=105, threshold=3))
    arr = np.asarray(up).astype(np.float32)
    sat = 1.22 if sc["no"] in (5,) else 1.05
    arr = grade(arr, sat=sat, contrast=0.18 if sc["no"] != 4 else 0.22)
    base = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    gray = np.asarray(base.convert("L"))
    out = add_particles(base, gray, sc["particles"], sc["accent"], sc["accent2"], rng,
                        strength=1.0 if sc["no"] not in (6,) else 0.8)
    out = grain_and_vignette(out, rng, grain=3.6, vig=0.30 if sc["no"] in (4, 8) else 0.24)
    return out

if __name__ == "__main__":
    spec = json.load(open("_work/spec_final.json", encoding="utf-8"))
    only = sys.argv[1:] or None
    os.makedirs("01_作品", exist_ok=True)
    os.makedirs("01_作品/送审版_带AI标识", exist_ok=True)
    for sc in spec["scenes"]:
        if only and sc["id"] not in only:
            continue
        if not os.path.exists(sc["out"]):
            print(sc["id"], "raw missing"); continue
        rng = np.random.default_rng(1000 + sc["no"])
        img = process(sc, rng)
        clean = "01_作品/%02d_%s.jpg" % (sc["no"], sc["title"])
        img.save(clean, quality=94, subsampling=1, dpi=(300, 300))
        lab = label_ai(img, sc["no"])
        labp = "01_作品/送审版_带AI标识/%02d_%s_AI标识.jpg" % (sc["no"], sc["title"])
        lab.save(labp, quality=94, subsampling=1, dpi=(300, 300))
        print(sc["id"], "->", clean)
