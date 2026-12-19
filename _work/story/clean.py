# -*- coding: utf-8 -*-
import io

p = r"05_H5演示/app.js"
t = io.open(p, encoding="utf-8").read()
old = '        if (it.vk && (it.k === "narr" || true)) speak(it.vk, it.w);'
assert old in t
t = t.replace(old, "        if (it.vk) speak(it.vk, it.w);")
io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("cleaned")
