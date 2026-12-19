# -*- coding: utf-8 -*-
"""生成 04_过程档案/AI使用过程档案_H5.csv —— 覆盖互动叙事作品的全部生成物。"""
import os, sys, csv, json, io
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding="utf-8")
from nine_data import NODES, ENDINGS  # noqa

DEMO = os.path.join(ROOT, "05_H5演示")


def mp3_info(path):
    d = open(path, "rb").read()
    i = 0
    if d[:3] == b"ID3":
        sz = (d[6] << 21) | (d[7] << 14) | (d[8] << 7) | d[9]
        i = 10 + sz
    for j in range(i, min(len(d) - 4, i + 8192)):
        if d[j] == 0xFF and (d[j + 1] & 0xE0) == 0xE0:
            br = {1: 32, 2: 40, 3: 48, 4: 56, 5: 64, 6: 80, 7: 96, 8: 112, 9: 128,
                  10: 160, 11: 192, 12: 224, 13: 256, 14: 320}.get((d[j + 2] >> 4) & 0x0F, 0)
            Dur = len(d) * 8 / (br * 1000) if br else 0
            return br, round(Dur, 2), len(d)
    return 0, 0, len(d)


rows = []
W = "《凿光·第九次显影》互动叙事"

# ---------------- 场景图 ----------------
IMG_PARAMS = {
    "01": "gamma 0.66 / lo 0.34 / sat 0.92 / levels 5 / dot 0.38 / ink 0.78",
    "02": "gamma 0.66 / lo 0.20 / sat 0.95 / levels 5 / dot 0.38 / ink 0.78",
    "03": "gamma 0.66 / lo 0.34 / sat 0.92 / levels 5 / dot 0.38 / ink 0.78",
    "04": "gamma 0.66 / lo 0.34 / sat 0.92 / levels 5 / dot 0.38 / ink 0.78",
    "05": "gamma 0.66 / lo 0.20 / sat 0.95 / levels 5 / dot 0.38 / ink 0.78",
    "06": "gamma 0.66 / lo 0.20 / sat 0.95 / levels 5 / dot 0.38 / ink 0.78",
    "07": "gamma 0.66 / lo 0.27 / sat 0.93 / levels 5 / dot 0.38 / ink 0.78",
    "08": "gamma 0.66 / lo 0.20 / sat 0.95 / levels 5 / dot 0.38 / ink 0.78",
}
for k, p in IMG_PARAMS.items():
    f = os.path.join(DEMO, "img_c", k + ".jpg")
    rows.append([W, "场景底图", "IMG-" + k, "图像处理（非生成式）",
                 "Python/Pillow：提亮→软量化→Sobel 描线→网点→暖纸混合",
                 "源图 01_作品/无字版/" + k + "_*.jpg（本团队 AI 生成并二次加工的成片）",
                 "05_H5演示/img_c/%s.jpg" % k, p,
                 "%d KB" % (os.path.getsize(f) // 1024), "2026-11-03", "人工定参数并逐张调色"])

# ---------------- 扉页 ----------------
f = os.path.join(DEMO, "img_c", "00.jpg")
rows.append([W, "扉页", "IMG-00", "图像绘制（非生成式，代码绘制）",
             "Python/Pillow + NumPy：网点光晕、朱红日轮、墨色屋脊多边形",
             "概念：1962 年冬·陈家祠屋脊；无参考图输入",
             "05_H5演示/img_c/00.jpg", "960×760 / 网点 8px / 日轮 r=0.13W",
             "%d KB" % (os.path.getsize(f) // 1024), "2026-11-03", "人工设定构图与配色"])

# ---------------- 语音 ----------------
VOICE = {"九叔": ("zh-CN-YunjianNeural", "-20%", "-6Hz"),
         "阿光": ("zh-CN-YunxiNeural", "+4%", "+3Hz"),
         "旁白": ("zh-CN-YunyangNeural", "-8%", "-1Hz")}
man = json.loads(io.open(os.path.join(DEMO, "audio.js"), encoding="utf-8").read()
                 .split("=", 1)[1].strip().rstrip(";"))

for n in NODES:
    di = 0
    for who, line in n["dial"]:
        if who not in VOICE:
            continue
        key = "%s:d%d" % (n["id"], di)
        di += 1
        src = man.get(key)
        if not src:
            continue
        path = os.path.join(DEMO, src.replace("/", os.sep))
        br, dur, size = mp3_info(path)
        v = VOICE[who]
        rows.append([W, "角色语音", key, "语音合成（AI）",
                     "edge-tts 7.3.1 / " + v[0],
                     line, src, "rate %s / pitch %s / %d kbps" % (v[1], v[2], br),
                     "%.2fs / %d KB" % (dur, size // 1024), "2026-11-03", "人工定音色与语速，未改词"])

for i, line in enumerate(next(n for n in NODES if n["id"] == "N00")["mono"]):
    key = "N00:n%d" % i
    src = man.get(key)
    if not src:
        continue
    path = os.path.join(DEMO, src.replace("/", os.sep))
    br, dur, size = mp3_info(path)
    rows.append([W, "序章旁白", key, "语音合成（AI）", "edge-tts 7.3.1 / zh-CN-YunyangNeural",
                 line, src, f"rate -8% / pitch -1Hz / {br} kbps",
                 "%.2fs / %d KB" % (dur, size // 1024), "2026-11-03", "人工定音色，未改词"])

for e in ENDINGS:
    key = "%s:last" % e["id"]
    src = man.get(key)
    if not src:
        continue
    path = os.path.join(DEMO, src.replace("/", os.sep))
    br, dur, size = mp3_info(path)
    rows.append([W, "结局末句", key, "语音合成（AI）",
                 "edge-tts 7.3.1 / " + ("zh-CN-YunjianNeural" if e["id"] == "E3" else "zh-CN-YunyangNeural"),
                 e["last"], src, f"rate -20% / pitch -6Hz / {br} kbps" if e["id"] == "E3"
                 else f"rate -8% / pitch -1Hz / {br} kbps",
                 "%.2fs / %d KB" % (dur, size // 1024), "2026-11-03", "人工定音色，未改词"])

# ---------------- 配乐 ----------------
bgm = os.path.join(DEMO, "audio", "bgm.mp3")
br, dur, size = mp3_info(bgm)
rows.append([W, "配乐", "BGM", "程序化作曲（算法生成，非音乐模型）",
             "NumPy 合成 + lameenc 编码；脚本 _work/story/make_music.py",
             "D 羽调式；持续低音 D2/A2/D3、加性合成古琴散音、非谐分音石磬 ×4、白噪雨声、FFT 卷积混响",
             "05_H5演示/audio/bgm.mp3",
             "96s 无缝循环 / 44.1kHz / %d kbps / 峰值 0.62" % br,
             "%.1fs / %d KB" % (dur, size // 1024), "2026-11-03", "人工定调式、配器与结构"])

# ---------------- AI 生成点（未实调） ----------------
AI_PTS = [
    ("P1", "回声 ECHO", "多模态大模型（待接）", "见脚本 6.2 P1 全文，输入 traces/lumen/form/voice"),
    ("P2", "裂缝显字", "多模态大模型（待接）", "见脚本 6.2 P2 全文，40—60 字"),
    ("P3", "地名 G1", "多模态大模型（待接）+ 地名白名单", "见脚本 6.2 P3 全文"),
    ("P4", "第九段图像", "SDXL / 即梦 img2img + inpaint（待接）", "见脚本 6.2 P4 全文，三变体"),
]
for pid, name, tool, prompt in AI_PTS:
    rows.append([W, "AI 生成点", pid, "调用位已实现，演示走回落",
                 tool, prompt, "05_H5演示/app.js 内对应函数",
                 "演示模式：本地回落文本，页面上标注「演示回落文本」",
                 "—", "2026-11-03", "提示词人工撰写；未调用真实模型"])

out = os.path.join(ROOT, "04_过程档案", "AI使用过程档案_H5.csv")
with open(out, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["作品", "环节", "编号", "类型", "工具 / 算法", "输入或提示词摘要",
                "输出文件", "参数", "时长 / 体积", "生成时间", "人工介入"])
    w.writerows(rows)
print("rows:", len(rows), "->", out, os.path.getsize(out) // 1024, "KB")
