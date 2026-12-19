# -*- coding: utf-8 -*-
"""把界面截图 + 对比图排成 1600×1000 的关键步骤截图（赛事要求 5—10 张）。"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.path.join(ROOT, "_work", "shots", "steps")
OUT = os.path.join(ROOT, "04_过程档案", "关键步骤截图")
os.makedirs(OUT, exist_ok=True)

W, H = 1600, 1000
PAPER = (246, 239, 224)
INK = (27, 25, 22)
RED = (190, 58, 43)
GREY = (120, 113, 100)
FD = r"C:\Windows\Fonts"


def F(sz, bold=False):
    return ImageFont.truetype(os.path.join(FD, "msyhbd.ttc" if bold else "msyh.ttc"), sz)


def sheet(phone_png, num, title, caption, dst, phone_h=880):
    base = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(base)
    # 网点纸纹
    for y in range(0, H, 5):
        for x in range(0, W, 5):
            d.point((x, y), fill=(236, 228, 212))
    # 左侧标题栏
    d.rectangle([0, 0, 470, H], fill=(252, 248, 238))
    d.line([470, 0, 470, H], fill=INK, width=2)
    d.rectangle([54, 92, 54 + 74, 92 + 40], fill=RED)
    d.text((62, 100), "STEP", font=F(15, True), fill=(255, 255, 255))
    d.text((128, 100), "%02d" % num, font=F(24, True), fill=RED)
    # 标题换行
    y = 168
    for i in range(0, len(title), 7):
        d.text((54, y), title[i:i + 7], font=F(30, True), fill=INK)
        y += 44
    # 说明
    y += 22
    for i in range(0, len(caption), 13):
        d.text((54, y), caption[i:i + 13], font=F(15), fill=GREY)
        y += 27
    d.text((54, H - 76), "《凿光·第九次显影》", font=F(13), fill=(150, 142, 128))
    d.text((54, H - 54), "广东培正学院 · 外院创设", font=F(13), fill=(150, 142, 128))

    # 手机画面
    ph = Image.open(os.path.join(SRC, phone_png)).convert("RGB")
    scale = phone_h / ph.height
    ph = ph.resize((int(ph.width * scale), phone_h), Image.LANCZOS)
    px = 470 + (W - 470 - ph.width) // 2
    py = (H - phone_h) // 2
    d.rectangle([px - 8, py - 8, px + ph.width + 8, py + ph.height + 8], fill=(228, 218, 200))
    base.paste(ph, (px, py))
    d.rectangle([px - 9, py - 9, px + ph.width + 8, py + ph.height + 8], outline=INK, width=2)
    base.save(dst, quality=92)
    print("saved", os.path.basename(dst))


TILES = [
    ("s1_title.png", 1, "序章与扉页", "黑场字幕 + 代码绘制的扉页（网点天光、朱红朝日、墨色屋脊）。右上角为常驻 AI 显式标识。"),
    ("s2_bubble.png", 2, "叙事与气泡", "旁白走方角字幕框，对白走气泡。底部十格光量尺为唯一可见数值。"),
    ("s3_crack.png", 3, "AI 生成·裂缝显字", "石狮裂缝处竖向浮出文字。文案由模型现写，演示走本地回落，页面标注「演示回落文本」。"),
    ("s4_shade.png", 4, "数字人·九叔", "约 300 块瓦片拼成的半身剪影，仅一只眼；口型由该句语音的音量包络驱动。"),
    ("s5_knife.png", 5, "终局·第九刀", "三个动作。第三个「放下凿子」需「声 ≥ 55」解锁，未达标时灰显而非隐藏。"),
    ("s6_dark.png", 6, "光量归零·短路结局", "任意节点光量归零即进入 E4「熄灯的人」，跳过终局选择。"),
]
for fn, no, t, c in TILES:
    sheet(fn, no, t, c, os.path.join(OUT, "关键步骤_%02d_%s.png" % (no, t.replace("·", "_").replace(" ", ""))))

print("done ->", OUT)
