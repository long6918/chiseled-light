# -*- coding: utf-8 -*-
import io

p = r"_work\story\film_build.py"
t = io.open(p, encoding="utf-8").read()

start = t.index("def frame_phone(")
end = t.index("def card_open():")
new = '''def wrap(d, text, font, maxw):
    lines, cur = [], ""
    for ch in text:
        if d.textlength(cur + ch, font=font) > maxw and cur:
            lines.append(cur)
            cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    return lines


def frame_phone(src_png, label, kicker):
    """1920×1080：手机画面居中，左侧留白放标签。"""
    base = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(base)
    for y in range(0, H, 6):
        for x in range(0, W, 6):
            d.point((x, y), fill=(238, 231, 215))
    # 左侧留白
    d.rectangle([0, 0, 560, H], fill=(252, 248, 238))
    d.line([560, 0, 560, H], fill=INK, width=3)
    d.rectangle([52, 92, 60, 152], fill=RED)
    d.text((82, 96), "STEP", font=F(15, True), fill=RED)
    y = 178
    for ln in wrap(d, label, F(32, True), 448):
        d.text((56, y), ln, font=F(32, True), fill=INK)
        y += 48
    d.text((56, H - 104), "《凿光·第九次显影》", font=F(20), fill=(140, 132, 118))
    d.text((56, H - 72), "广东培正学院 · 外院创设", font=F(16), fill=(160, 152, 138))

    ph = Image.open(src_png).convert("RGB")
    th = 1000
    ph = ph.resize((int(ph.width * th / ph.height), th), Image.LANCZOS)
    px = 560 + (W - 560 - ph.width) // 2
    py = (H - th) // 2
    d.rectangle([px - 16, py - 16, px + ph.width + 16, py + th + 24], outline=INK, width=3)
    base.paste(ph, (px, py))
    d.rectangle([px - 16, py - 16, px + ph.width + 16, py + th + 24], outline=INK, width=3)

    # 常驻 AI 显式标识（自适应宽度，不越界）
    bt = "AI生成　AI-GENERATED"
    fb = F(17, True)
    bw = int(d.textlength(bt, font=fb)) + 44
    bx0 = W - bw - 36
    d.rectangle([bx0, H - 100, W - 36, H - 36], fill=RED)
    d.text((bx0 + 22, H - 92), bt, font=fb, fill=(255, 255, 255))
    return base


'''
t = t[:start] + new + t[end:]
io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("frame_phone rewritten")
