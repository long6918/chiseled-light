# -*- coding: utf-8 -*-
"""合成 5 分钟展示片。

做法：逐镜采集真实界面（headless 截图）→ 按剧本时间轴排序 → 每镜缓慢推近
→ 用 ffmpeg 拼接 → 铺真实音轨（37 段语音按时间码就位 + 配乐垫底）→ 混流。
注意：这是"逐镜采集 + 剪辑"，不是鼠标操作的实时录屏。
"""
import os, sys, json, io, subprocess, shutil, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding="utf-8")
from nine_data import NODES, ENDINGS  # noqa
import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
FILM = os.path.join(ROOT, "_work", "shots", "film")
CARD = os.path.join(ROOT, "_work", "shots", "cards")
CLIP = os.path.join(ROOT, "_work", "shots", "clips")
AUD = os.path.join(ROOT, "_work", "shots", "audio")
for d in (CARD, CLIP, AUD):
    os.makedirs(d, exist_ok=True)

DEMO = os.path.join(ROOT, "05_H5演示")
W, H = 1920, 1080
PAPER = (246, 239, 224)
INK = (27, 25, 22)
RED = (190, 58, 43)
FD = r"C:\Windows\Fonts"


def F(sz, bold=False):
    return ImageFont.truetype(os.path.join(FD, "msyhbd.ttc" if bold else "msyh.ttc"), sz)


def dur_of(path):
    d = open(path, "rb").read()
    i = 0
    if d[:3] == b"ID3":
        i = 10 + ((d[6] << 21) | (d[7] << 14) | (d[8] << 7) | d[9])
    for j in range(i, min(len(d) - 4, i + 20000)):
        if d[j] == 0xFF and (d[j + 1] & 0xE0) == 0xE0:
            br = {1: 32, 2: 40, 3: 48, 4: 56, 5: 64, 6: 80, 7: 96, 8: 112, 9: 128,
                  10: 160, 11: 192, 12: 224, 13: 256, 14: 320}.get((d[j + 2] >> 4) & 0x0F, 0)
            return len(d) * 8 / (br * 1000) if br else 0
    return 0


MAN = json.loads(io.open(os.path.join(DEMO, "audio.js"), encoding="utf-8").read()
                 .split("=", 1)[1].strip().rstrip(";"))


def vdur(keys):
    tot = 0.0
    for k in keys:
        src = MAN.get(k)
        if src:
            tot += dur_of(os.path.join(DEMO, src.replace("/", os.sep))) + 0.35
    return tot


# ---------------------------------------------------------------- 时间轴
# (帧名, 最少秒数, 语音键列表, 字幕)
SHOTS = [
    ("card_open", 2.6, [], "AI 生成内容 · 显式标识"),
    ("n00", 13.0, ["N00:n0", "N00:n1", "N00:n2", "N00:n3", "N00:n4"], "序 · 一九六二年冬"),
    ("n01", 13.0, ["N01:d0"], "N01 · 门｜门里的天际线"),
    ("n02", 20.0, ["N02:d0", "N02:d1", "N02:d2", "N02:d3"], "N02 · 脊｜数得出第八段，数不出第九段"),
    ("n03", 13.0, ["N03:d0"], "N03 · 砖｜刻线里的光尘"),
    ("n04", 14.0, ["N04:d0", "N04:d1"], "N04 · 木｜木纹电路"),
    ("n05", 11.0, ["N05:d0"], "N05 · 狮｜裂缝不是坏，裂缝是接口"),
    ("n05b", 10.0, [], "N05 · AI 实时生成：从石头里读出字"),
    ("n06", 14.0, ["N06:d0", "N06:d1"], "N06 · 鳌｜去有火的地方"),
    ("n07c", 9.0, ["N07C:d0"], "N07C · 两处｜中间是一道缝"),
    ("n08", 9.0, ["N08:d0"], "N08 · 脊｜空第九段"),
    ("n09", 26.0, ["N09:d0", "N09:d1", "N09:d2", "N09:d3", "N09:d4", "N09:d5"],
     "N09 · 九叔｜瓦片拼成的数字人"),
    ("n09b", 21.0, ["N09:d9", "N09:d10", "N09:d11", "N09:d12"],
     "N09 · 九叔｜你看见我了吗"),
    ("n10", 10.0, [], "N10 · 第九刀｜三个动作，一个隐藏"),
    ("e3", 14.0, ["E3:last"], "E3 · 第九段（隐藏结局）"),
    ("e1", 8.0, ["E1:last"], "E1 · 守形者"),
    ("e4", 9.0, ["E4:last"], "E4 · 熄灯的人（光量归零）"),
    ("card_end", 12.0, [], "尾板"),
]


