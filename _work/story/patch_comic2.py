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


# 1) 可靠的“滚到底”
rep('''  function clearScript() { script.innerHTML = ""; }''',
    '''  function clearScript() { script.innerHTML = ""; }

  function scrollBottom() {
    requestAnimationFrame(function () {
      script.scrollTop = script.scrollHeight;
      requestAnimationFrame(function () { script.scrollTop = script.scrollHeight; });
    });
    setTimeout(function () { script.scrollTop = script.scrollHeight; }, 60);
  }''')

rep('''        script.appendChild(p);
        requestAnimationFrame(function(){ script.scrollTop = script.scrollHeight; });
        // 让新元素先进入布局，再触发过渡''',
    '''        script.appendChild(p);
        scrollBottom();
        // 让新元素先进入布局，再触发过渡''')

rep('''        script.scrollTop = script.scrollHeight;
        S.phase = "choices"; done(); return;''',
    '''        scrollBottom();
        S.phase = "choices"; done(); return;''')

# 2) 选项出现时收紧分格，把版面让给文字
rep('''      choices.innerHTML = "";
      choices.classList.add("on");
      S.phase = "choices";''',
    '''      choices.innerHTML = "";
      choices.classList.add("on");
      document.getElementById("stage").classList.add("choosing");
      S.phase = "choices";''')

rep('''            choices.classList.remove("on"); choices.innerHTML = "";''',
    '''            choices.classList.remove("on"); choices.innerHTML = "";
            document.getElementById("stage").classList.remove("choosing");''')

rep('''      clearTimeout(idleTimer);
            choices.classList.remove("on");''',
    '''      clearTimeout(idleTimer);
            choices.classList.remove("on");''')

# 3) 每次切节点时复位
rep('''    clearScript(); choices.innerHTML = ""; choices.classList.remove("on");''',
    '''    clearScript(); choices.innerHTML = ""; choices.classList.remove("on");
    document.getElementById("stage").classList.remove("choosing");''')

io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("patched", n)
