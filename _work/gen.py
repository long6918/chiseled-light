# -*- coding: utf-8 -*-
"""Reusable image generation harness (pollinations/flux). Writes raw files + metadata."""
import sys, os, json, time, urllib.parse, urllib.request, hashlib

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}

def gen(prompt, out_path, width=1280, height=720, seed=0, model="flux", timeout=240, attempts=3):
    q = urllib.parse.quote(prompt)
    params = {"width": width, "height": height, "model": model, "nologo": "true"}
    if seed:
        params["seed"] = seed
    url = "https://image.pollinations.ai/prompt/%s?%s" % (q, urllib.parse.urlencode(params))
    last = None
    for k in range(attempts):
        t0 = time.time()
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = r.read()
            if len(data) < 20000:
                raise ValueError("too small: %d" % len(data))
            os.makedirs(os.path.dirname(out_path), exist_ok=True)
            open(out_path, "wb").write(data)
            return {"ok": True, "path": out_path, "bytes": len(data),
                    "sec": round(time.time() - t0, 1), "url": url,
                    "sha256": hashlib.sha256(data).hexdigest()[:16]}
        except Exception as e:
            last = "%s: %s" % (type(e).__name__, str(e)[:150])
            time.sleep(4 + k * 6)
    return {"ok": False, "path": out_path, "error": last, "url": url}

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    only = sys.argv[2] if len(sys.argv) > 2 else None
    meta_path = "_work/gen_meta.json"
    meta = json.load(open(meta_path, encoding="utf-8")) if os.path.exists(meta_path) else {}
    for s in spec:
        if only and s["id"] != only:
            continue
        r = gen(s["prompt"], s["out"], s.get("w", 1280), s.get("h", 720), s.get("seed", 0), s.get("model", "flux"))
        meta[s["id"]] = {**{k: v for k, v in s.items() if k != "prompt"}, "prompt": s["prompt"], "result": r,
                         "ts": time.strftime("%Y-%m-%d %H:%M:%S")}
        json.dump(meta, open(meta_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(s["id"], r.get("ok"), r.get("bytes"), r.get("sec"), r.get("error", ""))
