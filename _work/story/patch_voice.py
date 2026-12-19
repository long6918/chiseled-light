# -*- coding: utf-8 -*-
import io

p = r"_work\story\make_voice.py"
t = io.open(p, encoding="utf-8").read()
old = '''    "九叔": ("zh-CN-YunyeNeural", "-14%", "-4Hz"),'''
assert old in t
t = t.replace(old, '''    "九叔": ("zh-CN-YunjianNeural", "-20%", "-6Hz"),''')

old2 = '''    path = os.path.join(OUTDIR, key.replace(":", "_") + ".mp3")
    async with sem:'''
assert old2 in t
t = t.replace(old2, '''    path = os.path.join(OUTDIR, key.replace(":", "_") + ".mp3")
    if os.path.exists(path) and os.path.getsize(path) > 1200:
        done.append((key, path, os.path.getsize(path)))
        return
    async with sem:''')
io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("patched")
