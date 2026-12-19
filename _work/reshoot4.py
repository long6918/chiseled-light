# -*- coding: utf-8 -*-
import sys, time, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
jobs = [
    ("s3b", "a gilt relief carving panel of a Cantonese opera warrior in armour, gold leaf on black lacquer, deep shadows, warm amber side light, dark background, macro photograph, ultra detailed"),
    ("s7e", "a horizontal stone relief frieze band running along the base of a modern glass building, carved with boats and a river landscape, city street at night, wet pavement reflections, pedestrians walking past, cinematic, ultra detailed"),
]
for jid, prompt in jobs:
    out = "_work/gen/%s.jpg" % jid
    for k in range(8):
        seed = 1100 + k * 19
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
            time.sleep(30)
    time.sleep(40)
print("DONE")
