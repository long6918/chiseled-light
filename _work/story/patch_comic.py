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


# 1) 变量：去掉 meterFill / more
rep('''  var meterFill = $("#meterFill"), meterVal = $("#meterVal"), marks = $("#marks");''',
    '''  var meterBar = $("#meterBar"), meterVal = $("#meterVal"), marks = $("#marks");
  var more = $("#more") || { classList: { add: function () {}, remove: function () {} } };''')

rep('''  var more = $("#more"), clockEl = $("#clock");''',
    '''  var clockEl = $("#clock"), panelNum = $("#panelNum");''')

# 2) 光量：十格
rep('''  function paintMeter() {
    var pct = Math.max(0, Math.min(100, S.lumen));
    meterFill.style.width = pct + "%";
    meterVal.textContent = pct;
    $("#stage").querySelector(".meter").classList.toggle("low", pct > 0 && pct < 20);
  }''',
    '''  function paintMeter() {
    var pct = Math.max(0, Math.min(100, S.lumen));
    var segs = meterBar.querySelectorAll("i");
    var lit = Math.round(pct / 10);
    for (var i = 0; i < segs.length; i++) segs[i].classList.toggle("on", i < lit);
    meterVal.textContent = pct;
    meterBar.classList.toggle("low", pct > 0 && pct < 25);
  }''')

# 3) beatEl：旁白=字幕框，对白=气泡
rep('''  function beatEl(kind, who, text) {
    var p = el("p", "beat " + kind);
    if (kind === "dial") {
      if (who === "阿光") p.classList.add("guang");
      else if (who === "九叔") p.classList.add("jiu");
      else p.classList.add("you");
      var w = el("span", "who", who + "：");
      p.appendChild(w);
      var t = el("span", "line");
      p.appendChild(t);
      p._target = t;
      return p;
    }
    p._target = p;
    return p;
  }''',
    '''  function beatEl(kind, who) {
    if (kind === "dial") {
      var b = el("div", "bubble");
      if (who === "阿光") b.classList.add("guang");
      else if (who === "九叔") b.classList.add("jiu");
      else b.classList.add("you");
      b.appendChild(el("span", "who", who + "："));
      var t = el("span", "line");
      b.appendChild(t);
      b._target = t;
      return b;
    }
    var c = el("div", "cap");
    c._target = c;
    return c;
  }''')

# 4) 选项：钥匙格 + bodyBox
rep('''        var dot = el("span", "dot");
        var body = el("span", "body");
        var lab = el("span", "label");
        var kt = (c.key === "→") ? "" : c.key;
        lab.innerHTML = '<span class="key">' + esc(kt) + "</span>" + esc(c.label);
        body.appendChild(lab);''',
    '''        var kt = (c.key === "→") ? "›" : c.key;
        b.appendChild(el("span", "key", kt));
        var body = el("span", "bodyBox");
        var lab = el("span", "label", c.label);
        body.appendChild(lab);''')

rep('''        b.appendChild(dot); b.appendChild(body);''', '''        b.appendChild(body);''')

# 5) 走格号
rep('''    S.node = id;
    nodeClock(id);''',
    '''    S.node = id;
    nodeClock(id);
    if (panelNum) panelNum.textContent = id.toUpperCase();''')

# 6) 标题卡重做
rep('''    t.innerHTML = '<div class="tc-en">CHISELED LIGHT</div>' +
                  '<div class="tc-zh">第九次显影</div>' +
                  '<div class="tc-sub">THE NINTH IMPRESSION</div>';
    t.style.cssText = "position:absolute;left:0;right:0;top:32%;text-align:center;z-index:5;" +
      "opacity:0;transition:opacity 1.6s ease;pointer-events:none;" +
      "font-family:'Noto Serif SC','Songti SC',SimSun,serif;";
    t.querySelector(".tc-en").style.cssText = "font-size:9.5px;letter-spacing:.42em;color:#3f6f7d;margin-bottom:14px;font-family:'Noto Sans SC',sans-serif;";
    t.querySelector(".tc-zh").style.cssText = "font-size:clamp(30px,10vw,38px);font-weight:700;letter-spacing:.34em;color:#f4eee2;text-shadow:0 0 40px rgba(255,200,140,.22);";
    t.querySelector(".tc-sub").style.cssText = "font-size:9px;letter-spacing:.34em;color:#5d5750;margin-top:12px;font-family:'Noto Sans SC',sans-serif;";''',
    '''    t.innerHTML = '<div class="tc-en">CHISELED LIGHT</div>' +
                  '<div class="tc-zh">第九次显影</div>' +
                  '<div class="tc-sub">THE NINTH IMPRESSION</div>';
    t.style.cssText = "position:absolute;left:0;right:0;top:0;height:38.5%;z-index:5;" +
      "display:flex;flex-direction:column;align-items:center;justify-content:center;" +
      "opacity:0;transition:opacity 1.0s ease;pointer-events:none;" +
      "font-family:'Noto Serif SC','Songti SC',SimSun,serif;";
    t.querySelector(".tc-en").style.cssText = "font-size:10px;letter-spacing:.4em;color:#be3a2b;margin-bottom:10px;font-family:'Noto Sans SC',sans-serif;font-weight:700;";
    t.querySelector(".tc-zh").style.cssText = "font-size:31px;font-weight:700;letter-spacing:.3em;color:#1b1916;";
    t.querySelector(".tc-sub").style.cssText = "font-size:8.5px;letter-spacing:.3em;color:#8a7d66;margin-top:9px;font-family:'Noto Sans SC',sans-serif;";''')

io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("patched", n)
