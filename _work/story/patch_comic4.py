# -*- coding: utf-8 -*-
import io

# ---------- index.html：把 AI 标识提到 stage 级，永远压在最上层 ----------
p = r"05_H5演示/index.html"
h = io.open(p, encoding="utf-8").read()
badge = '''        <div class="aibadge" title="本作品含 AI 生成内容">
          <b>AI生成</b><i>AI-GENERATED</i>
        </div>
'''
assert badge in h
h = h.replace(badge, "")
anchor = '''    <!-- 页眉 -->'''
assert anchor in h
h = h.replace(anchor, '''    <!-- 显式标识：常驻最上层，任何覆盖层都盖不住 -->
    <div class="aibadge" title="本作品含 AI 生成内容">
      <b>AI生成</b><i>AI-GENERATED</i>
    </div>

    <!-- 页眉 -->''')
io.open(p, "w", encoding="utf-8", newline="\n").write(h)
print("html ok")

# ---------- app.js：删掉结局页自带的标识 ----------
p = r"05_H5演示/app.js"
t = io.open(p, encoding="utf-8").read()
old = '''    var bd = el("div", "aibadge end-badge");
    bd.innerHTML = "<b>AI生成</b><i>AI-GENERATED</i>";
    bd.style.cssText = "position:absolute;right:12px;top:12px;z-index:12;" +
      "display:flex;flex-direction:column;align-items:center;line-height:1;" +
      "background:#be3a2b;color:#fff;border:2px solid #fff;outline:2px solid #be3a2b;" +
      "padding:4px 6px 3px;transform:rotate(1.4deg);box-shadow:2px 2px 0 rgba(27,25,22,.55);";
    stage.appendChild(bd);
'''
assert old in t
t = t.replace(old, "")
t = t.replace('''    var ob = stage.querySelector(".end-badge");
    if (ob) ob.remove();
''', "")
io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("js ok")

# ---------- style.css ----------
p = r"05_H5演示/style.css"
c = io.open(p, encoding="utf-8").read()


def rep(old_, new_):
    global c
    assert old_ in c, "CSS NOT FOUND: " + old_[:60]
    c = c.replace(old_, new_)


# 标识：左上角常驻、z 最高
rep('''.aibadge{
  position:absolute;right:5px;bottom:5px;z-index:3;''',
    '''.aibadge{
  position:absolute;right:13px;top:13px;z-index:20;''')

# 对白气泡：短句收窄
rep('''.bubble{
  position:relative;margin:0 0 15px;padding:8px 12px 9px;''',
    '''.bubble{
  position:relative;width:fit-content;max-width:100%;
  margin:0 0 15px;padding:8px 12px 9px;''')

# 剧本：底对齐（短内容贴底，长内容正常滚动）
rep('''.script{
  flex:1 1 auto;min-height:0;overflow-y:auto;overflow-x:hidden;''',
    '''.script{
  flex:1 1 auto;min-height:0;display:flex;flex-direction:column;
  overflow-y:auto;overflow-x:hidden;''')
rep('''.script::-webkit-scrollbar{display:none}''',
    '''.script::-webkit-scrollbar{display:none}
.script > *:first-child{margin-top:auto}''')

# 裂缝页：实底纸，不再半透
rep('''  opacity:0;transition:opacity .7s ease;pointer-events:none;
  background:rgba(246,239,224,.94);
}''',
    '''  opacity:0;transition:opacity .5s ease;pointer-events:none;
  background:var(--paper);
  background-image:radial-gradient(rgba(27,25,22,.055) 1px,transparent 1px);
  background-size:5px 5px;
}''')

# 结局页：让出标识位置
rep('''  padding:18px 18px 34px;
  opacity:0;transition:opacity .7s ease;''',
    '''  padding:58px 18px 34px;
  opacity:0;transition:opacity .7s ease;''')

io.open(p, "w", encoding="utf-8", newline="\n").write(c)
print("css ok")
