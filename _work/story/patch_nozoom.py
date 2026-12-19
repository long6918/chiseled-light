# -*- coding: utf-8 -*-
"""去掉 zoompan（抖动来源），改为静止画面硬切。"""
import io, os

p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "film_encode.py")
t = io.open(p, encoding="utf-8").read()

start = t.index('    z = "min(1.0+0.055*on/%d,1.055)"')
end = t.index('    if ok:\n        segs.append(clip)')
new = '''    ok = run(["-y", "-loop", "1", "-i", fr["png"], "-t", "%.2f" % dur,
              "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
              "-pix_fmt", "yuv420p", "-r", "30", clip], fr["name"])
'''
t = t[:start] + new + t[end:]
io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("已改为静止画面")
