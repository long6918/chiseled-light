# -*- coding: utf-8 -*-
"""Final renderer: patch -> upscale -> grade -> edge particles -> plate typography -> EXIF."""
import sys, os, json, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)

W, H = 1920, 1080
SERIF = "C:/Windows/Fonts/NotoSerifSC-VF.ttf"
SANS = "C:/Windows/Fonts/NotoSansSC-VF.ttf"


def F(path, size, index=0):
    try:
        return ImageFont.truetype(path, size, index=index)
    except Exception:
        return ImageFont.load_default()


def tracked(d, xy, text, font, fill, tracking=0):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=font, fill=fill)
        x += d.textlength(ch, font=font) + tracking
    return x


def patch_corner(img, bw=196, bh=30, margin=6):
    """Mirror-copy a clean block over the generator watermark (bottom-right)."""
    w, h = img.size
    x0, y0 = w - bw - margin, h - bh - margin
    src = img.crop((x0 - bw - 24, y0, x0 - 24, y0 + bh)).transpose(Image.FLIP_LEFT_RIGHT)
    mask = Image.new("L", (bw, bh), 255)
    md = ImageDraw.Draw(mask)
    for i in range(18):
        md.line([(i, 0), (i, bh)], fill=int(255 * (i / 18) ** 0.9))
    for i in range(10):
        md.line([(0, i), (bw, i)], fill=int(255 * (i / 10) ** 0.9))
    img.paste(src, (x0, y0), mask)
    # blend the seam only along the left/top edges of the patch
    reg = img.crop((x0, y0, x0 + 30, y0 + bh)).filter(ImageFilter.GaussianBlur(2.0))
    img.paste(reg, (x0, y0))
    return img


def grade(img, sat=1.04, contrast=0.16, lift=0.004, tint=(0.93, 0.99, 1.09)):
    a = np.asarray(img, np.float32) / 255.0
    s = a * a * (3 - 2 * a)
    a = a * (1 - contrast) + s * contrast
    lum = (0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2])[..., None]
    a = lum + (a - lum) * sat
    sh = np.clip(1 - lum * 1.7, 0, 1)
    a = a * (1 + (np.array(tint, np.float32) - 1) * sh * 0.65)
    a = a * (1 - lift) + lift
    return np.clip(a, 0, 1) * 255


def scan_lines(img, color=(120, 230, 255), thr=52, strength=0.42):
    g = img.convert("L").filter(ImageFilter.GaussianBlur(1.1))
    e = g.filter(ImageFilter.FIND_EDGES)
    a = np.asarray(e, np.float32)
    a = np.clip((a - thr) / (255 - thr), 0, 1) ** 0.7
    e2 = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))
    a2 = np.asarray(e2, np.float32) / 255.0
    lay = np.zeros((img.height, img.width, 3), np.float32)
    for i in range(3):
        lay[..., i] = a2 * color[i] * strength
    return lay


def sprite(r, color, power=2.6):
    size = r * 2 + 1
    y, x = np.mgrid[0:size, 0:size]
    d = np.sqrt((x - r) ** 2 + (y - r) ** 2) / r
    alpha = np.clip(1 - d, 0, 1) ** power
    sp = np.zeros((size, size, 4), np.float32)
    sp[..., 0], sp[..., 1], sp[..., 2] = color
    sp[..., 3] = alpha * 255
    return sp


