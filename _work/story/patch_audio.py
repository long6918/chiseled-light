# -*- coding: utf-8 -*-
import io

# ============================================================ index.html
p = r"05_H5演示/index.html"
h = io.open(p, encoding="utf-8").read()

old = '''    <!-- 页眉 -->
    <div class="hud">
      <div class="clock" id="clock"></div>
      <div class="marks" id="marks" aria-hidden="true"></div>
    </div>'''
assert old in h, "hud anchor"
new = '''    <!-- 页眉 -->
    <div class="hud">
      <div class="clock" id="clock"></div>
      <div class="hud-r">
        <div class="marks" id="marks" aria-hidden="true"></div>
        <button id="mute" class="mute" aria-label="声音开关" title="声音开关">♪</button>
      </div>
    </div>'''
h = h.replace(old, new)

old2 = '<script src="data.js"></script>'
assert old2 in h
h = h.replace(old2, '<script src="data.js"></script>\r\n<script src="audio.js"></script>')
io.open(p, "w", encoding="utf-8", newline="\n").write(h)
print("html ok")

# ============================================================ style.css
p = r"05_H5演示/style.css"
c = io.open(p, encoding="utf-8").read()
old3 = '''.marks{display:flex;gap:2px;align-items:flex-end;height:12px}'''
assert old3 in c
c = c.replace(old3, '''.hud-r{display:flex;align-items:center;gap:10px}
.mute{
  width:26px;height:24px;padding:0;cursor:pointer;
  border:2px solid var(--ink);background:#fff;color:var(--ink);
  font:700 12px/1 "Noto Sans SC",sans-serif;
  box-shadow:2px 2px 0 rgba(27,25,22,.85);
  transition:transform .1s,background .2s;
}
.mute:active{transform:translate(2px,2px);box-shadow:none}
.mute.off{background:var(--ink);color:var(--paper)}
.marks{display:flex;gap:2px;align-items:flex-end;height:12px}''')
io.open(p, "w", encoding="utf-8", newline="\n").write(c)
print("css ok")

# ============================================================ app.js
p = r"05_H5演示/app.js"
t = io.open(p, encoding="utf-8").read()
n = 0


def rep(old_, new_):
    global t, n
    assert old_ in t, "JS NOT FOUND: " + old_[:70]
    t = t.replace(old_, new_)
    n += 1


# --- 变量与音频基础 ---
rep('''  var meterBar = $("#meterBar"), meterVal = $("#meterVal"), marks = $("#marks");''',
    '''  var meterBar = $("#meterBar"), meterVal = $("#meterVal"), marks = $("#marks");
  var muteBtn = $("#mute");
  var VOX = window.VOICE || {};
  var AUDIO_ON = true, interacted = false, currentAudio = null;

  function stopVoice() {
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
      a.play().catch(function () {});
      currentAudio = a;
    } catch (e) {}
  }
  function markInteracted() { interacted = true; }
  document.addEventListener("pointerdown", markInteracted, { once: true });
  document.addEventListener("keydown", markInteracted, { once: true });
  if (muteBtn) {
    muteBtn.addEventListener("click", function (ev) {
      ev.stopPropagation();
      AUDIO_ON = !AUDIO_ON;
      muteBtn.classList.toggle("off", !AUDIO_ON);
      muteBtn.textContent = AUDIO_ON ? "♪" : "×";
      if (!AUDIO_ON) stopVoice();
    });
  }''')

# --- beat 带语音键 ---
rep('''      var list = [];
      (node.narration || []).forEach(function (t) { list.push({ k: "narr", t: t }); });
      (node.dialogue || []).forEach(function (d) {
        if (d.who === "旁白") list.push({ k: "narr", t: d.line });
        else list.push({ k: "dial", w: d.who, t: d.line });
      });''',
    '''      var list = [];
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
      });''')

# --- 对白出现时出声 ---
rep('''        var it = list[i++];
        var p = beatEl(it.k === "dial" ? "dial" : "narr", it.w, it.t);''',
    '''        var it = list[i++];
        if (it.vk && (it.k === "narr" || true)) speak(it.vk, it.w);
        var p = beatEl(it.k === "dial" ? "dial" : "narr", it.w, it.t);''')

# --- 切节点/结局时停声 ---
rep('''    clearScript(); choices.innerHTML = ""; choices.classList.remove("on");
    document.getElementById("stage").classList.remove("choosing");''',
    '''    stopVoice();
    clearScript(); choices.innerHTML = ""; choices.classList.remove("on");
    document.getElementById("stage").classList.remove("choosing");''')

# --- 结局末句出声 ---
rep('''    // 回声逐个浮出
    var body = box.querySelector("#echoBody");''',
    '''    speak(id + ":last", id === "E3" ? "九叔" : "旁白");

    // 回声逐个浮出
    var body = box.querySelector("#echoBody");''')

# --- N00 有自己的扉页图 ---
rep('''    N00: { cls: "dark" },''', '''    N00: { a: "00" },''')

io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("js patched", n)
