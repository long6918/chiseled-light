/* 《凿光·第九次显影》H5 引擎 —— 演示版
   14 节点 / 3 条路线 / 4 结局；AI 生成点含真实调用位与本地回落。 */
(function () {
  "use strict";

  var STORY = window.STORY;
  var N = {}, E = {};
  STORY.nodes.forEach(function (n) { N[n.id] = n; });
  STORY.endings.forEach(function (e) { E[e.id] = e; });

  window.addEventListener("error", function (ev) {
    var d = document.createElement("div");
    d.style.cssText = "position:fixed;left:0;right:0;top:0;z-index:999;background:#8c1d1d;" +
      "color:#fff;font:12px/1.5 monospace;padding:6px 8px";
    d.textContent = "JS ERROR: " + ev.message;
    document.body.appendChild(d);
  });
  var $ = function (s) { return document.querySelector(s); };
  var el = function (tag, cls, txt) {
    var d = document.createElement(tag);
    if (cls) d.className = cls;
    if (txt != null) d.textContent = txt;
    return d;
  };

  // ------------------------------------------------------------ 参数
  var Q = new URLSearchParams(location.search);
  var FAST = Q.get("fast") === "1";
  var T0 = 40;                                  // 每字毫秒
  if (FAST) T0 = 0;
  var AUTOPICK = Q.get("pick") ? parseInt(Q.get("pick"), 10) : 0;
  if (Q.get("instant")) {
    var st = document.createElement("style");
    st.textContent = "*,*::before,*::after{transition-duration:0s!important;animation-duration:0s!important;animation-delay:0s!important}";
    document.head.appendChild(st);
  }

  // ------------------------------------------------------------ 状态
  var S = {
    lumen: 62, form: 0, voice: 0,
    traces: [], node: null, pendingEnding: null, phase: "idle", lastTrace: ""
  };
  ["lumen", "form", "voice"].forEach(function (k) {
    if (Q.get(k) != null) S[k] = parseInt(Q.get(k), 10);
  });

  // ------------------------------------------------------------ 场景对照
  var VIS = {
    N00: { a: "00" },
    N01: { a: "06" }, N02: { a: "01" }, N03: { a: "02" }, N04: { a: "03" },
    N05: { a: "04" }, N06: { a: "05" },
    N07A: { a: "07" }, N07B: { a: "08" }, N07C: { split: ["07", "08"] },
    N08: { a: "01", cls: "dark" }, N09: { a: "01", cls: "moon" },
    N10: { a: "04", cls: "dark" }, N11: { a: "01", cls: "dark" }
  };
  var EVIS = { E1: "01", E2: "08", E3: "01", E4: null };

  var bgA = $("#bgA"), bgB = $("#bgB"), bgC = $("#bgC");
  var stage = $("#stage"), script = $("#script"), choices = $("#choices");
  var clockEl = $("#clock"), panelNum = $("#panelNum");
  var meterBar = $("#meterBar"), meterVal = $("#meterVal"), marks = $("#marks");
  var muteBtn = $("#mute");
  var VOX = window.VOICE || {};
  var AUDIO_ON = true, interacted = false, currentAudio = null;

  // ------------------------------------------------------------ 九叔剪影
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
      if (y < 20) return 0;
      if (y < 90) {                       // 头：椭圆，在第 90 行截断
        var dy = (y - 55) / 35;
        return 36 * Math.sqrt(Math.max(0, 1 - dy * dy));
      }
      if (y < 110) {                      // 颈：收细
        var k = (y - 90) / 20;
        return 19 - k * 6;
      }
      if (y < 152) {                      // 肩
        return 13 + 63 * Math.pow((y - 110) / 42, 0.55);
      }
      return 76 - (y - 152) / 114 * 5;    // 身
    }

    // ① 半透明实心底：让形状先立住
    var left = [], right = [];
    for (var yy = 20; yy <= 266; yy += 4) {
      var hwv = halfW(yy);
      if (hwv < 1) continue;
      left.push([120 - hwv, yy]);
      right.push([120 + hwv, yy]);
    }
    if (left.length) {
      var dstr = left.map(function (p, i) { return (i ? "L" : "M") + p[0].toFixed(1) + " " + p[1].toFixed(1); }).join(" ");
      for (var r2 = right.length - 1; r2 >= 0; r2--) {
        dstr += " L" + right[r2][0].toFixed(1) + " " + right[r2][1].toFixed(1);
      }
      dstr += " Z";
      svg.appendChild(make("path", { d: dstr, fill: "#1b1916", opacity: "0.30" }));
    }

    // ② 碎片：瓦片质
    for (var y = 26; y < 266; y += 9) {
      var hw = halfW(y);
      if (hw < 3) continue;
      for (var x = -hw + 3; x < hw - 3; x += 9) {
        var px = 120 + x + (rnd() - 0.5) * 4;
        var py = y + (rnd() - 0.5) * 4;
        var w = 6.4 + rnd() * 3.2;
        var hgt = 5.2 + rnd() * 2.8;
        var rot = (rnd() - 0.5) * 22;
        var r = rnd();
        if (rnd() < 0.09) continue;                       // 留孔：让屋脊透过来
        var tile = make("rect", {
          x: (px - w / 2).toFixed(1), y: (py - hgt / 2).toFixed(1),
          width: w.toFixed(1), height: hgt.toFixed(1),
          fill: r > 0.985 ? "#be3a2b" : "#1b1916",
          opacity: (0.26 + rnd() * 0.46).toFixed(2),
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
      cx: 107, cy: 47, rx: 4.2, ry: 2.6, fill: "#f6efe0", opacity: "0.93"
    }));
    // 嘴（口型）
    var mouth = make("ellipse", {
      cx: 120, cy: 73, rx: 8.6, ry: 5.6, fill: "#f6efe0", opacity: "0.95"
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

  // ------------------------------------------------------------ 配乐
  var bgm = document.getElementById("bgm");
  var MUSIC = 0.17, MUSIC_DUCK = 0.055, MUSIC_END = 0.10;
  var bgmTween = 0;

  function fadeMusic(to, ms) {
    if (!bgm) return;
    clearInterval(bgmTween);
    var from = bgm.volume, steps = Math.max(1, Math.round((ms || 300) / 40)), i = 0;
    bgmTween = setInterval(function () {
      i += 1;
      var k = i / steps;
      bgm.volume = Math.max(0, Math.min(1, from + (to - from) * k));
      if (i >= steps) { clearInterval(bgmTween); bgm.volume = to; }
    }, 40);
  }
  function startMusic() {
    if (!bgm || !AUDIO_ON) return;
    bgm.volume = 0;
    var pr = bgm.play();
    if (pr && pr.catch) pr.catch(function () {});
    fadeMusic(MUSIC, 1800);
  }
  function stopMusic() {
    if (!bgm) return;
    clearInterval(bgmTween);
    bgm.pause();
  }

  function stopVoice() {
    fadeMusic(MUSIC, 400);
    if (currentAudio) {
      try { currentAudio.pause(); } catch (e) {}
      currentAudio = null;
    }
  }
  // 九叔的语速随“声”变：听得越多，他越慢
  function rateFor(who) {
    if (who !== "九叔") return 1;
    if (S.voice >= 60) return 0.88;
    if (S.voice >= 40) return 1.0;
    return 1.15;
  }
  function speak(key, who) {
    if (!AUDIO_ON || !interacted || !key) return;
    var src = VOX[key];
    if (!src) return;
    stopVoice();
    try {
      var a = new Audio(src);
      a.preload = "auto";
      if (who === "九叔") a.playbackRate = rateFor(who);
      else if (who === "阿光") a.volume = Math.max(0.5, 0.95 - S.voice / 100 * 0.28);
      if (who === "九叔" && SHADE.on) {
        envelopeFor(src).then(function (e) { SHADE.env = e; });
      }
      fadeMusic(MUSIC_DUCK, 120);
      a.addEventListener("ended", function () { fadeMusic(MUSIC, 500); });
      a.addEventListener("pause", function () { fadeMusic(MUSIC, 500); });
      a.play().catch(function () {});
      currentAudio = a;
    } catch (e) {}
  }
  function markInteracted() { interacted = true; startMusic(); }
  document.addEventListener("pointerdown", markInteracted, { once: true });
  document.addEventListener("keydown", markInteracted, { once: true });
  if (muteBtn) {
    muteBtn.addEventListener("click", function (ev) {
      ev.stopPropagation();
      AUDIO_ON = !AUDIO_ON;
      muteBtn.classList.toggle("off", !AUDIO_ON);
      muteBtn.textContent = AUDIO_ON ? "♪" : "×";
      if (!AUDIO_ON) { stopVoice(); stopMusic(); }
      else { startMusic(); }
    });
  }
  var more = $("#more") || { classList: { add: function () {}, remove: function () {} } };
  var gen = $("#gen"), genText = $("#genText"), curtain = $("#curtain");

  function setBG(spec, endingId) {
    bgA.classList.remove("on", "dim", "dark", "moon");
    bgB.classList.remove("on"); bgC.classList.remove("on");
    if (endingId) {
      var pic = EVIS[endingId];
      if (!pic) { bgA.style.backgroundImage = "none"; bgA.classList.add("dark", "on"); return; }
      bgA.style.backgroundImage = "url(img_c/" + pic + ".jpg)";
      bgA.className = "bg drift on" + (endingId === "E3" ? " moon" : endingId === "E4" ? " dark" : "");
      return;
    }
    var v = spec || {};
    if (v.split) {
      bgB.style.backgroundImage = "url(img_c/" + v.split[0] + ".jpg)";
      bgC.style.backgroundImage = "url(img_c/" + v.split[1] + ".jpg)";
      bgB.className = "bg split-l on"; bgC.className = "bg split-r on";
      return;
    }
    if (!v.a) { bgA.style.backgroundImage = "none"; bgA.className = "bg on dark"; return; }
    bgA.style.backgroundImage = "url(img_c/" + v.a + ".jpg)";
    bgA.className = "bg drift on" + (v.cls ? " " + v.cls : "");
  }

  // ------------------------------------------------------------ 光量
  function paintMeter() {
    var pct = Math.max(0, Math.min(100, S.lumen));
    var segs = meterBar.querySelectorAll("i");
    var lit = Math.round(pct / 10);
    for (var i = 0; i < segs.length; i++) segs[i].classList.toggle("on", i < lit);
    meterVal.textContent = pct;
    meterBar.classList.toggle("low", pct > 0 && pct < 25);
  }
  function paintMarks() {
    marks.innerHTML = "";
    S.traces.slice(-14).forEach(function () { marks.appendChild(el("i")); });
  }

  // ------------------------------------------------------------ 打字
  var typing = null;
  function typeLine(host, text) {
    var span = el("span", "txt");
    var cur = el("span", "cursor");
    host.appendChild(span); host.appendChild(cur);
    host.classList.add("in");
    return new Promise(function (res) {
      if (T0 === 0) { span.textContent = text; cur.remove(); typing = null; res(); return; }
      var i = 0;
      var timer = setInterval(function () {
        i += 1;
        span.textContent = text.slice(0, i);
        if (i >= text.length) {
          clearInterval(timer); cur.remove(); typing = null; res();
        }
      }, T0);
      typing = { finish: function () {
        clearInterval(timer); span.textContent = text; cur.remove(); typing = null; res();
      } };
    });
  }
  function flushTyping() { if (typing) { typing.finish(); return true; } return false; }

  // ------------------------------------------------------------ 点击推进
  var waiter = null;
  function waitClick() { return new Promise(function (r) { waiter = r; }); }
  function clickStage() {
    if (flushTyping()) return;
    if (S.phase === "read" && waiter) { var r = waiter; waiter = null; r(); }
  }
  stage.addEventListener("click", function (e) {
    if (e.target.closest(".choice") || e.target.closest(".again")) return;
    if (S.phase === "choices" || S.phase === "ending") return;
    clickStage();
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === " " || e.key === "Enter") {
      if (S.phase === "choices") return;
      e.preventDefault(); clickStage();
    }
    if (S.phase === "choices" && /^[1-9]$/.test(e.key)) {
      var btns = choices.querySelectorAll(".choice:not(.locked)");
      var b = btns[parseInt(e.key, 10) - 1];
      if (b) b.click();
    }
  });

  // ------------------------------------------------------------ 声音（合成，无素材）
  var actx = null;
  function chisel(vol) {
    try {
      if (!actx) actx = new (window.AudioContext || window.webkitAudioContext)();
      var n = actx.sampleRate * 0.11;
      var buf = actx.createBuffer(1, n, actx.sampleRate);
      var d = buf.getChannelData(0);
      for (var i = 0; i < n; i++) {
        d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / n, 6);
      }
      var src = actx.createBufferSource(); src.buffer = buf;
      var bp = actx.createBiquadFilter(); bp.type = "bandpass";
      bp.frequency.value = 1500 + Math.random() * 500; bp.Q.value = 1.1;
      var g = actx.createGain(); g.gain.value = vol == null ? 0.14 : vol;
      src.connect(bp); bp.connect(g); g.connect(actx.destination);
      src.start();
    } catch (err) { /* 静默失败 */ }
  }

  // ------------------------------------------------------------ 剧本播放
  function clearScript() { script.innerHTML = ""; }

  function scrollBottom() {
    requestAnimationFrame(function () {
      script.scrollTop = script.scrollHeight;
      requestAnimationFrame(function () { script.scrollTop = script.scrollHeight; });
    });
    setTimeout(function () { script.scrollTop = script.scrollHeight; }, 60);
  }

  function beatEl(kind, who) {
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
  }

  function playBeats(node) {
    return new Promise(function (done) {
      var list = [];
      var ni = 0, di = 0;
      (node.narration || []).forEach(function (t) {
        list.push({ k: "narr", t: t, vk: node.id + ":n" + (ni++) });
      });
      (node.dialogue || []).forEach(function (d) {
        if (d.who === "旁白") {
          list.push({ k: "narr", t: d.line, vk: null });
        } else {
          var vk = (d.who === "九叔" || d.who === "阿光")
            ? node.id + ":d" + (di++) : null;
          list.push({ k: "dial", w: d.who, t: d.line, vk: vk });
        }
      });
      var i = 0;
      clearScript();
      S.phase = "read";

      function next() {
        if (i >= list.length) { S.phase = "choices"; done(); return; }
        var it = list[i++];
        if (it.vk) speak(it.vk, it.w);
        var p = beatEl(it.k === "dial" ? "dial" : "narr", it.w, it.t);
        script.appendChild(p);
        scrollBottom();
        // 让新元素先进入布局，再触发过渡
        requestAnimationFrame(function () { p.classList.add("in"); });
        if (it.k === "dial") {
          p.classList.add("in");
          var span = el("span", "txt");
          p._target.appendChild(span);
          var cur = el("span", "cursor");
          p._target.appendChild(cur);
          if (T0 === 0) { span.textContent = it.t; cur.remove(); next(); return; }
          var j = 0;
          var timer = setInterval(function () {
            j += 1; span.textContent = it.t.slice(0, j);
            if (j >= it.t.length) { clearInterval(timer); cur.remove(); typing = null; next(); }
          }, T0);
          typing = { finish: function () {
            clearInterval(timer); span.textContent = it.t; cur.remove(); typing = null; next();
          } };
          return;
        }
        typeLine(p._target, it.t).then(function () {
          waitClick().then(next);
          if (T0 === 0) { /* 快速模式直接继续 */ var r = waiter; waiter = null; if (r) r(); }
        });
      }

      if (T0 === 0) {
        // 快速模式：一次性铺完，直接进入选项
        list.forEach(function (it) {
          var p = beatEl(it.k === "dial" ? "dial" : "narr", it.w, it.t);
          p.classList.add("in");
          if (it.k === "dial") p._target.textContent = it.t;
          else p.textContent = it.t;
          script.appendChild(p);
        });
        scrollBottom();
        S.phase = "choices"; done(); return;
      }
      next();
    });
  }

  // ------------------------------------------------------------ 选项
  function showChoices(node) {
    return new Promise(function (resolve) {
      choices.innerHTML = "";
      choices.classList.add("on");
      document.getElementById("stage").classList.add("choosing");
      S.phase = "choices";
      var items = node.choices.slice();
      var locked = false;
      // 60 秒无操作自动选第一个，保证展示现场不死机（见脚本 3.5 兜底）
      var idleTimer = setTimeout(function () {
        var b = choices.querySelector(".choice:not(.locked)");
        if (b) { b.click(); }
      }, 60000);
      items.forEach(function (c, idx) {
        var b = el("button", "choice");
        var isLocked = c.key === "③" && c.label === "放下凿子" && S.voice < 55;
        if (isLocked) { b.classList.add("locked"); locked = true; }
        var kt = (c.key === "→") ? "›" : c.key;
        b.appendChild(el("span", "key", kt));
        var body = el("span", "bodyBox");
        var lab = el("span", "label", c.label);
        body.appendChild(lab);
        var costTxt = c.cost_text;
        if (isLocked) costTxt = "—— 你还不够安静（声 " + S.voice + " / 55）";
        else if (c.cost_text === "需 声 ≥ 55") costTxt = "已解锁 · 声 " + S.voice + " / 55";
        if (costTxt && costTxt !== "—") body.appendChild(el("span", "cost", costTxt));
        b.appendChild(body);
        if (!isLocked) {
          b.addEventListener("click", function (ev) {
            ev.stopPropagation();
            clearTimeout(idleTimer);
            choices.classList.remove("on"); choices.innerHTML = "";
            document.getElementById("stage").classList.remove("choosing");
            chisel(0.16);
            resolve(c);
          });
        }
        choices.appendChild(b);
      });
      if (AUTOPICK && !node.__autoDone) {
        node.__autoDone = true;
        setTimeout(function () {
          var bs = choices.querySelectorAll(".choice:not(.locked)");
          var b = bs[Math.min(AUTOPICK, bs.length) - 1];
          if (b) b.click();
        }, FAST ? 500 : 1400);
      }
    });
  }

  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }

  // ------------------------------------------------------------ 变量结算
  function apply(choice) {
    var d = choice.delta || {};
    S.lumen = clamp(S.lumen + (d.lumen || 0), 0, 100);
    S.form = clamp(S.form + (d.form || 0), -100, 100);
    S.voice = clamp(S.voice + (d.voice || 0), 0, 100);
    if (choice.trace) { S.traces.push(choice.trace); S.lastTrace = choice.trace; }
    paintMeter(); paintMarks();
  }
  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }

  // ------------------------------------------------------------ 结果
  function showResult(choice) {
    clearScript();
    var p = el("p", "beat narr"); p.classList.add("in");
    var t = el("span", "txt"); p.appendChild(t);
    script.appendChild(p);
    S.phase = "read";
    return new Promise(function (res) {
      if (T0 === 0) { t.textContent = choice.result; res(); return; }
      var i = 0;
      var timer = setInterval(function () {
        i += 1; t.textContent = choice.result.slice(0, i);
        if (i >= choice.result.length) {
          clearInterval(timer); typing = null; res();
        }
      }, T0);
      typing = { finish: function () {
        clearInterval(timer); t.textContent = choice.result; typing = null; res();
      } };
    });
  }

  // ------------------------------------------------------------ AI 生成层
  function genLayer(label) {
    gen.classList.add("on");
    gen.querySelector(".gen-label").firstChild.textContent = label || "AI 生成中";
    genText.textContent = "";
    return function off() { gen.classList.remove("on"); };
  }
  function typeIntoGen(text, speed) {
    return new Promise(function (res) {
      if (T0 === 0 || speed === 0) { genText.textContent = text; res(); return; }
      var i = 0;
      var timer = setInterval(function () {
        i += 1; genText.textContent = text.slice(0, i);
        if (i >= text.length) { clearInterval(timer); res(); }
      }, speed || 55);
    });
  }
  function sleep(ms) { return new Promise(function (r) { setTimeout(r, FAST ? 60 : ms); }); }

  // -------- P1 回声（回落文本合成）
  var OPEN = [
    [45, "你还有一个多小时。天要在六点三十七亮。"],
    [45, "你站在前庭正中，脚下的方砖还是潮的。"],
    [30, "光还剩一半多一点。你开始挑着看。"],
    [30, "手电的外壳有点热了，热得很慢。"],
    [14, "你几乎看不见了。眼睛比手先累。"],
    [14, "光很薄。薄到只能照见一件事。"]
  ];
  var BODY = {
    touch_bat: "你照过门楣的蝙蝠——它靠“没有”才飞起来。",
    photo: "你口袋里那张照片，到现在还是凉的。",
    no_look: "你进门时什么都没看。那算一种礼貌，也算一种躲。",
    ask_who: "你问过它是谁。它答得很快，快得不像想过。",
    touch_gap: "你把手指放进过那个凹槽，正好一路。",
    rig: "你架过三脚架，水平仪的气泡停在正中。",
    rake_light: "你把光压到十五度，看见了第十九级阶梯上那个指纹。",
    finger: "你的指纹留在砖上，然后灰又落回去。",
    moonlight: "你关过一次手电，让月亮替你照了四十秒。",
    listen_opera: "你听它讲了很久的戏，人名接不上，你也没打断。",
    scrape_gold: "你刮开过一点金箔，底下那块补上的小木片，从外面看不出来。",
    step_back: "你退后过三步，才看见整根梁。",
    hand_in_crack: "你把手伸进石头里，石头比空气温。",
    tap_crack: "你敲过那道裂缝。声音是空的。",
    wipe_moss: "你用手掌推掉一片青苔，底下还有一点金。",
    nail: "你把光钉在宝珠上，让两条鱼定住。",
    release: "你关掉手电，放它们走了。",
    ask_fish: "你问过它们要去哪儿。没人问过这个。",
    museum: "你说它应该被保护。",
    street: "你说它本来就该在这儿。",
    watch_road: "你在马路牙子上坐了十分钟，没有人看那段长卷。",
    tower_light: "你看见塔亮了一下。零点三秒。",
    tower_is_just: "你说塔只是塔。然后你们都没再说话。",
    chase: "你追着它们跑到第二个路口，像小时候追月亮。",
    both: "你左手按住石头，右手指向空气。两只手不一样重。",
    into_gap: "你侧身走进过那道缝，里面比外面还亮。",
    give_form: "你用扫描仪反推出一段形状。很准。准得有点像复印件。",
    give_light: "你把手电放进凹槽，让光从里面往外照。",
    give_voice: "你什么都没放，只是开始念。念到第三句，它跟着念。",
    saw: "你对他说：看见了。",
    not_saw: "你对他说：没有。",
    silence: "你没有回答。他等了很久。"
  };
  var TAIL = [
    "手背上有一道被刻线割出来的细白痕，凉的。",
    "你的影子和凿痕一起被压在墙上，分不开。",
    "空气里有灰，落在你睫毛上，你一眨它才掉。",
    "石头在手指上留了一层粉，怎么搓都搓不掉。",
    "你听见自己的呼吸比刚才浅，光斑跟着一起抖。",
    "远处有洒水车，声音隔着一整条街，糊的。"
  ];
  function pick(arr, seed) { return arr[Math.abs(seed) % arr.length]; }
  function makeEcho() {
    var seed = S.traces.length * 7 + S.lumen;
    var a = pick(OPEN, seed);
    var lines = [];
    if (S.traces.length) {
      lines.push(BODY[S.traces[S.traces.length - 1]] || "");
      if (S.traces.length > 2) {
        var mid = S.traces[Math.floor(S.traces.length / 2)];
        if (mid && mid !== S.traces[S.traces.length - 1]) lines.push(BODY[mid] || "");
      }
    }
    var tail = pick(TAIL, seed + 3);
    return [a[1]].concat(lines.filter(Boolean)).concat([tail]).join("");
  }

  // -------- P2 裂缝显字
  var CRACK = [
    "石头里有一道没长完的线。它比你早到一百三十年。",
    "手别拿开。人一走，这里就重新是空的。",
    "我在这里等过一个人。他也没看完就走了。"
  ];
  function crackText(seed) { return CRACK[Math.abs(seed) % CRACK.length]; }

  // -------- P3 地名
  var PLACES = ["泮塘", "荔枝湾", "龙津", "芳村", "南漖", "瑶台", "三元里", "车陂", "石围塘", "大沙头", "西关", "恩宁路"];
  function placeName() { return PLACES[(S.traces.length + S.voice) % PLACES.length]; }

  // -------- P4 结局图像的字幕
  var GENIMG = {
    E1: "正在补全第九段……邻段弧度拟合 · 灰浆填槽 · 纹样接续",
    E2: "正在凿空第九段……残光解离 · 粒子上升 · 塔面接收",
    E3: "正在显影……月光入射 · 影子投落 · 凹槽对位",
    E4: "没有可生成的内容……全黑"
  };

  // ------------------------------------------------------------ 结局
  var VAR = {
    E1: { neg: "“你补得很准。准得有点像，你自己也知道。”", mid: "“你用了三小时。第三个小时你在发呆。”", pos: "“你补了一整夜。手很稳，稳得不像第一次。”" },
    E2: { neg: "“你甚至没有回头看。你怕一回头，它们就不走了。”", mid: "“你站在原地看着它们走完。雨又下起来了，你没有撑伞。”", pos: "“你走的时候把它们整理了一下。像出门前把桌上的东西摆正。”" },
    E3: { neg: "“你没有留下任何东西。地上连脚印都很快干了。”", mid: "“你站了很久。久到保安来巡了两次，都没看见你。”", pos: "“你把凿子收进包里，拉链拉好。这个动作你做了很多年。”" },
    E4: { neg: "“你在黑暗里把口袋里的照片摸了出来。照片也是黑的。”", mid: "“你没有找出口。你知道出口在哪，你只是不想走。”", pos: "“你把竹凿放在脚边，摆得很正。这是你今晚最后一个动作。”" }
  };
  function variantFor(id) {
    var v = VAR[id];
    if (S.form <= -25) return v.neg;
    if (S.form >= 25) return v.pos;
    return v.mid;
  }

  function showEnding(id) {
    var e = E[id];
    S.phase = "ending";
    clockEl.style.opacity = "0";
    setBG(null, id);
    var box = el("div", "ending");
    var html = "";
    html += '<div class="end-kicker">' + (id === "E3" ? "★ 隐藏结局" : "结局") + "</div>";
    html += '<h1 class="end-name">' + esc(e.name) + "</h1>";
    html += '<div class="end-en">' + esc(e.en) + "　·　" + esc(e.tone) + "</div>";
    (e.paragraphs || []).forEach(function (p) {
      if (p.indexOf("你放走的不是光") === 0) return;
      html += '<p class="end-p">' + esc(p) + "</p>";
    });
    html += '<div class="end-var">' + esc(variantFor(id)) + "</div>";
    html += '<div class="end-last">' + esc(e.last_line) + "</div>";
    html += '<div class="echo"><div class="echo-h"><b>你的第九段</b>' +
            '<span class="echo-tag">AI 生成 · 演示回落文本</span></div>' +
            '<p id="echoBody"></p></div>';
    html += '<div class="stats">' +
            stat("光", S.lumen + " / 100") + stat("纹", (S.form > 0 ? "+" : "") + S.form) +
            stat("声", S.voice + " / 100") + stat("凿痕", S.traces.length + " 道") + "</div>";
    html += '<button class="again" id="again">再 走 一 遍</button>';
    html += '<div class="end-foot">生成的第九段图像为 AI 合成，非文物原貌。<br>' +
            "《凿光·第九次显影》· 第六届粤港澳大湾区大学生艺术节 · 数智创新类</div>";
    box.innerHTML = html;
    box.classList.add("on");
    stage.appendChild(box);

    fadeMusic(MUSIC_END, 1600);
    speak(id + ":last", id === "E3" ? "九叔" : "旁白");

    // 回声逐个浮出
    var body = box.querySelector("#echoBody");
    var echo = makeEcho();
    if (T0 === 0) { body.textContent = echo; }
    else {
      var i = 0;
      var t = setInterval(function () {
        i += 1; body.textContent = echo.slice(0, i);
        if (i >= echo.length) clearInterval(t);
      }, 38);
    }

    box.querySelector("#again").addEventListener("click", function () {
      location.href = location.pathname;
    });
  }
  function stat(k, v) {
    return '<div class="stat"><span>' + k + "</span><b>" + esc(v) + "</b></div>";
  }

  // ------------------------------------------------------------ 主流程
  function nodeClock(id) {
    var n = N[id];
    clockEl.textContent = n ? (n.clock + "　" + n.place) : "";
  }

  function reset() {
    stopVoice();
    clearScript(); choices.innerHTML = ""; choices.classList.remove("on");
    document.getElementById("stage").classList.remove("choosing");
    more.classList.remove("on");
    showShade(false);
    var old = stage.querySelector(".ending");
    if (old) old.remove();
    var tc = stage.querySelector(".titlecard");
    if (tc) tc.remove();
  }

  async function goto(id) {
    if (id === "E?") {
      var end = S.pendingEnding || (S.form >= 0 ? "E1" : "E2");
      await imageGen(end);
      showEnding(end);
      return;
    }
    if (/^E\d$/.test(id)) { S.pendingEnding = id; id = "N11"; }

    var node = N[id];
    if (!node) {                       // 未知节点：回落到序章，不让舞台空着
      console.warn("no node", id);
      if (id !== STORY.start) return goto(STORY.start);
      return;
    }

    reset();
    S.node = id;
    nodeClock(id);
    if (panelNum) panelNum.textContent = id.toUpperCase();
    showShade(id === "N09");
    setBG(VIS[id]);
    paintMeter(); paintMarks();

    await sleep(260);

    if (id === "N00") {
      await playBeats(node);
      showTitle();
      var c = await showChoices(node);
      await curtainFlash();
      return goto(c.next);
    }

    await playBeats(node);

    // 结算页：先生成图像
    if (id === "N11") {
      var end2 = S.pendingEnding || "E1";
      await imageGen(end2);
      showEnding(end2);
      return;
    }

    var choice = await showChoices(node);
    apply(choice);
    await showResult(choice);

    // AI 生成点
    if (id === "N05") await crackGen();
    if (id === "N07C") await placeGen();

    // 光耗尽 → 熄灯
    if (S.lumen <= 0 && !/^E/.test(choice.next)) {
      await sleep(320);
      showEnding("E4");
      return;
    }

    await sleep(FAST ? 30 : 240);
    if (/^E\d$/.test(choice.next)) { S.pendingEnding = choice.next; return goto("N11"); }
    return goto(choice.next);
  }

  function showTitle() {
    var t = el("div", "titlecard");
    t.innerHTML = '<div class="tc-en">CHISELED LIGHT</div>' +
                  '<div class="tc-zh">第九次显影</div>' +
                  '<div class="tc-sub">THE NINTH IMPRESSION</div>';
    t.style.cssText = "position:absolute;left:0;right:0;top:0;height:38.5%;z-index:5;" +
      "display:flex;flex-direction:column;align-items:center;justify-content:center;" +
      "opacity:0;transition:opacity 1.0s ease;pointer-events:none;" +
      "font-family:'Noto Serif SC','Songti SC',SimSun,serif;";
    t.querySelector(".tc-en").style.cssText = "font-size:10px;letter-spacing:.4em;color:#be3a2b;margin-bottom:10px;font-family:'Noto Sans SC',sans-serif;font-weight:700;";
    t.querySelector(".tc-zh").style.cssText = "font-size:31px;font-weight:700;letter-spacing:.3em;color:#1b1916;";
    t.querySelector(".tc-sub").style.cssText = "font-size:8.5px;letter-spacing:.3em;color:#8a7d66;margin-top:9px;font-family:'Noto Sans SC',sans-serif;";
    stage.appendChild(t);
    requestAnimationFrame(function () { t.style.opacity = "1"; });
  }

  function curtainFlash() {
    return new Promise(function (r) {
      curtain.classList.add("on");
      setTimeout(function () {
        curtain.classList.remove("on");
        var tc = stage.querySelector(".titlecard"); if (tc) tc.remove();
        setTimeout(r, 700);
      }, FAST ? 60 : 900);
    });
  }

  async function crackGen() {
    var off = genLayer("AI 生成中");
    await sleep(900);
    var txt = crackText(S.traces.length + S.lumen);
    await typeIntoGen(txt, 95);
    await sleep(1500);
    off();
    // 竖排显字：正文先退下去
    script.style.transition = "opacity .7s ease";
    script.style.opacity = "0.06";
    choices.style.opacity = "0";
    // 竖排显字
    var c = el("div", "crack");
    c.innerHTML = '<div class="crack-cap">从石头里读出来的</div>' +
                  '<div class="line"></div>' +
                  '<div class="tag">AI 生成 · 演示回落文本</div>';
    stage.appendChild(c);
    requestAnimationFrame(function () { c.classList.add("on"); });
    var line = c.querySelector(".line");
    var i = 0;
    await new Promise(function (res) {
      if (T0 === 0) { line.textContent = txt; res(); return; }
      var t = setInterval(function () {
        i += 1; line.textContent = txt.slice(0, i);
        if (i >= txt.length) { clearInterval(t); res(); }
      }, 85);
    });
    if (Q.get("hold") === "crack") { return new Promise(function () {}); }
    await sleep(2200);
    c.remove();
    script.style.opacity = "1";
    choices.style.opacity = "";
  }

  async function placeGen() {
    var off = genLayer("AI 生成中");
    await sleep(700);
    var p = placeName();
    await typeIntoGen("「" + p + "」", 160);
    await sleep(1100);
    off();
    var n = N["N07C"];
    var line = el("p", "beat sys"); line.classList.add("in");
    line.textContent = "它们说的那个地方，是「" + p + "」。";
    script.appendChild(line);
    await sleep(1600);
  }

  async function imageGen(end) {
    var off = genLayer("AI 生成中");
    var cap = GENIMG[end] || "AI 生成中";
    var full = "";
    for (var k = 0; k < cap.length; k++) {
      full += cap[k];
      genText.textContent = full;
      await sleep(26);
    }
    await sleep(FAST ? 80 : 1900);
    off();
  }

  // ------------------------------------------------------------ 启动
  function boot() {
    paintMeter(); paintMarks();
    var start = Q.get("node");
    if (start && /^E\d$/.test(start)) {
      S.lumen = 38; S.form = 0; S.voice = 62;
      S.traces = ["rake_light", "hand_in_crack", "ask_fish", "give_voice", "silence"];
      showEnding(start);
      return;
    }
    if (Q.get("shadeonly")) {                 // 仅看剪影（调试用）
      var st = document.createElement("style");
      st.textContent = ".panel{height:74%!important}.stage.choosing .panel{height:74%!important}" +
        ".deck,.meter,.hud{display:none!important}";
      document.head.appendChild(st);
      setBG(VIS["N09"]);
      setTimeout(function () { showShade(true); }, 200);
      return;
    }
    if (start && N[start]) {
      if (Q.get("lumen") == null) S.lumen = 48;
      if (Q.get("voice") == null) S.voice = 56;
      S.traces = ["photo", "rake_light", "hand_in_crack", "ask_fish"];
      paintMeter(); paintMarks();
      goto(start);
      return;
    }
    goto(STORY.start);
  }

  // 供调试
  window.__DEMO = { state: S, goto: goto, ending: showEnding };
  boot();
})();
