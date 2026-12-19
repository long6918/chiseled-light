# -*- coding: utf-8 -*-
import json
p = "_work/spec_final.json"
spec = json.load(open(p, encoding="utf-8"))
tune = {
 1: {"particles": 1000, "pstrength": 1.2},
 2: {"particles": 2200, "pstrength": 1.6, "zoom": 1.05},
 3: {"particles": 900, "pstrength": 1.1, "sat": 1.05, "contrast": 0.2},
 4: {"particles": 1200, "pstrength": 1.2, "zoom": 1.22, "cy": 0.46, "sat": 0.82, "contrast": 0.22},
 5: {"particles": 900, "pstrength": 1.1, "sat": 1.28, "zoom": 1.08},
 6: {"particles": 700, "pstrength": 0.8, "sat": 1.02, "contrast": 0.2},
 7: {"particles": 800, "pstrength": 0.8, "contrast": 0.2},
 8: {"particles": 2200, "pstrength": 1.4, "contrast": 0.2},
}
for s in spec["scenes"]:
    s.update(tune.get(s["no"], {}))
json.dump(spec, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("tuned", [s["no"] for s in spec["scenes"]])
