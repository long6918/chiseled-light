# -*- coding: utf-8 -*-
import io

# ============================================================ index.html
p = r"05_H5演示/index.html"
h = io.open(p, encoding="utf-8").read()
old = '''        <div class="panel-tex"></div>
        <div class="panel-num" id="panelNum"></div>'''
assert old in h
new = '''        <div class="panel-tex"></div>
        <div id="shade" class="shade" aria-hidden="true"></div>
        <div class="panel-num" id="panelNum"></div>'''
h = h.replace(old, new)
io.open(p, "w", encoding="utf-8", newline="\n").write(h)
print("html ok")

# ============================================================ style.css
p = r"05_H5演示/style.css"
c = io.open(p, encoding="utf-8").read()
anchor = '''.panel-num{'''
assert anchor in c
shade_css = '''/* ---------------- 九叔：瓦片拼成的剪影 ---------------- */
.shade{
  position:absolute;inset:0;z-index:2;
  display:flex;align-items:flex-end;justify-content:center;
  padding-bottom:1.5%;
  opacity:0;transition:opacity 1.2s ease;pointer-events:none;
}
.shade.on{opacity:1}
.shade-svg{height:88%;width:auto;max-width:90%;overflow:visible}
.shade .frag{
  animation-name:fragfloat;animation-iteration-count:infinite;
  animation-timing-function:ease-in-out;animation-direction:alternate;
}
@keyframes fragfloat{
  from{translate:0 0}
  to{translate:.9px -1.4px}
}
.shade .mouth{
  transform-box:fill-box;transform-origin:50% 50%;
  transform:scaleY(.18);
  transition:transform .07s linear;
}
.panel-num{'''
c = c.replace(anchor, shade_css, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(c)
print("css ok")

# ============================================================ app.js
p = r"05_H5演示/app.js"
t = io.open(p, encoding="utf-8").read()
n = 0


def rep(a, b):
    global t, n
    assert a in t, "JS NOT FOUND: " + a[:70]
    t = t.replace(a, b)
    n += 1


# --- 1. 剪影模块 ---
rep('''  function stopVoice() {''',
    '''  // ------------------------------------------------------------ 九叔剪影
  var SHADE = { on: false, mouth: null, env: null, raf: 0, ctx: null };
  var envCache = {};

  function getCtx() {
    if (!SHADE.ctx) {
      try { SHADE.ctx = new (window.AudioContext || window.webkitAudioContext)(); }
      catch (e) { SHADE.ctx = null; }
    }
    return SHADE.ctx;
  }

  // 用 decodeAudioData 取真实音量包络（24 帧/秒），只解码、不接管播放
  function envelopeFor(src) {
    if (envCache[src]) return envCache[src];
    var ctx = getCtx();
    if (!ctx) return Promise.resolve(null);
    var p = fetch(src)
      .then(function (r) { return r.arrayBuffer(); })
      .then(function (buf) {
        return new Promise(function (res) {
          ctx.decodeAudioData(buf, res, function () { res(null); });
        });
      })
      .then(function (audio) {
        if (!audio) return null;
        var d = audio.getChannelData(0), sr = audio.sampleRate;
        var hop = Math.max(1, Math.floor(sr / 24)), env = [];
        for (var i = 0; i < d.length; i += hop) {
          var m = 0, e = Math.min(i + hop, d.length);
          for (var j = i; j < e; j++) { var v = Math.abs(d[j]); if (v > m) m = v; }
          env.push(m);
        }
        var mx = 0;
        for (var k = 0; k < env.length; k++) if (env[k] > mx) mx = env[k];
        if (mx > 0) for (var q = 0; q < env.length; q++) env[q] = Math.min(1, env[q] / mx * 1.6);
        return env;
      })
      .catch(function () { return null; });
    envCache[src] = p;
    return p;
  }

  function make(tag, attrs, cls) {
    var NS = "http://www.w3.org/2000/svg";
    var e = document.createElementNS(NS, tag);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (cls) e.setAttribute("class", cls);
    return e;
  }

  function buildShade() {
    var host = document.getElementById("shade");
    if (!host || host.dataset.built) return;
    host.dataset.built = "1";

    var svg = make("svg", {
      viewBox: "0 0 240 268",
      preserveAspectRatio: "xMidYMax meet"
    }, "shade-svg");
    var g = make("g", {});

    var seed = 20261203;
    function rnd() { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; }

    // 半身轮廓：头、颈、肩、身
    function halfW(y) {
      if (y < 30) return 0;
      if (y < 102) { var dy = (y - 66) / 36; return 30 * Math.sqrt(Math.max(0, 1 - dy * dy)); }
      if (y < 116) return 15;
      if (y < 152) return 15 + 77 * Math.pow((y - 116) / 36, 0.62);
      return 92 - (y - 152) / 116 * 8;
    }

    for (var y = 26; y < 266; y += 9) {
      var hw = halfW(y);
      if (hw < 3) continue;
      for (var x = -hw + 4; x < hw - 4; x += 11) {
        var px = 120 + x + (rnd() - 0.5) * 5;
        var py = y + (rnd() - 0.5) * 5;
        var w = 8 + rnd() * 4.5;
        var hgt = 6 + rnd() * 3.5;
        var rot = (rnd() - 0.5) * 16;
        var r = rnd();
        var tile = make("rect", {
          x: (px - w / 2).toFixed(1), y: (py - hgt / 2).toFixed(1),
          width: w.toFixed(1), height: hgt.toFixed(1),
          fill: r > 0.962 ? "#be3a2b" : "#1b1916",
          opacity: (0.52 + rnd() * 0.44).toFixed(2),
          transform: "rotate(" + rot.toFixed(1) + " " + px.toFixed(1) + " " + py.toFixed(1) + ")"
        }, "frag");
        tile.style.animationDelay = (-rnd() * 7).toFixed(2) + "s";
        tile.style.animationDuration = (3.4 + rnd() * 3.4).toFixed(2) + "s";
        g.appendChild(tile);
      }
    }
    svg.appendChild(g);

    // 独眼：他左眼没了，所以画面上只有我们的左边那一只
    svg.appendChild(make("ellipse", {
      cx: 107, cy: 62, rx: 3.4, ry: 2.1, fill: "#f6efe0", opacity: "0.72"
    }));
    // 嘴（口型）
    var mouth = make("ellipse", {
      cx: 120, cy: 86, rx: 7.6, ry: 4.3, fill: "#f6efe0", opacity: "0.86"
    }, "mouth");
    svg.appendChild(mouth);

    host.appendChild(svg);
    SHADE.mouth = mouth;
  }

  function mouthLoop() {
    if (!SHADE.on) { SHADE.raf = 0; return; }
    var k = 0.14;
    var a = currentAudio;
    if (a && !a.paused && !a.ended) {
      if (SHADE.env && SHADE.env.length) {
        var i = Math.floor(a.currentTime * 24);
        k = 0.14 + (SHADE.env[i] || 0) * 0.86;
      } else {
        k = 0.18 + Math.abs(Math.sin(performance.now() / 95)) * 0.62;
      }
    }
    if (SHADE.mouth) SHADE.mouth.style.transform = "scaleY(" + k.toFixed(3) + ")";
    SHADE.raf = requestAnimationFrame(mouthLoop);
  }

  function showShade(on) {
    var host = document.getElementById("shade");
    if (!host) return;
    buildShade();
    SHADE.on = !!on;
    host.classList.toggle("on", !!on);
    if (on) {
      if (!SHADE.raf) SHADE.raf = requestAnimationFrame(mouthLoop);
    } else {
      if (SHADE.mouth) SHADE.mouth.style.transform = "scaleY(.14)";
      SHADE.env = null;
    }
  }

  function stopVoice() {''')

# --- 2. speak 时取包络 ---
rep('''      a.play().catch(function () {});
      currentAudio = a;''',
    '''      if (who === "九叔" && SHADE.on) {
        envelopeFor(src).then(function (e) { SHADE.env = e; });
      }
      a.play().catch(function () {});
      currentAudio = a;''')

# --- 3. 节点切换时显隐 ---
rep('''    if (panelNum) panelNum.textContent = id.toUpperCase();''',
    '''    if (panelNum) panelNum.textContent = id.toUpperCase();
    showShade(id === "N09");''')

rep('''    var old = stage.querySelector(".ending");
    if (old) old.remove();''',
    '''    showShade(false);
    var old = stage.querySelector(".ending");
    if (old) old.remove();''')

io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("js patched", n)
