# -*- coding: utf-8 -*-
import io, os

p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "film_encode.py")
t = io.open(p, encoding="utf-8").read()
old = 'OUT = os.path.join(ROOT, "03_文档", "凿光·第九次显影_展示视频.mp4")'
new = 'OUT = os.path.join(ROOT, "03_文档", "凿光·第九次显影_展示视频_外院创设黄萍萍.mp4")'
assert old in t, "OUT line"
io.open(p, "w", encoding="utf-8", newline="\n").write(t.replace(old, new))
print("OUT 已改名")
