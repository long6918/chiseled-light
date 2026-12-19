# -*- coding: utf-8 -*-
import io

# ---------- 单位名 ----------
p = r"_work\story\build_docx.py"
t = io.open(p, encoding="utf-8").read()
old = 'cover_line("参赛单位", "＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿")'
assert old in t
t = t.replace(old, 'cover_line("参赛单位", "广东培正学院")')
io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("unit ok")

# ---------- 旧作品归档 ----------
import os, shutil
root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
src_dir = os.path.join(root, "03_文档")
dst_dir = os.path.join(src_dir, "前作_广州浮雕视觉系列")
os.makedirs(dst_dir, exist_ok=True)
for fn in ["凿光_广州浮雕AI视觉系列_创作方案.docx", "凿光_广州浮雕AI视觉系列_创作方案.pdf"]:
    s = os.path.join(src_dir, fn)
    if os.path.exists(s):
        shutil.move(s, os.path.join(dst_dir, fn))
        print("moved", fn)