def wrap(d, text, font, maxw):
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
    for ln in wrap(d, label, F(27, True), 470):
        d.text((56, y), ln, font=F(27, True), fill=INK)
        y += 42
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


def card_open():
    base = Image.new("RGB", (W, H), (10, 10, 12))
    d = ImageDraw.Draw(base)
    t1 = "AI生成 / AI-GENERATED"
    bb = d.textbbox((0, 0), t1, font=F(64, True))
    d.text(((W - bb[2]) / 2, H / 2 - 90), t1, font=F(64, True), fill=(255, 255, 255))
    t2 = "本片包含人工智能生成内容"
    bb2 = d.textbbox((0, 0), t2, font=F(26))
    d.text(((W - bb2[2]) / 2, H / 2 + 20), t2, font=F(26), fill=(190, 184, 172))
    t3 = "第六届粤港澳大湾区大学生艺术节 · 数智创新类"
    bb3 = d.textbbox((0, 0), t3, font=F(20))
    d.text(((W - bb3[2]) / 2, H - 120), t3, font=F(20), fill=(120, 114, 104))
    return base


def card_end():
    base = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(base)
    for y in range(0, H, 6):
        for x in range(0, W, 6):
            d.point((x, y), fill=(238, 231, 215))
    d.rectangle([0, 0, W, 10], fill=RED)
    lines = [
        ("凿光 · 第九次显影", F(58, True), INK, 250),
        ("CHISELED LIGHT · THE NINTH IMPRESSION", F(20), (150, 142, 128), 330),
        ("广东培正学院　外院创设", F(30, True), INK, 460),
        ("王梓欣　黄萍萍　蔡梓桓　黎雅文　张一凡　黄海龙", F(22), (110, 103, 92), 520),
        ("14 节点 · 3 条路线 · 4 结局 · 37 段语音 · 96 秒配乐", F(22), (140, 132, 118), 590),
        ("在线 demo：＿＿＿＿＿＿＿＿＿＿＿＿", F(24), INK, 680),
    ]
    for txt, fnt, col, y in lines:
        bb = d.textbbox((0, 0), txt, font=fnt)
        d.text(((W - bb[2]) / 2, y), txt, font=fnt, fill=col)
    d.rectangle([W - 330, H - 130, W - 60, H - 50], fill=RED)
    d.text((W - 316, H - 120), "AI生成", font=F(34, True), fill=(255, 255, 255))
    d.text((W - 316, H - 76), "AI-GENERATED", font=F(14), fill=(255, 220, 214))
    return base


# ---------------------------------------------------------------- 渲染画面
frames = []
for name, mind, keys, label in SHOTS:
    png = os.path.join(CARD, name + ".png")
    if name == "card_open":
        card_open().save(png)
    elif name == "card_end":
        card_end().save(png)
    else:
        base_name = "n09" if name == "n09b" else name
        src = os.path.join(FILM, base_name + ".png")
        if not os.path.exists(src):
            print("MISSING frame", name)
            continue
        card = frame_phone(src, label, "STEP")
        if name == "n09b":                     # 推近：裁中间再放大回去
            cw, ch = 1400, 788
            card = card.crop(((W - cw) // 2 + 60, (H - ch) // 2 - 20,
                              (W + cw) // 2 + 60, (H + ch) // 2 - 20)).resize((W, H), Image.LANCZOS)
        card.save(png)
    d = max(mind, vdur(keys) + 1.2)
    frames.append({"name": name, "png": png, "dur": round(d, 2), "keys": keys, "label": label})
    print("%-10s %5.1fs  voices=%.1fs" % (name, d, vdur(keys)))

total = sum(f["dur"] for f in frames)
print("TOTAL %.1fs = %d:%02d" % (total, total // 60, total % 60))
json.dump(frames, open(os.path.join(AUD, "timeline.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
