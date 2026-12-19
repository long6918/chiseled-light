# -*- coding: utf-8 -*-
"""Preview a plate with an alternate raw + crop override."""
import sys, json
sys.path.insert(0, "_work")
import numpy as np
import render as R

spec = json.load(open("_work/spec_final.json", encoding="utf-8"))
no = int(sys.argv[1]); raw = sys.argv[2]
ov = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
sc = dict([s for s in spec["scenes"] if s["no"] == no][0])
sc.update(ov)
sc["out"] = raw
rng = np.random.default_rng(1000 + no)
img = R.render(sc, None, rng)
plate = R.typography(img.convert("RGBA"), sc).convert("RGB")
out = "_work/preview_%02d.jpg" % no
plate.save(out, quality=93, subsampling=1)
print("ok", out)
