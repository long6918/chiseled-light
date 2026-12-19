# -*- coding: utf-8 -*-
import sys, os, glob, csv
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

FONT = "C:/Windows/Fonts/msyh.ttc"
def f(sz):
    try:
        return ImageFont.truetype(FONT, sz)
    except Exception:
        return ImageFont.load_default()

def sheet(files, out, cols=5, cell=(420, 300), pad=10, label_h=26):
    rows = (len(files) + cols - 1) // cols
    W = cols * (cell[0] + pad) + pad
    H = rows * (cell[1] + pad + label_h) + pad
    canvas = Image.new("RGB", (W, H), (18, 18, 20))
    d = ImageDraw.Draw(canvas)
    fo = f(16)
    for i, p in enumerate(files):
        try:
            im = Image.open(p).convert("RGB")
        except Exception:
            continue
        im.thumbnail(cell, Image.LANCZOS)
        r, c = divmod(i, cols)
        x = pad + c * (cell[0] + pad) + (cell[0] - im.width) // 2
        y = pad + r * (cell[1] + pad + label_h) + (cell[1] - im.height) // 2
        canvas.paste(im, (x, y))
        d.text((pad + c * (cell[0] + pad), y + im.height + 4), os.path.basename(p)[:34],
               fill=(200, 200, 200), font=fo)
    canvas.save(out, quality=88)
    print(out, canvas.size)

if __name__ == "__main__":
    files = sorted(p for p in glob.glob("参考图/*.jpg") if not os.path.basename(p).startswith(("bing_", "05_", "06_")))
    sheet(files, "_work/refs_sheet.jpg", cols=5, cell=(400, 290))
