# -*- coding: utf-8 -*-
"""Targeted re-shoots with revised prompts; saved as <id>b.jpg."""
import sys, os, json, time, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}

jobs = [
    ("s1b", "a colourful glazed ceramic roof ridge ornament of two Cantonese opera warriors riding a dragon, chipped turquoise amber and gold enamel, perched on dark grey roof tiles, warm golden light from the left, magenta neon rim light on the right, night, macro photograph, ultra detailed"),
    ("s4b", "a weathered granite Chinese guardian lion statue sitting on a stone pedestal in front of a temple gate, moss and chisel marks, moonlight and cold blue rim light, dark background, ultra detailed stone texture, cinematic photograph"),
    ("s7b", "a long grey stone relief frieze carved with a river landscape and dragon boats, mounted on a low wall along a city street at night, wet pavement with neon reflections, tall glass skyscrapers above, a few pedestrians, wide shot, cinematic"),
]

for jid, prompt in jobs:
    out = "_work/gen/%s.jpg" % jid
    for k in range(8):
        seed = 700 + k * 11
        params = {"width": 1024, "height": 576, "model": "sana", "nologo": "true", "seed": seed}
        url = "https://image.pollinations.ai/prompt/%s?%s" % (urllib.parse.quote(prompt, safe=""),
                                                             urllib.parse.urlencode(params))
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=150) as r:
                data = r.read()
            if len(data) < 30000:
                raise ValueError("small")
            open(out, "wb").write(data)
            print(jid, "OK", len(data) // 1024, "KB seed", seed)
            break
        except Exception as e:
            print(jid, "..", type(e).__name__, getattr(e, "code", ""))
            time.sleep(34)
    time.sleep(45)
print("DONE")
