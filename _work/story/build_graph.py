# -*- coding: utf-8 -*-
"""绘制《凿光·第九次显影》分支结构图（v3）。"""
import os, sys, math
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
from nine_data import NODES, ENDINGS

S = 3
W, H = 1000, 1340
INK = (26, 26, 26)
GREY = (118, 118, 118)
LGREY = (206, 203, 198)
ACC = (11, 99, 122)
AMBER = (168, 124, 56)
PAPER = (250, 248, 245)
LINE = (146, 143, 138)
ECOL = {"E1": (84, 116, 134), "E2": (116, 84, 134), "E3": (158, 124, 34), "E4": (38, 38, 38)}
FILL = {"a1": (231, 240, 243), "a2": (236, 242, 244), "br": (251, 244, 233),
        "a3": (241, 238, 232), "fin": (233, 227, 216)}

FD = r"C:\Windows\Fonts"
def f(sz, bold=False):
    return ImageFont.truetype(os.path.join(FD, "msyhbd.ttc" if bold else "msyh.ttc"), int(sz * S))

F_TITLE, F_SUB = f(19, True), f(9.5)
F_ID, F_NAME, F_META = f(8.5), f(14, True), f(8.8)
F_TAG, F_CAP, F_SM = f(8.2), f(8.0), f(7.8)

img = Image.new("RGB", (W * S, H * S), PAPER)
d = ImageDraw.Draw(img)


def T(x, y, txt, fo, fill, anchor="la"):
    bb = d.textbbox((0, 0), txt, font=fo)
    w = bb[2] - bb[0]
    px = x * S - (w / 2 if anchor == "ma" else (w if anchor == "ra" else 0))
    d.text((px - bb[0], y * S - bb[1]), txt, font=fo, fill=fill)


def rbox(x, y, w, h, fill, oc=None, lw=1.4, r=5, dash=None):
    x, y, w, h, r = x * S, y * S, w * S, h * S, r * S
    if dash is None:
        d.rounded_rectangle([x, y, x + w, y + h], radius=r, fill=fill,
                            outline=oc, width=max(1, int(lw * S)) if oc else 0)
    else:
        d.rounded_rectangle([x, y, x + w, y + h], radius=r, fill=fill)
        step = dash * S
        for i in range(0, int(w), int(step)):
            a, b = x + i, min(x + i + step * .55, x + w)
            d.line([a, y, b, y], fill=oc, width=max(1, int(lw * S)))
            d.line([a, y + h, b, y + h], fill=oc, width=max(1, int(lw * S)))
        for i in range(0, int(h), int(step)):
            a, b = y + i, min(y + i + step * .55, y + h)
            d.line([x, a, x, b], fill=oc, width=max(1, int(lw * S)))
            d.line([x + w, a, x + w, b], fill=oc, width=max(1, int(lw * S)))


def seg(p, q, fill=LINE, w=1.3):
    d.line([p[0] * S, p[1] * S, q[0] * S, q[1] * S], fill=fill, width=max(1, int(w * S)))


def head(p, q, fill=LINE, size=6.5):
    ang = math.atan2(q[1] - p[1], q[0] - p[0])
    L = size
    d.polygon([(q[0] * S, q[1] * S),
               ((q[0] - L * math.cos(ang - .42)) * S, (q[1] - L * math.sin(ang - .42)) * S),
               ((q[0] - L * .5 * math.cos(ang)) * S, (q[1] - L * .5 * math.sin(ang)) * S),
               ((q[0] - L * math.cos(ang + .42)) * S, (q[1] - L * math.sin(ang + .42)) * S)],
              fill=fill)


def bez(p0, p3, k=.5, n=64):
    p1 = (p0[0] + (p3[0] - p0[0]) * k, p0[1])
    p2 = (p0[0] + (p3[0] - p0[0]) * (1 - k), p3[1])
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
                    u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]))
    return out


def curve(p0, p3, fill=LINE, w=1.3, k=.5, dash=False):
    pts = bez(p0, p3, k)
    if not dash:
        d.line([(x * S, y * S) for x, y in pts], fill=fill, width=max(1, int(w * S)), joint="curve")
    else:
        for i in range(0, len(pts) - 3, 3):
            seg(pts[i], pts[i + 2], fill, w)
    head(pts[-4], pts[-1], fill)


