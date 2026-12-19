# -*- coding: utf-8 -*-
"""Reference note + AI usage archive (CSV / MD)."""
import sys, os, json, csv, glob, hashlib
sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)

spec = json.load(open("_work/spec_final.json", encoding="utf-8"))
mp = "_work/gen_meta.json"
meta = json.load(open(mp, encoding="utf-8")) if os.path.exists(mp) else {}

# ---------------------------------------------------------------- reference note
rows = []
if os.path.exists("参考图/_manifest.csv"):
    with open("参考图/_manifest.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if os.path.exists(os.path.join("参考图", r["file"])):
                rows.append(r)

lines = ["# 参考图来源与版权说明", "",
         "本文件夹内的照片仅用于**形制比对与创作考据**（砖雕题材、灰塑色彩、木雕金漆比例、石狮造型），",
         "**不进入作品、不参与生成（未做图生图）、不对外发布**。版权归原作者所有，如后续公开发布展陈，",
         "须替换为团队自摄或已获授权的影像。", "",
         "| 文件 | 检索词 | 画面内容（原始标题） | 尺寸 | 来源图片地址 |",
         "| --- | --- | --- | --- | --- |"]
for r in rows:
    t = (r.get("title") or "").replace("|", "／")
    lines.append("| %s | %s | %s | %s×%s | %s |" % (r["file"], r["query"], t, r["w"], r["h"],
                                                  (r.get("src") or "")[:110]))
lines += ["", "检索与下载时间：2026-11-02；检索渠道：公开图片搜索（Bing / 百度图片）。",
          "用途声明：仅作研究参考，作品本身由文本生成图像 + 算法二次创作完成。"]
os.makedirs("参考图", exist_ok=True)
open("参考图/参考图来源与版权说明.md", "w", encoding="utf-8").write("\n".join(lines))
print("refs note:", len(rows), "rows")

# ---------------------------------------------------------------- archive csv
os.makedirs("04_过程档案", exist_ok=True)
fields = ["序", "标题", "题材工艺", "生成工具", "模型", "尺寸", "seed", "生成时间",
          "prompt(EN)", "文件sha256", "人工后期", "AI占比", "人工占比"]
post = ("镜像修补生成服务角标 → 16:9 裁切放大至 1920×1080 → 分离色调/S曲线 → "
        "刻线梯度提取与点云加性发光 → 3.2σ 颗粒与暗角 → 博物馆标签排印 → AI 标识与 EXIF 写入")
with open("04_过程档案/AI使用过程档案.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(fields)
    for s in spec["scenes"]:
        m = meta.get(s["id"], {})
        w.writerow(["%02d" % s["no"], s["title"], s["material"],
                    "pollinations.ai", m.get("model", "sana"), m.get("size", "1024x576"),
                    m.get("seed", ""), m.get("ts", ""), s["prompt"],
                    m.get("sha256", ""), post, "40%", "60%"])
print("archive csv ok")

# ---------------------------------------------------------------- archive md
md = ["# AI 使用说明（作品档案）", "",
      "作品：《凿光 CHISELED LIGHT——广州浮雕的八次显影》",
      "类别：第六届粤港澳大湾区大学生艺术节 · 数智创新类 · 人机协同视觉艺术（静态视觉作品）", "",
      "## 1. 工具与环节", "",
      "| 环节 | 工具 | 说明 |", "| --- | --- | --- |",
      "| 概念与分镜 | 人工 | 八幅母题、光位、色彩脚本、版式系统 |",
      "| 文本生成图像 | pollinations.ai（SANA 架构） | 8 条 prompt，输出 1024×576 概念底图 |",
      "| 二次创作 | Python 3 / Pillow / NumPy | 刻线点云、加性发光、调色、排印、元数据 |",
      "| 字体 | Noto Serif SC / Noto Sans SC（SIL OFL） | 标题与信息排印 |", "",
      "## 2. 贡献占比", "",
      "AI 生成约 **40%**（材质与光影基底）；人工约 **60%**（概念、prompt 设计、算法二次创作、调色、排印、版式）。", "",
      "## 3. 显式标识", "",
      "- 位置：每幅右下角；文字：“AI生成　AI-GENERATED”；",
      "- 字高 34 px，为 1080 短边的 3.15%，高于赛事要求的 2.8%（≈30.2 px）；",
      "- 标识下衬 60% 黑底，保证对比度 ≥ 4.5:1；另存无标识“展览版”仅供非报送场景。", "",
      "## 4. 隐式标识", "",
      "- JPEG EXIF：ImageDescription（含 prompt 摘要）、Software、UserComment（prompt 哈希）、Copyright；",
      "- 生成记录留档：seed、尺寸、时间、文件 sha256 全部写入《AI使用过程档案.csv》。", "",
      "## 5. 数据与版权", "",
      "- 未使用图生图，未将第三方照片输入模型；",
      "- 《参考图》仅作形制考据，不进入作品；",
      "- 字体为 SIL OFL 授权；生成服务为公开服务；",
      "- 概念、分镜、prompt、算法、版式均为团队原创。", "",
      "## 6. Prompt 全文", ""]
for s in spec["scenes"]:
    m = meta.get(s["id"], {})
    md += ["### NO.%02d %s（%s）" % (s["no"], s["title"], s["material"]), "",
           "```", s["prompt"], "```", "",
           "- model: %s ｜ size: %s ｜ seed: %s" % (m.get("model", "sana"), m.get("size", "1024x576"), m.get("seed", "—")),
           "- 生成时间：%s ｜ sha256: %s" % (m.get("ts", "—"), m.get("sha256", "—")), ""]
open("04_过程档案/AI使用说明.md", "w", encoding="utf-8").write("\n".join(md))
print("archive md ok")
