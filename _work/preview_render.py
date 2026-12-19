# -*- coding: utf-8 -*-
import sys, json, os
sys.path.insert(0, "_work")
import numpy as np
import render as R

spec = json.load(open("_work/spec_final.json", encoding="utf-8"))
sc = dict(spec["scenes"][1])          # scene 2
sc["out"] = "_work/gen/t_c.jpg"
from PIL import Image
rng = np.random.default_rng(1002)
img = R.render(sc, None, rng)
plate = R.typography(img.convert("RGBA"), sc).convert("RGB")
plate.save("_work/preview_s2.jpg", quality=94, subsampling=1)
print("ok", plate.size)
