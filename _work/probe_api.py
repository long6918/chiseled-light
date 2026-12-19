# -*- coding: utf-8 -*-
import sys, time, urllib.parse, urllib.request, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)

P = "a colourful glazed pottery ridge ornament from a Cantonese temple roof, a dragon fish with a flaming pearl, dark background, warm light, close up, ultra detailed"

def go(tag, url, headers=None, timeout=120):
    t0 = time.time()
    try:
        req = urllib.request.Request(url, headers=headers or {"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = r.read()
        print("%-10s OK   %6d bytes %5.1fs" % (tag, len(data), time.time() - t0))
        return True
    except Exception as e:
        print("%-10s FAIL %s %s %5.1fs" % (tag, type(e).__name__, getattr(e, "code", ""), time.time() - t0))
        return False

q = urllib.parse.quote(P, safe="")
base = "https://image.pollinations.ai/prompt/" + q

go("A-plain", base + "?width=1024&height=576")
time.sleep(18)
go("B-params", base + "?width=1024&height=576&model=sana&nologo=true&seed=213")
time.sleep(18)
go("C-ref", base + "?width=1024&height=576&model=sana&seed=214",
   {"User-Agent": "Mozilla/5.0", "Referer": "https://pollinations.ai/"})
