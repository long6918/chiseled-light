# -*- coding: utf-8 -*-
"""Patient generator: retries a scene until the free endpoint grants a slot."""
import sys, os, json, time, urllib.parse, urllib.request, hashlib

sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}

spec = json.load(open("_work/spec_final.json", encoding="utf-8"))
mp = "_work/gen_meta.json"
meta = json.load(open(mp, encoding="utf-8")) if os.path.exists(mp) else {}

def attempt(sc, seed):
    params = {"width": 1024, "height": 576, "model": "sana", "nologo": "true", "seed": seed}
    url = "https://image.pollinations.ai/prompt/%s?%s" % (
        urllib.parse.quote(sc["prompt"], safe=""), urllib.parse.urlencode(params))
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=150) as r:
        return r.read(), url

rounds = 4
for rnd in range(1, rounds + 1):
    pending = [s for s in spec["scenes"] if not (os.path.exists(s["out"]) and os.path.getsize(s["out"]) > 30000)]
    if not pending:
        break
    print("--- round %d, pending: %s" % (rnd, ",".join(s["id"] for s in pending)))
    for sc in pending:
        got = False
        for k in range(10):
            seed = 300 + sc["no"] * 31 + rnd * 17 + k * 3
            try:
                data, url = attempt(sc, seed)
                if len(data) < 30000:
                    raise ValueError("small")
                open(sc["out"], "wb").write(data)
                meta[sc["id"]] = {"no": sc["no"], "title": sc["title"], "sub": sc["sub"],
                                  "material": sc["material"], "prompt": sc["prompt"],
                                  "model": "sana", "size": "1024x576", "seed": seed,
                                  "attempt": k + 1, "round": rnd, "bytes": len(data),
                                  "sha256": hashlib.sha256(data).hexdigest()[:16],
                                  "url": url, "ts": time.strftime("%Y-%m-%d %H:%M:%S")}
                json.dump(meta, open(mp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
                print(sc["id"], "OK", len(data) // 1024, "KB seed", seed)
                got = True
                break
            except Exception as e:
                code = getattr(e, "code", None)
                print(sc["id"], "..", type(e).__name__, code)
                time.sleep(34 if code == 402 else 20)
        if not got:
            print(sc["id"], "MISS in round", rnd)
        time.sleep(52)
print("DONE")

