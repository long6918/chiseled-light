# -*- coding: utf-8 -*-
import io, os, shutil

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SUF = "_外院创设黄萍萍"

# ---------- 1) 删根目录重复文件 ----------
dup = os.path.join(ROOT, "迭代记录.md")
if os.path.exists(dup):
    os.remove(dup)
    print("删除重复:", dup)

# ---------- 2) 作品介绍：改输出名 + 更新清单里的文件名 ----------
p = os.path.join(ROOT, "_work", "story", "build_intro_doc.py")
t = io.open(p, encoding="utf-8").read()

old_out = 'out = os.path.join(ROOT, "03_文档", "凿光·第九次显影_作品介绍.docx")'
assert old_out in t
t = t.replace(old_out, 'out = os.path.join(ROOT, "03_文档", "凿光·第九次显影_作品介绍%s.docx")' % SUF)

t = t.replace('["凿光·第九次显影_作品介绍.docx（本文件）", "A4，约 10 页", "赛事「作品介绍文档」"]',
              '["凿光·第九次显影_作品介绍%s.docx（本文件）", "A4，约 10 页", "赛事「作品介绍文档」"]' % SUF)
t = t.replace('["凿光·第九次显影_互动叙事脚本.docx / .pdf", "A4，36 页", "叙事脚本（剧本正文、四结局、提示词全文）"]',
              '["凿光·第九次显影_互动叙事脚本%s.docx / .pdf", "A4，36 页", "叙事脚本（剧本正文、四结局、提示词全文）"]' % SUF)
t = t.replace('["凿光·第九次显影_展示视频.mp4", "1920×1080 / 30fps / 3:51 / 37 MB", "赛事「展示视频」"]',
              '["凿光·第九次显影_展示视频%s.mp4", "1920×1080 / 30fps / 3:51 / 37 MB", "赛事「展示视频」"]' % SUF)
io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("作品介绍脚本已更新")

# ---------- 3) 叙事脚本：改输出名 ----------
p = os.path.join(ROOT, "_work", "story", "build_docx.py")
d = io.open(p, encoding="utf-8").read()
old2 = 'out = os.path.join(ROOT, "03_文档", "凿光·第九次显影_互动叙事脚本.docx")'
assert old2 in d
d = d.replace(old2, 'out = os.path.join(ROOT, "03_文档", "凿光·第九次显影_互动叙事脚本%s.docx")' % SUF)
io.open(p, "w", encoding="utf-8", newline="\n").write(d)
print("叙事脚本脚本已更新")
