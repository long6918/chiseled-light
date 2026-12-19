# -*- coding: utf-8 -*-
"""Lock the final raw for each scene, refresh metadata, tune crops."""
import json, os, hashlib, time

spec = json.load(open("_work/spec_final.json", encoding="utf-8"))
meta = json.load(open("_work/gen_meta.json", encoding="utf-8"))

FIN = {
 1: dict(out="_work/gen/s1c.jpg", seed=800, variant="v3", prompt=
    "a colourful glazed ceramic relief panel of a dragon and two Chinese opera figures, turquoise amber and gold glaze, mounted on a temple wall, dark background, warm golden light from the left and magenta rim light, macro photograph, ultra detailed",
    zoom=1.02, cy=0.5, sat=1.16, contrast=0.2, particles=1100, pstrength=1.2),
 2: dict(out="_work/gen/s2.jpg", seed=379, variant="v1",
    zoom=1.05, sat=1.04, contrast=0.17, particles=2200, pstrength=1.6),
 3: dict(out="_work/gen/s3b.jpg", seed=1100, variant="v2", prompt=
    "a gilt relief carving panel of a Cantonese opera warrior in armour, gold leaf on black lacquer, deep shadows, warm amber side light, dark background, macro photograph, ultra detailed",
    zoom=1.06, cy=0.46, sat=1.12, contrast=0.22, particles=1000, pstrength=1.1),
 4: dict(out="_work/gen/s4b.jpg", seed=700, variant="v2", prompt=
    "a weathered granite Chinese guardian lion statue sitting on a stone pedestal in front of a temple gate, moss and chisel marks, moonlight and cold blue rim light, dark background, ultra detailed stone texture, cinematic photograph",
    zoom=1.12, cy=0.46, sat=0.86, contrast=0.22, particles=1300, pstrength=1.2),
 5: dict(out="_work/gen/s5.jpg", seed=472, variant="v1",
    zoom=1.1, sat=1.3, contrast=0.17, particles=900, pstrength=1.1),
 6: dict(out="_work/gen/s6.jpg", seed=503, variant="v1",
    zoom=1.0, sat=1.04, contrast=0.2, particles=700, pstrength=0.85),
 7: dict(out="_work/gen/s7b.jpg", seed=700, variant="v2", prompt=
    "a long grey stone relief frieze carved with a river landscape and dragon boats, mounted on a low wall along a city street at night, wet pavement with neon reflections, tall glass skyscrapers above, a few pedestrians, wide shot, cinematic",
    zoom=1.04, sat=0.98, contrast=0.2, particles=800, pstrength=0.8),
 8: dict(out="_work/gen/s8b.jpg", seed=934, variant="v2", prompt=
    "a tall slender twisted lattice television tower glowing magenta and cyan in the far distance at night, thousands of glowing particles rising toward it from a half dissolved carved stone wall in the foreground, mist, cinematic, long exposure",
    zoom=1.0, contrast=0.2, particles=1900, pstrength=1.35),
}

for s in spec["scenes"]:
    f = dict(FIN[s["no"]])
    if "prompt" in f:
        s["prompt"] = f["prompt"]
    for k in ("out", "seed", "zoom", "cy", "sat", "contrast", "particles", "pstrength"):
        if k in f:
            s[k] = f[k]
    p = s["out"]
    data = open(p, "rb").read()
    meta[s["id"]] = {
        "no": s["no"], "title": s["title"], "sub": s["sub"], "material": s["material"],
        "prompt": s["prompt"], "model": "sana", "size": "1024x576", "seed": f["seed"],
        "variant": f["variant"], "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest()[:16],
        "file": os.path.basename(p), "ts": "2026-11-02",
    }

json.dump(spec, open("_work/spec_final.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(meta, open("_work/gen_meta.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("locked finals:", [(s["no"], os.path.basename(s["out"])) for s in spec["scenes"]])
