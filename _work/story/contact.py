# -*- coding: utf-8 -*-
"""把关键截图拼成一张联络图。"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SH = os.path.join(ROOT, "_work", "shots")
OUT = os.path.join(ROOT, "_work", "shots", "contact.png")
FD = r"C:\Windows\Fonts"

def F(sz, bold=False):
    return ImageFont.truetype(os.path.join(FD, "msyhbd.ttc" if bold else "msyh.ttc"), sz)

TILES = [
    ("t00.png", "00 · 序", "标题分格 · 推门"),
    ("t02.png", "02 · 屋脊", "对白气泡 · 数出缺失的第九段"),
    ("t04.png", "05 · 石狮", "AI 生成 · 从裂缝里读出字"),
    ("t09.png", "09 · 九叔", "瓦片拼成的数字人 · 口型跟语音"),
    ("t10.png", "10 · 第九刀", "三个动作 · 第三个需声 ≥ 55"),
    ("tE3.png", "E3 · 第九段", "隐藏结局 · 影子填满凹槽"),
]

CW, CH = 312, 606          # 每格画面
GAP, PAD = 18, 34
COLS, ROWS = 3, 2
HEAD = 92
W = PAD * 2 + COLS * CW + (COLS - 1) * GAP
H = HEAD + PAD + ROWS * (CH + 46) + (ROWS - 1) * GAP + PAD
BG = (13, 13, 16)
d_img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(d_img)

d.text((PAD, 26), "《凿光·第九次显影》  H5 互动叙事 · 漫画分格版", font=F(23, True), fill=(242, 236, 226))
d.text((PAD, 60), "14 个节点 · 3 条路线 · 4 个结局 · 光量可耗尽 · AI 生成点 5 处 · 37 段语音 · 96 秒配乐 · 数字人 1 位",
       font=F(13), fill=(126, 120, 110))
d.line([PAD, HEAD - 14, W - PAD, HEAD - 14], fill=(46, 44, 40), width=1)

for i, (fn, title, sub) in enumerate(TILES):
    r, c = divmod(i, COLS)
    x = PAD + c * (CW + GAP)
    y = HEAD + r * (CH + 46 + GAP)
    p = os.path.join(SH, fn)
    im = Image.open(p).convert("RGB").resize((CW, CH), Image.LANCZOS)
    d_img.paste(im, (x, y))
    d.rectangle([x, y, x + CW - 1, y + CH - 1], outline=(44, 42, 38))
    d.text((x + 2, y + CH + 7), title, font=F(14, True), fill=(226, 198, 150))
    d.text((x + 2, y + CH + 26), sub, font=F(11), fill=(122, 117, 108))

d_img.save(OUT)
print("saved", OUT, d_img.size)
