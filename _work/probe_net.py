# -*- coding: utf-8 -*-
import urllib.request, urllib.parse, socket, os, time

os.makedirs("_work/probe", exist_ok=True)

def probe(url, name, timeout=60):
    t0 = time.time()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = r.read()
            ct = r.headers.get("Content-Type")
            status = r.status
        p = os.path.join("_work/probe", name)
        open(p, "wb").write(data)
        print("OK  %-28s status=%s type=%s bytes=%d %.1fs" % (name, status, ct, len(data), time.time() - t0))
        return p
    except Exception as e:
        print("ERR %-28s %s: %s" % (name, type(e).__name__, str(e)[:200]))
        return None

q = urllib.parse.quote("a red brick carving of a phoenix, lingnan architecture")
probe("https://image.pollinations.ai/prompt/%s?width=512&height=512&nologo=true&seed=1" % q, "pollinations_test.jpg", 90)
