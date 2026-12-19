# -*- coding: utf-8 -*-
import glob, os, shutil, subprocess, docx

NODE = r"D:\ds\resources\runtime\primary-runtime\dependencies\node\bin\node.exe"
CLI = r"D:\ds\resources\app.asar.unpacked\dsh\node_modules\@deepseek-ai\libreoffice-kit\lib\cli.js"
base = "广东省第六届粤港澳大湾区艺术节各类型作品具体要求"

# retry 03
for p in glob.glob(os.path.join(base, "1189-3*")):
    src = os.path.join("_work/doc", "03_艺术作品类.doc")
    shutil.copy2(p, src)
    out = os.path.join("_work/doc", "03_艺术作品类.docx")
    if os.path.exists(out):
        os.remove(out)
    cp = subprocess.run([NODE, CLI, "convert", "--input", src, "--output", out],
                        capture_output=True, text=True, encoding="utf-8", errors="replace")
    print("retry 03 rc=", cp.returncode, (cp.stderr or "")[:300])

buf = []
for f in ["_work/doc/02_表演类.docx", "_work/doc/03_艺术作品类.docx", "_work/doc/04_数智创新类.docx"]:
    buf.append("=" * 72)
    buf.append("FILE: " + f)
    if not os.path.exists(f):
        buf.append("  [MISSING]")
        continue
    d = docx.Document(f)
    for para in d.paragraphs:
        t = para.text.strip()
        if t:
            buf.append(t)
    for i, tbl in enumerate(d.tables):
        buf.append("--- TABLE %d ---" % i)
        for row in tbl.rows:
            buf.append(" | ".join(c.text.strip().replace("\n", " ") for c in row.cells))

open("_work/要求原文.txt", "w", encoding="utf-8").write("\n".join(buf))
print("written, chars=", len("\n".join(buf)))
