# -*- coding: utf-8 -*-
import glob, os, shutil, subprocess, sys

base = "广东省第六届粤港澳大湾区艺术节各类型作品具体要求"
os.makedirs("_work/doc", exist_ok=True)

mapping = {}
for p in glob.glob(os.path.join(base, "1189-*")):
    name = os.path.basename(p)
    if name.startswith("1189-2"):
        key = "02_表演类.doc"
    elif name.startswith("1189-3"):
        key = "03_艺术作品类.doc"
    elif name.startswith("1189-4"):
        key = "04_数智创新类.doc"
    else:
        continue
    mapping[key] = p

NODE = r"D:\ds\resources\runtime\primary-runtime\dependencies\node\bin\node.exe"
CLI = r"D:\ds\resources\app.asar.unpacked\dsh\node_modules\@deepseek-ai\libreoffice-kit\lib\cli.js"

for key, src in mapping.items():
    doc_src = os.path.join("_work/doc", key)
    shutil.copy2(src, doc_src)
    out = os.path.join("_work/doc", os.path.splitext(key)[0] + ".docx")
    cp = subprocess.run([NODE, CLI, "convert", "--input", doc_src, "--output", out],
                        capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(key, "->", out, "rc=", cp.returncode)
    print((cp.stdout or "")[-500:])
    print((cp.stderr or "")[-500:])
