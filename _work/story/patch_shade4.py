# -*- coding: utf-8 -*-
import io, os

os.remove(r"05_H5演示/_shadetest.html") if os.path.exists(r"05_H5演示/_shadetest.html") else None

p = r"05_H5演示/app.js"
t = io.open(p, encoding="utf-8").read()
old = '''    if (start && N[start]) {'''
assert old in t
new = '''    if (Q.get("shadeonly")) {                 // 仅看剪影（调试用）
      var st = document.createElement("style");
      st.textContent = ".panel{height:74%!important}.stage.choosing .panel{height:74%!important}" +
        ".deck,.meter,.hud{display:none!important}";
      document.head.appendChild(st);
      setBG(VIS["N09"]);
      setTimeout(function () { showShade(true); }, 200);
      return;
    }
    if (start && N[start]) {'''
t = t.replace(old, new)
io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("debug hook ok")
