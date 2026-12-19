# -*- coding: utf-8 -*-
"""补两张：图像处理对照、分支结构图。"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "04_过程档案", "关键步骤截图")
SRC = os.path.join(ROOT, "01_作品", "无字版")
IMGC = os.path.join(ROOT, "05_H5演示", "img_c")
W, H = 1600, 1000
PAPER = (246, 239, 224)
INK = (27, 25, 22)
RED = (190, 58, 43)
GREY = (120, 113, 100)
FD = r"C:\Windows\Fonts"


def F(sz, bold=False):
    return ImageFont.truetype(os.path.join(FD, "msyhbd.ttc" if bold else "msyh.ttc"), sz)


def canvas(head_num, title, caption_lines, text_right=None):
    base = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(base)
    for y in range(0, H, 5):
        for x in range(0, W, 5):
            d.point((x, y), fill=(236, 228, 212))
    d.rectangle([0, 0, W, 132], fill=(252, 248, 238))
    d.line([0, 132, W, 132], fill=INK, width=2)
    d.rectangle([46, 44, 46 + 74, 44 + 38], fill=RED)
    d.text((54, 51), "STEP", font=F(14, True), fill=(255, 255, 255))
    d.text((118, 44), "%02d" % head_num, font=F(24, True), fill=RED)
    d.text((196, 50), title, font=F(27, True), fill=INK)
    y = 96
    for ln in caption_lines:
        d.text((W - 46 - (len(ln) * 15), y), ln, font=F(15), fill=GREY)
        y += 0
    return base, d


# ---------------------------------------------------------------- 07 图像处理对照
names = [("01", "屋脊"), ("02", "砖雕"), ("03", "木雕"), ("04", "石狮")]
base, d = canvas(7, "场景图的二次加工", [])
cw, ch = 356, 200
x0, y0 = 46, 190
for i, (k, nm) in enumerate(names):
    src = Image.open(os.path.join(SRC, {
        "01": "01_屋脊上的光.jpg", "02": "02_刻线里的光尘.jpg",
        "03": "03_木纹电路.jpg", "04": "04_石狮的裂缝.jpg"}[k])).convert("RGB")
    out = Image.open(os.path.join(IMGC, k + ".jpg")).convert("RGB")
    src = src.resize((cw, ch), Image.LANCZOS)
    out = out.resize((cw, ch), Image.LANCZOS)
    cx = x0 + i * (cw + 22)
    base.paste(src, (cx, y0))
    d.rectangle([cx, y0, cx + cw, y0 + ch], outline=(150, 142, 128), width=1)
    d.text((cx + 6, y0 + 6), "原片", font=F(13, True), fill=(255, 255, 255))
    base.paste(out, (cx, y0 + ch + 34))
    d.rectangle([cx, y0 + ch + 34, cx + cw, y0 + ch * 2 + 34], outline=INK, width=2)
    d.text((cx + 6, y0 + ch + 40), "处理后", font=F(13, True), fill=(255, 255, 255))
    d.text((cx, y0 + ch * 2 + 60), nm, font=F(15, True), fill=INK)

d.text((46, H - 118), "管线（Python + Pillow + NumPy，非生成式模型）：",
       font=F(16, True), fill=INK)
d.text((46, H - 88), "提亮曲线 → 中值去噪 → 软量化 5 阶 → Sobel 描线 → 旋转网点 → 3.5% 暖纸混合",
       font=F(15), fill=GREY)
d.text((46, H - 56), "逐图自动校亮：二分搜索暗部抬升量，把八张的平均亮度统一到 118—126。",
       font=F(15), fill=GREY)
d.text((W - 300, H - 40), "《凿光·第九次显影》· 外院创设", font=F(12), fill=(155, 147, 132))
base.save(os.path.join(OUT, "关键步骤_07_场景图加工.png"), quality=92)
print("07 ok")

# ---------------------------------------------------------------- 08 分支结构图
br = Image.open(os.path.join(ROOT, "03_文档", "分支图.png")).convert("RGB")
base, d = canvas(8, "分支结构：14 节点 / 3 路线 / 4 结局", [])
bh = 800
br = br.resize((int(br.width * bh / br.height), bh), Image.LANCZOS)
bx = (W - br.width) // 2
by = 166
d.rectangle([bx - 6, by - 6, bx + br.width + 6, by + bh + 6], fill=(255, 255, 255), outline=INK, width=2)
base.paste(br, (bx, by))
d.text((46, H - 46), "数据源：story_graph.json（49 KB），由 _work/story/build_graph.py 绘制", font=F(13), fill=GREY)
base.save(os.path.join(OUT, "关键步骤_08_分支结构.png"), quality=92)
print("08 ok")
