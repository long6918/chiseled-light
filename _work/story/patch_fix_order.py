# -*- coding: utf-8 -*-
import io

p = r"_work/story/build_docx.py"
t = io.open(p, encoding="utf-8").read()
n = 0


def rep(a, b):
    global t, n
    assert a in t, "NOT FOUND: " + a[:70]
    t = t.replace(a, b)
    n += 1


# 章节顺序：8.1 场景 / 8.2 声音 / 8.3 配乐 / 8.4 时间轴
rep('h2("8.4　配乐：程序化生成")', 'h2("8.3　配乐：程序化生成")')
rep('h2("8.3　时间轴")', 'h2("8.4　时间轴")')
rep('["配乐", "D 羽调式环境音乐，96 秒无缝循环", "程序化生成，见 8.4"]',
    '["配乐", "D 羽调式环境音乐，96 秒无缝循环", "程序化生成，见 8.3"]')
rep('"程序化生成，口径见 8.4"', '"程序化生成，口径见 8.3"')

# 分支图改名
rep('pic = os.path.join(ROOT, "03_文档", "_分支图_src.png")',
    'pic = os.path.join(ROOT, "03_文档", "分支图.png")')

io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("build_docx patched", n)

# build_graph 输出名
p = r"_work/story/build_graph.py"
g = io.open(p, encoding="utf-8").read()
assert '"_分支图_src.png"' in g
g = g.replace('"_分支图_src.png"', '"分支图.png"')
io.open(p, "w", encoding="utf-8", newline="\n").write(g)
print("build_graph patched")