# ------------------------------------------------------------------ 页眉
T(52, 34, "《凿光·第九次显影》分支结构", F_TITLE, INK)
T(52, 62, "CHISELED LIGHT / THE NINTH IMPRESSION　·　14 个节点 · 3 条路线 · 4 个结局",
  F_SUB, GREY)
seg((52, 84), (W - 52, 84), LGREY, 1)

# ------------------------------------------------------------------ 图例
lx, ly = 300, 102
T(lx, ly, "图例", F_TAG, GREY)
for i, (lab, fl, oc) in enumerate([("第一幕", FILL["a1"], ACC), ("第二幕", FILL["a2"], ACC),
                                   ("分支路线", FILL["br"], AMBER), ("第三幕", FILL["a3"], INK)]):
    x = lx + i * 72
    rbox(x, ly + 18, 14, 10, fl, oc, 1.1, 2)
    T(x + 20, ly + 19, lab, F_SM, GREY)
T(lx, ly + 36, "虚框 / 虚线 = 隐藏结局（E3）· 跨节点短路（E4）", F_SM, GREY)

# ------------------------------------------------------------------ 变量卡
vx, vy, vw = 572, 98, 376
rbox(vx, vy, vw, 148, (255, 255, 255), (214, 210, 203), 1.2, 5)
T(vx + 14, vy + 10, "四个变量", F_TAG, ACC)
for i, (a, b, c) in enumerate([("光 LUMEN", "0—100，初始 62", "归零 → 立即 E4"),
                               ("纹 FORM", "−100—+100，初始 0", "决定结局文本变体"),
                               ("声 VOICE", "0—100，初始 12", "≥55 解锁 E3"),
                               ("凿痕 TRACE", "动作标签集合", "提示词输入 / 结局回指")]):
    yy = vy + 30 + i * 19
    T(vx + 14, yy, a, F_SM, INK)
    T(vx + 92, yy, b, F_SM, GREY)
    T(vx + 232, yy, c, F_SM, AMBER if ("E3" in c or "E4" in c) else GREY)
T(vx + 14, vy + 112, "光不是体力，是观看的代价：照亮一寸，别处就黑一寸。", F_SM, GREY)

# ------------------------------------------------------------------ 节点
NW, NH, SPX, BRX = 204, 54, 52, 600
ALAB = {"N00": "序 · 黑", "N01": "门 · 门里的天际线", "N02": "脊 · 屋脊上的光",
        "N03": "砖 · 刻线里的光尘", "N04": "木 · 木纹电路", "N05": "狮 · 石狮的裂缝",
        "N06": "鳌 · 鳌鱼与宝珠", "N07A": "长卷 · CBD 下的长卷", "N07B": "塔 · 升向广州塔",
        "N07C": "两处 · 缝里", "N08": "脊 · 空第九段", "N09": "九叔 · 数字人",
        "N10": "凿 · 第九刀"}
NM = {n["id"]: n for n in NODES}
POS = {nid: (SPX, 292 + i * 78) for i, nid in enumerate(
    ["N00", "N01", "N02", "N03", "N04", "N05", "N06"])}
POS.update({nid: (BRX, 592 + i * 74) for i, nid in enumerate(["N07A", "N07B", "N07C"])})
POS["N08"], POS["N09"], POS["N10"] = (SPX, 918), (SPX, 996), (SPX, 1074)

STYLE = {"N00": ("a1", ACC), "N01": ("a1", ACC), "N02": ("a1", ACC),
         "N03": ("a2", ACC), "N04": ("a2", ACC), "N05": ("a2", ACC), "N06": ("a2", ACC),
         "N07A": ("br", AMBER), "N07B": ("br", AMBER), "N07C": ("br", AMBER),
         "N08": ("a3", INK), "N09": ("a3", INK), "N10": ("fin", INK)}

for nid, (x, y) in POS.items():
    key, oc = STYLE[nid]
    rbox(x, y, NW, NH, FILL[key], oc, 2.0 if nid == "N10" else 1.3, 5)
    T(x + 12, y + 8, nid, F_ID, GREY)
    T(x + 12, y + 21, ALAB[nid], F_NAME, INK)
    T(x + 12, y + 40, NM[nid]["clock"] + "　" + NM[nid]["place"].split(" · ")[0], F_META, GREY)

# 主轴
order = ["N00", "N01", "N02", "N03", "N04", "N05", "N06"]
for a, b in zip(order, order[1:]):
    x, y = POS[a]
    seg((x + NW / 2, y + NH), (x + NW / 2, POS[b][1] - 1), LINE, 1.5)
    head((x + NW / 2, POS[b][1] - 12), (x + NW / 2, POS[b][1] - 1), LINE, 6)

