# -*- coding: utf-8 -*-
import io

p = r"05_H5演示/app.js"
t = io.open(p, encoding="utf-8").read()
n = 0


def rep(old, new):
    global t, n
    assert old in t, "NOT FOUND: " + old[:80]
    t = t.replace(old, new)
    n += 1


# 结局页也要有显式标识（面板被结局页盖住）
rep('''  function showEnding(id) {
    var e = E[id];
    S.phase = "ending";
    clockEl.style.opacity = "0";''',
    '''  function showEnding(id) {
    var e = E[id];
    S.phase = "ending";
    clockEl.style.opacity = "0";
    var bd = el("div", "aibadge end-badge");
    bd.innerHTML = "<b>AI生成</b><i>AI-GENERATED</i>";
    bd.style.cssText = "position:absolute;right:12px;top:12px;z-index:12;" +
      "display:flex;flex-direction:column;align-items:center;line-height:1;" +
      "background:#be3a2b;color:#fff;border:2px solid #fff;outline:2px solid #be3a2b;" +
      "padding:4px 6px 3px;transform:rotate(1.4deg);box-shadow:2px 2px 0 rgba(27,25,22,.55);";
    stage.appendChild(bd);''')

rep('''    var old = stage.querySelector(".ending");
    if (old) old.remove();''',
    '''    var old = stage.querySelector(".ending");
    if (old) old.remove();
    var ob = stage.querySelector(".end-badge");
    if (ob) ob.remove();''')

io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("patched", n)
