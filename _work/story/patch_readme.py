# -*- coding: utf-8 -*-
import io

p = r"README_交付说明.md"
t = io.open(p, encoding="utf-8").read()
old = "| `05_H5演示/` | **可运行的 H5 demo**。纯静态、零依赖，双击 `index.html` 即开；含 14 节点全流程、光量条、AI 生成点（演示回落）、4 结局。详见该目录的 `README.md` |"
new = ("| `05_H5演示/` | **可运行的 H5 demo（漫画分格版）**。纯静态、零依赖，双击 `index.html` 即开；"
       "纸底墨框、气泡对话、十格光量尺、14 节点全流程、AI 生成点（演示回落）、4 结局。"
       "场景图为八幅成片经“提亮—平涂—网点”处理后的明亮印刷版（`img_c/`）。详见该目录的 `README.md` |")
assert old in t, "anchor not found"
io.open(p, "w", encoding="utf-8", newline="\n").write(t.replace(old, new))
print("readme ok")
