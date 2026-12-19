# -*- coding: utf-8 -*-
"""Sequential generator (sana) with pacing + 402 backoff."""
import sys, os, json, time, urllib.parse, urllib.request, hashlib

sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}

spec = json.load(open("_work/spec_final.json", encoding="utf-8"))
meta_path = "_work/gen_meta.json"
meta = json.load(open(meta_path, encoding="utf-8")) if os.path.exists(meta_path) else {}

ids = sys.argv[1:]
for sc in spec["scenes"]:
    if ids and sc["id"] not in ids:
        continue
    ok = False
    for attempt in range(1, 9):
        t0 = time.time()
        seed = 200 + sc["no"] * 13 + (attempt - 1) * 7
        params = {"width": 1024, "height": 576, "model": "sana", "nologo": "true", "seed": seed}
        url = "https://image.pollinations.ai/prompt/%s?%s" % (
            urllib.parse.quote(sc["prompt"], safe=""), urllib.parse.urlencode(params))
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=180) as r:
                data = r.read()
            if len(data) < 30000:
                raise ValueError("small %d" % len(data))
            os.makedirs(os.path.dirname(sc["out"]), exist_ok=True)
            open(sc["out"], "wb").write(data)
            meta[sc["id"]] = {"no": sc["no"], "title": sc["title"], "sub": sc["sub"],
                              "material": sc["material"], "prompt": sc["prompt"],
                              "model": "sana", "size": "1024x576", "seed": seed,
                              "attempt": attempt, "bytes": len(data),
                              "sha256": hashlib.sha256(data).hexdigest()[:16],
                              "url": url, "ts": time.strftime("%Y-%m-%d %H:%M:%S")}
            json.dump(meta, open(meta_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print(sc["id"], "OK", len(data) // 1024, "KB", round(time.time() - t0, 1), "s")
            ok = True
            break
        except Exception as e:
            code = getattr(e, "code", None)
            print(sc["id"], "fail", attempt, type(e).__name__, code, str(e)[:70])
            time.sleep(60 if code == 402 else 10)
    if not ok:
        print(sc["id"], "GIVE-UP")
    time.sleep(22)
print("DONE")
