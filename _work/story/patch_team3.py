# -*- coding: utf-8 -*-
import io

p = r"_work\story\build_docx.py"
t = io.open(p, encoding="utf-8").read()
n = 0


def rep(a, b):
    global t, n
    assert a in t, "NOT FOUND: " + a[:60]
    t = t.replace(a, b)
    n += 1


rep('''table(["角色", "建议专业", "核心贡献", "占比"], TEAM, [3.2, 5.2, 7.0, 1.8], font_size=8.6,
      align_center_cols=(3,))''',
    '''table(["成员", "年级 / 专业", "核心贡献", "占比"], TEAM, [3.2, 5.2, 7.0, 1.8], font_size=8.6,
      align_center_cols=(0, 3))''')

rep('''     "比“六个专业各切一块”更接近学科融合的本意。", indent=0.74)''',
    '''     "比“按名册上的专业各切一块”更接近学科融合的本意。", indent=0.74)''')

io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("patched", n)

# ---------- 主 README ----------
p = r"README_交付说明.md"
d = io.open(p, encoding="utf-8").read()
old = "1. **封面信息**：`03_文档` 封面与总览海报里的\"参赛单位 / 团队署名\"是下划线占位，填上学校与成员（2—8 人，不同专业）。"
if old in d:
    d = d.replace(old, "1. ~~封面信息~~ 已填：广东培正学院 / 外院创设 / 王梓欣、黄萍萍、蔡梓桓、黎雅文、张一凡。"
                        "**但附件 4 要求「2—8 名不同专业学生」，本队 5 人同属外国语学院，此项有合规风险，见下。**")
    print("readme item1 ok")
else:
    print("WARN readme anchor")
d = d.replace("**参赛单位：广东培正学院**", "**参赛单位：广东培正学院　·　团队：外院创设（5 人，外国语学院）**")
io.open(p, "w", encoding="utf-8", newline="\n").write(d)
print("readme ok")
