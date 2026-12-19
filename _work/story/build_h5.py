# -*- coding: utf-8 -*-
"""生成 H5 demo 的数据文件与图片素材。"""
import os, sys, json, shutil
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "05_H5演示")
os.makedirs(os.path.join(OUT, "img"), exist_ok=True)

sys.stdout.reconfigure(encoding="utf-8")

g = json.load(open(os.path.join(ROOT, "03_文档", "story_graph.json"), encoding="utf-8"))

# ---------------------------------------------------------------- 图片
SRC = os.path.join(ROOT, "01_作品", "无字版")
MAP = {"01": "01_屋脊上的光.jpg", "02": "02_刻线里的光尘.jpg", "03": "03_木纹电路.jpg",
       "04": "04_石狮的裂缝.jpg", "05": "05_鳌鱼与宝珠.jpg", "06": "06_门里的天际线.jpg",
       "07": "07_CBD 下的长卷.jpg", "08": "08_剥落，升向广州塔.jpg"}

for k, fn in MAP.items():
    src = os.path.join(SRC, fn)
    if not os.path.exists(src):
        print("MISSING", src)
        continue
    im = Image.open(src).convert("RGB")
    if im.width > 1280:
        im = im.resize((1280, round(im.height * 1280 / im.width)), Image.LANCZOS)
    dst = os.path.join(OUT, "img", k + ".jpg")
    im.save(dst, quality=84, optimize=True, progressive=True)
    print("img", k, im.size, os.path.getsize(dst) // 1024, "KB")

# ---------------------------------------------------------------- 数据
payload = {
    "meta": g["meta"],
    "logline": g["logline"],
    "vars": g["vars"],
    "start": g["start"],
    "nodes": g["nodes"],
    "endings": g["endings"],
    "rules": g["rules"],
}
js = "window.STORY = " + json.dumps(payload, ensure_ascii=False, indent=1) + ";\n"
with open(os.path.join(OUT, "data.js"), "w", encoding="utf-8") as f:
    f.write(js)
print("data.js", os.path.getsize(os.path.join(OUT, "data.js")) // 1024, "KB")
