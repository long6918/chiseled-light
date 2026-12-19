# -*- coding: utf-8 -*-
import io

p = r"_work/story/build_docx.py"
t = io.open(p, encoding="utf-8").read()
n = 0
for a, b in [
    ("story_graph.json` 与 `data.js` 双向可换", "story_graph.json 与 data.js 双向可换"),
    ("配乐由 `_work/story/make_music.py` 合成", "配乐由 _work/story/make_music.py 合成"),
    ("替换 `bgm.mp3` 即可", "替换 bgm.mp3 即可"),
]:
    assert a in t, a
    t = t.replace(a, b)
    n += 1
io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("patched", n)
