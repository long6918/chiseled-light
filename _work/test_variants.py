# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, "_work")
from gen import gen

tests = [
    ("t_a", "macro photograph of the glazed ceramic roof ridge of a Cantonese ancestral hall, colourful Shiwan pottery figurines of warriors riding a dragon, weathered enamel, dark grey roof tiles behind, warm golden candle light from the left, magenta and cyan neon rim light on the right, shallow depth of field, ultra detailed, cinematic", 1024, 576),
    ("t_b", "close up photo of colourful ceramic temple roof figurines, Lingnan architecture detail, Chen Clan Ancestral Hall Guangzhou, chipped enamel glaze, warm amber light, teal neon glow, film grain, high detail", 1024, 576),
    ("t_c", "macro photograph of a grey brick carving panel with peonies and a magpie, Chinese ancestral hall wall, deep chiselled lines, aged stone, raking side light, glowing cyan particles rising from the carved grooves, dark background, ultra detailed", 1024, 576),
    ("t_d", "photo of a stone lion statue at a Chinese temple gate, weathered granite, moss, night, cold blue light glowing from cracks in the stone, wet ground reflections, cinematic", 1536, 864),
]
for tid, p, w, h in tests:
    r = gen(p, "_work/gen/%s.jpg" % tid, w, h, seed=7, model="flux")
    print(tid, r.get("ok"), r.get("bytes"), r.get("error", ""))
