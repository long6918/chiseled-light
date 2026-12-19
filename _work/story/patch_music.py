# -*- coding: utf-8 -*-
import io

# ============================================================ index.html
p = r"05_H5演示/index.html"
h = io.open(p, encoding="utf-8").read()
old = "<script src=\"data.js\"></script>"
assert old in h
h = h.replace(old, "<audio id=\"bgm\" src=\"audio/bgm.mp3\" loop preload=\"auto\"></audio>\r\n" + old)
io.open(p, "w", encoding="utf-8", newline="\n").write(h)
print("html ok")

# ============================================================ app.js
p = r"05_H5演示/app.js"
t = io.open(p, encoding="utf-8").read()
n = 0


def rep(a, b):
    global t, n
    assert a in t, "NOT FOUND: " + a[:70]
    t = t.replace(a, b)
    n += 1


# 1) 音乐基础
rep('''  function stopVoice() {''',
    '''  // ------------------------------------------------------------ 配乐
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

  function stopVoice() {''')

# 2) 说话时压低配乐
rep('''      a.play().catch(function () {});
      currentAudio = a;''',
    '''      fadeMusic(MUSIC_DUCK, 120);
      a.addEventListener("ended", function () { fadeMusic(MUSIC, 500); });
      a.addEventListener("pause", function () { fadeMusic(MUSIC, 500); });
      a.play().catch(function () {});
      currentAudio = a;''')

rep('''  function stopVoice() {
    if (currentAudio) {''',
    '''  function stopVoice() {
    fadeMusic(MUSIC, 400);
    if (currentAudio) {''')

# 3) 首次交互起播
rep('''  function markInteracted() { interacted = true; }''',
    '''  function markInteracted() { interacted = true; startMusic(); }''')

# 4) 静音开关同时管音乐
rep('''      if (!AUDIO_ON) stopVoice();''',
    '''      if (!AUDIO_ON) { stopVoice(); stopMusic(); }
      else { startMusic(); }''')

# 5) 结局时把配乐再压低
rep('''    speak(id + ":last", id === "E3" ? "九叔" : "旁白");''',
    '''    fadeMusic(MUSIC_END, 1600);
    speak(id + ":last", id === "E3" ? "九叔" : "旁白");''')

io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("js patched", n)