for nid, lab in [("N02", "第一访"), ("N06", "第二访"), ("N08", "第三访")]:
    x, y = POS[nid]
    T(x + NW + 10, y + 20, lab, F_SM, ACC)

# N06 → 三支线
sx, sy = POS["N06"][0] + NW, POS["N06"][1] + NH / 2
for nid, lab, tt in [("N07A", "① 钉住", .62), ("N07B", "② 放走", .55), ("N07C", "③ 追问", .50)]:
    tx, ty = POS[nid][0], POS[nid][1] + NH / 2
    pts = bez((sx, sy), (tx, ty), .55)
    d.line([(x * S, y * S) for x, y in pts], fill=AMBER, width=max(1, int(1.5 * S)), joint="curve")
    head(pts[-4], pts[-1], AMBER)
    lx_, ly_ = pts[int(tt * (len(pts) - 1))]
    bb = d.textbbox((0, 0), lab, font=F_SM)
    tw = (bb[2] - bb[0]) / S
    d.rectangle([(lx_ - tw / 2 - 3) * S, (ly_ - 12) * S, (lx_ + tw / 2 + 3) * S, (ly_ - 1) * S],
                fill=PAPER)
    T(lx_, ly_ - 11, lab, F_SM, AMBER, "ma")

# 三支线 → N08
BX = BRX + NW + 28          # 右侧汇流母线
CY = 880                     # 汇流横线
for nid in ("N07A", "N07B", "N07C"):
    seg((POS[nid][0] + NW, POS[nid][1] + NH / 2), (BX, POS[nid][1] + NH / 2), LINE, 1.2)
seg((BX, POS["N07A"][1] + NH / 2), (BX, CY), LINE, 1.3)
seg((BX, CY), (POS["N08"][0] + NW / 2, CY), LINE, 1.4)
seg((POS["N08"][0] + NW / 2, CY), (POS["N08"][0] + NW / 2, POS["N08"][1] - 1), LINE, 1.4)
head((POS["N08"][0] + NW / 2, POS["N08"][1] - 12), (POS["N08"][0] + NW / 2, POS["N08"][1] - 1),
     LINE, 6)

# 第三幕主轴
for a, b in [("N08", "N09"), ("N09", "N10")]:
    x, y = POS[a]
    seg((x + NW / 2, y + NH), (x + NW / 2, POS[b][1] - 1), LINE, 1.5)
    head((x + NW / 2, POS[b][1] - 12), (x + NW / 2, POS[b][1] - 1), LINE, 6)

# ------------------------------------------------------------------ 结局
EW, EH, EY = 196, 88, 1200
EXS = {"E1": 52, "E2": 278, "E3": 504, "E4": 730}
px, py = POS["N10"][0] + NW / 2, POS["N10"][1] + NH
for e in ENDINGS:
    eid = e["id"]
    curve((px, py), (EXS[eid] + EW / 2, EY), ECOL[eid],
          1.9 if eid != "E4" else 1.3, k=.46, dash=eid in ("E3", "E4"))

for e in ENDINGS:
    eid = e["id"]
    x, col = EXS[eid], ECOL[eid]
    dash = eid == "E3"
    rbox(x, EY, EW, EH, (255, 255, 255) if not dash else (254, 251, 243), col,
         1.9 if dash else 1.4, 5, dash=4 if dash else None)
    T(x + 12, EY + 8, eid + ("　★ 隐藏结局" if dash else ""), F_ID, col)
    T(x + 12, EY + 21, e["name"], F_NAME, INK)
    T(x + 12, EY + 40, e["en"], F_SM, GREY)
    T(x + 12, EY + 54, e["cond"].split("　★")[0], F_SM, INK)
    T(x + 12, EY + 68, e["tone"], F_SM, GREY)

# ------------------------------------------------------------------ 底注
seg((52, 1312), (W - 52, 1312), LGREY, 1)
T(52, 1318, "读法：光量归零即短路到 E4；否则第九刀三选一定终局。E3 需「声 ≥ 55」，"
            "即至少认真听过两次——它奖励的不是聪明，是耐心。", F_CAP, GREY)

out = os.path.join(os.path.dirname(__file__), "..", "..", "03_文档", "分支图.png")
img.resize((W, H), Image.LANCZOS).save(out)
print("saved", os.path.abspath(out))
