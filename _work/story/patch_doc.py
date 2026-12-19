# -*- coding: utf-8 -*-
import io

# ---- nine_data.py：合规表里的标识描述 ----
p = r"_work\story\nine_data.py"
t = io.open(p, encoding="utf-8").read()
old = '''    ["显式标识", "网页右上角常驻“AI生成 AI-GENERATED”角标，字号 2.8 vh（1080 p 下≈30 px，"
                "达到“图像类不低于短边 2.8%”要求）；每次 AI 生成的文字气泡左下角另加“AI 生成”小标；"
                "展示视频第 0 秒起标注并持续≥2 秒。", "已落实"],'''
assert old in t
new = '''    ["显式标识", "网页右上角常驻红底白字印标“AI生成 / AI-GENERATED”，字号 15 px，"
                "为图像面板短边（约 392 px）的 3.8%，高于 2.8% 要求；该印标置于所有覆盖层之上，"
                "结局页与生成页均不会被遮挡；每次 AI 生成的内容另在面板内标注“AI 生成”小签；"
                "展示视频第 0 秒起标注并持续≥2 秒。", "已落实"],'''
t = t.replace(old, new)
io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("nine_data ok")

# ---- build_docx.py：8.1 补一句视觉方向 ----
p = r"_work\story\build_docx.py"
d = io.open(p, encoding="utf-8").read()
old2 = '''para("《凿光》系列的八张成片直接作为本作的场景底图——这是两部作品共用一套视觉系统的原因，"'''
assert old2 in d
new2 = '''para("视觉方向为**彩色漫画分格**：纸底、墨框、网点与气泡对话框，八张成片经“提亮—平涂—网点”三道处理，"
     "从夜景转为明亮的印刷质感，不再是暗调电影感。页面本身是一张漫画页：上方一格画面，下方字幕框与气泡，"
     "底部一条十格的光量尺。", indent=0.74)
para("《凿光》系列的八张成片直接作为本作的场景底图——这是两部作品共用一套视觉系统的原因，"'''
d = d.replace(old2, new2)
io.open(p, "w", encoding="utf-8", newline="\n").write(d)
print("build_docx ok")
