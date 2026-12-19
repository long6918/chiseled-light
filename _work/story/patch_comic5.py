# -*- coding: utf-8 -*-
import io

p = r"05_H5演示/app.js"
t = io.open(p, encoding="utf-8").read()

old = '''    c.innerHTML = '<div class="line"></div><div class="tag">AI 生成 · 演示回落文本</div>';'''
assert old in t
t = t.replace(old, '''    c.innerHTML = '<div class="crack-cap">从石头里读出来的</div>' +
                  '<div class="line"></div>' +
                  '<div class="tag">AI 生成 · 演示回落文本</div>';''')
io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("js ok")

p = r"05_H5演示/style.css"
c = io.open(p, encoding="utf-8").read()

old = '''  -webkit-overflow-scrolling:touch;scrollbar-width:none;
  padding:4px 0 6px;
}'''
assert old in c
c = c.replace(old, '''  -webkit-overflow-scrolling:touch;scrollbar-width:none;
  padding:4px 0 6px;
  mask-image:linear-gradient(to bottom,transparent 0,#000 16px,#000 100%);
  -webkit-mask-image:linear-gradient(to bottom,transparent 0,#000 16px,#000 100%);
}''')

old2 = '''.crack .tag{margin-top:16px;'''
assert old2 in c
c = c.replace(old2, '''.crack .crack-cap{
  margin-bottom:20px;font:700 9.5px/1 "Noto Sans SC",sans-serif;
  letter-spacing:.24em;color:#8a7d66;text-transform:none;
}
.crack .tag{margin-top:16px;''')

io.open(p, "w", encoding="utf-8", newline="\n").write(c)
print("css ok")