def add_particles(base, count, accent, rng, strength=1.0):
    gray = np.asarray(base.convert("L"), np.float32)
    gy, gx = np.gradient(gray)
    mag = np.hypot(gx, gy)
    mag /= (mag.max() + 1e-6)
    thr = np.percentile(mag, 99.3)
    ys, xs = np.where(mag > thr)
    if len(xs) == 0:
        return base
    idx = rng.permutation(len(xs))[:count]
    layer = np.zeros((H, W, 4), np.float32)
    sprites = {r: sprite(r, accent) for r in (2, 3, 4, 6, 9)}
    for i in idx:
        x, y = int(xs[i]), int(ys[i])
        r = int(rng.choice([2, 3, 3, 3, 4, 6], p=[0.28, 0.30, 0.18, 0.12, 0.08, 0.04]))
        sp = sprites[r]
        x0, y0 = x - r, y - r
        dx0, dy0 = max(0, x0), max(0, y0)
        dx1, dy1 = min(W, x0 + sp.shape[1]), min(H, y0 + sp.shape[0])
        if dx1 <= dx0 or dy1 <= dy0:
            continue
        sub = sp[dy0 - y0:dy1 - y0, dx0 - x0:dx1 - x0]
        a = (sub[..., 3:4] / 255.0) * strength * rng.uniform(0.35, 1.0)
        dst = layer[dy0:dy1, dx0:dx1]
        dst[..., :3] += sub[..., :3] * a
        dst[..., 3:4] = np.clip(dst[..., 3:4] + sub[..., 3:4] * strength, 0, 255)
    # drifting motes (short, soft)
    for _ in range(240):
        x = rng.integers(0, W); y = rng.integers(0, H)
        r = int(rng.integers(1, 3))
        a = rng.uniform(0.15, 0.6) ** 2
        yy, xx = np.mgrid[max(0, y - r):min(H, y + r + 1), max(0, x - r):min(W, x + r + 1)]
        fall = np.clip(1 - np.hypot(xx - x, yy - y) / (r + 0.8), 0, 1)
        layer[yy, xx, :3] += np.array(accent, np.float32) * fall[..., None] * a
        layer[yy, xx, 3] = np.clip(layer[yy, xx, 3] + fall * a * 200, 0, 255)
    pil = Image.fromarray(np.clip(layer, 0, 255).astype(np.uint8), "RGBA")
    bloom = pil.filter(ImageFilter.GaussianBlur(12))
    out = Image.alpha_composite(Image.alpha_composite(base.convert("RGBA"), bloom), pil)
    return out.convert("RGB")


