# -*- coding: utf-8 -*-
import io

p = r"README_交付说明.md"
t = io.open(p, encoding="utf-8").read()
old = "| `03_文档/_分支图_src.png` | 分支结构图源文件（docx 内已嵌入为图 1） |"
assert old in t
t = t.replace(old, "| `03_文档/分支图.png` | 分支结构图（docx 内已嵌入为图 1） |")
io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("main readme ok")

p = r"05_H5演示/README.md"
d = io.open(p, encoding="utf-8").read()
old2 = "| `img/01—08.jpg` | 原始场景图（暗调，保留备查） |\n"
assert old2 in d
d = d.replace(old2, "")
old3 = "| `img_c/01—08.jpg` | **漫画处理版，页面实际使用** |"
assert old3 in d
d = d.replace(old3, "| `img_c/01—08.jpg` | 场景图（漫画处理版，页面实际使用）；原图在 `01_作品/无字版/` |")
io.open(p, "w", encoding="utf-8", newline="\n").write(d)
print("demo readme ok")
