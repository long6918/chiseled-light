# -*- coding: utf-8 -*-
import sys, glob, os

os.makedirs("_work", exist_ok=True)
out = open(os.path.join("_work", "要求原文.txt"), "w", encoding="utf-8")

def dump_docx(path):
    import docx
    out.write("=" * 70 + "\n")
    out.write("FILE: %s\n" % path)
    try:
        d = docx.Document(path)
    except Exception as e:
        out.write("  [ERR] %s\n" % e)
        return
    for para in d.paragraphs:
        t = para.text.strip()
        if t:
            out.write(t + "\n")
    for i, tbl in enumerate(d.tables):
        out.write("--- TABLE %d ---\n" % i)
        for row in tbl.rows:
            out.write(" | ".join(c.text.strip().replace("\n", " ") for c in row.cells) + "\n")

base = "广东省第六届粤港澳大湾区艺术节各类型作品具体要求"
for p in sorted(glob.glob(os.path.join(base, "*"))):
    if os.path.basename(p).startswith("~$"):
        continue
    if p.lower().endswith(".docx"):
        dump_docx(p)
    else:
        out.write("=" * 70 + "\n")
        out.write("FILE (doc, need conversion): %s\n" % p)

out.close()
print("done")