def finish(img, rng, grain=3.4, vig=0.22):
    a = np.asarray(img, np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - W / 2) / (W * 0.78)) ** 2 + ((yy - H / 2) / (H * 0.78)) ** 2)
    mask = np.clip(1 - vig * np.clip(d - 0.45, 0, 2) ** 1.4, 0, 1)[..., None]
    a = a * mask + rng.normal(0, grain, (H, W, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def typography(lay, sc):
    accent = tuple(sc["accent"])
    d = ImageDraw.Draw(lay, "RGBA")
    # top scrim
    top = Image.new("RGBA", (W, 260), (0, 0, 0, 0))
    td = ImageDraw.Draw(top)
    for y in range(260):
        td.line([(0, y), (W, y)], fill=(6, 8, 11, int(120 * (1 - y / 260) ** 1.5)))
    lay.alpha_composite(top, (0, 0)) if isinstance(lay, Image.Image) and lay.mode == "RGBA" else None
    d = ImageDraw.Draw(lay, "RGBA")
    tracked(d, (72, 58), "凿光", F(SERIF, 26), (240, 244, 248, 235), 6)
    tracked(d, (150, 66), "CHISELED LIGHT", F(SANS, 15), (225, 233, 240, 185), 5)
    d.line([(72, 104), (438, 104)], fill=(235, 240, 245, 60), width=1)
    tracked(d, (72, 114), "广州浮雕 · 数字化转译系列", F(SANS, 16), (205, 215, 225, 165), 2)

    # bottom scrim
    bot = Image.new("RGBA", (W, 420), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bot)
    for y in range(420):
        bd.line([(0, y), (W, y)], fill=(6, 8, 11, int(215 * (y / 420) ** 1.9)))
    lay.alpha_composite(bot, (0, H - 420))
    d = ImageDraw.Draw(lay, "RGBA")

    y0 = H - 196
    d.rectangle([72, y0 - 34, 120, y0 - 30], fill=(accent[0], accent[1], accent[2], 235))
    tracked(d, (72, y0 - 22), "NO.%02d / 08" % sc["no"], F(SANS, 17), (235, 242, 248, 175), 3)
    d.text((70, y0 + 12), sc["title"], font=F(SERIF, 50), fill=(255, 255, 255, 246))
    tw = d.textlength(sc["title"], font=F(SERIF, 50))
    tracked(d, (78 + tw, y0 + 38), sc["material"], F(SANS, 16), (198, 214, 226, 180), 1)
    d.text((72, y0 + 84), sc["sub"], font=F(SANS, 21), fill=(220, 229, 238, 205))
    return lay


def ai_badge(img):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    fs = 34
    f = F(SANS, fs)
    text = "AI生成  AI-GENERATED"
    tw = d.textlength(text, font=f)
    x1, y1 = W - 48, H - 40
    x0, y0 = x1 - tw, y1 - fs - 8
    d.rounded_rectangle([x0 - 12, y0 - 8, x1 + 12, y1 + 8], radius=6, fill=(0, 0, 0, 120))
    d.text((x0, y0), text, font=f, fill=(255, 255, 255, 225))
    return Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")


TITLES_EN = {1: "RIDGE LIGHT", 2: "DUST IN THE CUT LINES", 3: "WOOD-GRAIN CIRCUIT",
             4: "THE CRACK IN THE LION", 5: "DRAGON-FISH AND PEARL", 6: "SKYLINE THROUGH THE GATE",
             7: "SCROLL UNDER THE CBD", 8: "PEELING INTO PARTICLES"}


def exif_bytes(sc, meta):
    ex = Image.Exif()
    desc = "Guangzhou relief series / CHISELED LIGHT NO.%02d %s (AI-generated base image + human post-production)" % (
        sc["no"], TITLES_EN.get(sc["no"], ""))
    if sc.get("prompt"):
        desc += " | prompt: " + sc["prompt"][:170]
    ex[270] = desc
    ex[305] = "pollinations.ai (sana) + Python/Pillow/NumPy pipeline"
    ex[315] = "AI-generated artwork; prompt sha256=%s" % (meta.get("sha256", "") if meta else "")
    ex[33432] = "(c) 2026 team; AI-generated content disclosed"
    ex[274] = 1
    return ex.tobytes()


def render(sc, meta, rng):
    raw = Image.open(sc["out"]).convert("RGB")
    raw = patch_corner(raw)
    iw, ih = raw.size
    zoom = float(sc.get("zoom", 1.0))
    s = max(W / iw, H / ih) * zoom
    raw = raw.resize((int(iw * s) + 1, int(ih * s) + 1), Image.LANCZOS)
    cx = float(sc.get("cx", 0.5))
    cy = float(sc.get("cy", 0.5))
    x = int(np.clip(raw.width * cx - W / 2, 0, max(0, raw.width - W)))
    y = int(np.clip(raw.height * cy - H / 2, 0, max(0, raw.height - H)))
    base = raw.crop((x, y, x + W, y + H)).filter(ImageFilter.UnsharpMask(2.1, 98, 3))
    a = grade(base, sat=float(sc.get("sat", 1.04)), contrast=float(sc.get("contrast", 0.17)))
    a = a * float(sc.get("exposure", 1.0))
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    sc_lines = scan_lines(img, color=tuple(sc["accent"]), strength=float(sc.get("scan", 0.4)))
    arr = np.asarray(img, np.float32)
    arr = arr + sc_lines * (1 - arr / 255.0) * 0.9
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    img = add_particles(img, sc["particles"], tuple(sc["accent"]), rng,
                        strength=float(sc.get("pstrength", 0.9 if sc["no"] in (6, 7) else 1.0)))
    img = finish(img, rng, grain=3.2, vig=float(sc.get("vig", 0.26 if sc["no"] in (4, 8) else 0.20)))
    return img


def main(only=None):
    spec = json.load(open("_work/spec_final.json", encoding="utf-8"))
    mp = "_work/gen_meta.json"
    meta = json.load(open(mp, encoding="utf-8")) if os.path.exists(mp) else {}
    m_by_no = {v.get("no"): v for v in meta.values() if isinstance(v, dict)}
    for d in ("01_作品", "01_作品/送审版_带AI标识", "01_作品/无字版"):
        os.makedirs(d, exist_ok=True)
    for sc in spec["scenes"]:
        if only and sc["id"] not in only:
            continue
        if not os.path.exists(sc["out"]):
            print(sc["id"], "raw missing"); continue
        rng = np.random.default_rng(1000 + sc["no"])
        img = render(sc, m_by_no.get(sc["no"]), rng)
        ex = exif_bytes(sc, m_by_no.get(sc["no"]))
        base = "%02d_%s" % (sc["no"], sc["title"])
        img.save("01_作品/无字版/%s.jpg" % base, quality=93, subsampling=1, exif=ex)
        plate = typography(img.convert("RGBA"), sc).convert("RGB")
        plate.save("01_作品/%s.jpg" % base, quality=94, subsampling=1, exif=ex)
        ai_badge(plate).save("01_作品/送审版_带AI标识/%s_AI标识.jpg" % base, quality=94, subsampling=1, exif=ex)
        print(sc["id"], "->", base)


if __name__ == "__main__":
    main(sys.argv[1:] or None)
