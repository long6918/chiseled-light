# -*- coding: utf-8 -*-
"""打最终提交包（排除开发中间物与第三方参考图）。"""
import os, sys, zipfile, subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.stdout.reconfigure(encoding="utf-8")

SUF = "_外院创设黄萍萍"
ROOTIN = "凿光·第九次显影" + SUF
ZIP = os.path.join(ROOT, "凿光·第九次显影" + SUF + ".zip")

KEEP_DIRS = ["01_作品", "02_总览", "03_文档", "04_过程档案", "05_H5演示"]
KEEP_FILES = ["README_交付说明.md"]
SKIP_NAMES = {"05_H5演示.zip"}

if os.path.exists(ZIP):
    os.remove(ZIP)

n = 0
tot = 0
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for d in KEEP_DIRS:
        base = os.path.join(ROOT, d)
        if not os.path.isdir(base):
            print("缺目录", d)
            continue
        for cur, dirs, files in os.walk(base):
            dirs[:] = [x for x in dirs if x not in ("__pycache__",)]
            for f in files:
                if f in SKIP_NAMES:
                    continue
                src = os.path.join(cur, f)
                rel = os.path.relpath(src, ROOT).replace("\\", "/")
                z.write(src, ROOTIN + "/" + rel)
                n += 1
                tot += os.path.getsize(src)
    for f in KEEP_FILES:
        src = os.path.join(ROOT, f)
        if os.path.exists(src):
            z.write(src, ROOTIN + "/" + f)
            n += 1
            tot += os.path.getsize(src)

print("打包完成")
print("  文件数 %d" % n)
print("  原始  %.1f MB" % (tot / 1048576))
print("  压缩后 %.1f MB" % (os.path.getsize(ZIP) / 1048576))
print("  ->", ZIP)

# 校验：能否正常列出、有无 0 字节
bad = []
with zipfile.ZipFile(ZIP) as z:
    infos = z.infolist()
    for i in infos:
        if i.file_size == 0:
            bad.append(i.filename)
    print("  条目数 %d，最大文件 %s (%.1f MB)" % (
        len(infos), max(infos, key=lambda x: x.file_size).filename,
        max(infos, key=lambda x: x.file_size).file_size / 1048576))
    tops = sorted({i.filename.split("/")[1] for i in infos if i.filename.count("/") >= 1})
    print("  顶层：", "、".join(tops))
if bad:
    print("  警告：0 字节文件 ->", bad)
else:
    print("  无 0 字节文件")
