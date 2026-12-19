# -*- coding: utf-8 -*-
import glob, os, shutil, subprocess

base = "广东省第六届粤港澳大湾区艺术节各类型作品具体要求"
os.makedirs("_work", exist_ok=True)
for p in glob.glob(os.path.join(base, "1189-*")):
    tgt = os.path.join("_work", os.path.basename(p))
    try:
        shutil.copy2(p, tgt)
        print("COPIED:", os.path.basename(p), os.path.getsize(tgt))
    except Exception as e:
        print("FAIL:", os.path.basename(p), e)
