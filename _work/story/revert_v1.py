# -*- coding: utf-8 -*-
"""回滚到上一版（v1：明亮平涂+网点）。"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.stdout.reconfigure(encoding="utf-8")
from comicize import make, SRC, MAP, ROOT
import numpy as np

BASE = dict(gamma=0.66, lo=0.13, sat=0.95, bright=1.00, levels=5, dot=0.38, ink=0.78, warm=0.07)
outdir = os.path.join(ROOT, "05_H5演示", "img_c")
for k, fn in MAP.items():
    cfg = dict(BASE)
    im = make(os.path.join(SRC, fn), w=1280, **cfg)
    lum = float(np.asarray(im, np.float32).mean())
    for _ in range(3):
        if lum >= 118:
            break
        cfg["lo"] = min(0.42, cfg["lo"] + 0.07)
        cfg["sat"] = max(0.80, cfg["sat"] - 0.03)
        im = make(os.path.join(SRC, fn), w=1280, **cfg)
        lum = float(np.asarray(im, np.float32).mean())
    im.save(os.path.join(outdir, k + ".jpg"), quality=86, optimize=True, progressive=True)
    print("v1", k, "meanL=%.0f" % lum, os.path.getsize(os.path.join(outdir, k + ".jpg")) // 1024, "KB")
