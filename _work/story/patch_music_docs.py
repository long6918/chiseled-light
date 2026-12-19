# -*- coding: utf-8 -*-
import io

# ---------------- 联络图 ----------------
p = r"_work/story/contact.py"
t = io.open(p, encoding="utf-8").read()
start = t.index("TILES = [")
end = t.index("]", t.index('("sE3.png"')) + 1
new = '''TILES = [
    ("t00.png", "00 · 序", "标题分格 · 推门"),
    ("t02.png", "02 · 屋脊", "对白气泡 · 数出缺失的第九段"),
    ("t04.png", "05 · 石狮", "AI 生成 · 从裂缝里读出字"),
    ("t09.png", "09 · 九叔", "瓦片拼成的数字人 · 口型跟语音"),
    ("t10.png", "10 · 第九刀", "三个动作 · 第三个需声 ≥ 55"),
    ("tE3.png", "E3 · 第九段", "隐藏结局 · 影子填满凹槽"),
]'''
t = t[:start] + new + t[end:]
t = t.replace("· 37 段语音 · 数字人 1 位", "· 37 段语音 · 96 秒配乐 · 数字人 1 位")
io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("contact ok")

# ---------------- 演示 README ----------------
p = r"05_H5演示/README.md"
d = io.open(p, encoding="utf-8").read()

old = "## 八、文件"
new = """## 八、配乐

全片一条 **96 秒无缝循环**的环境音乐（`audio/bgm.mp3`，96 kbps / 44.1 kHz，1.1 MB）：

- 调式：D 羽调式（D–F–G–A–C），慢速、无鼓点；
- 配器：低通雨声床 + D2/A2/D3 微失谐持续低音 + 加性合成的古琴散音 + 非谐分音的石磬（全曲四次）；
- 混响：与合成脉冲响应做 FFT 卷积；
- 电平：峰值 0.62，RMS 0.15；结尾 4 秒与开头交叉淡化，循环无接缝。

**演奏行为**：
- 首次点击后淡入（浏览器不允许无交互自动播放）；
- 有人说话时自动压到 0.055（ducking），说完 0.5 秒内回到 0.17；
- 进结局再压到 0.10；
- 右上角 `♪` 一键全静音（语音 + 配乐）。

> **口径要说清楚**：这条曲子是**程序化生成**（numpy 合成，算法由 AI 编写），不是神经音乐模型生成的。
> 报送时"AI 使用说明"里应写成"算法生成 / 程序化作曲"，不要写成"AI 音乐模型生成"——
> 否则与事实不符，评审一问就露。若要用真正的模型生成，把 `bgm.mp3` 换掉即可，代码不用动。

## 九、文件"""
assert old in d
d = d.replace(old, new, 1)
for a, b in [("## 九、和脚本的关系", "## 十、和脚本的关系"),
             ("## 十、接真模型时改哪里", "## 十一、接真模型时改哪里"),
             ("## 十一、还没做的", "## 十二、还没做的")]:
    d = d.replace(a, b)

old2 = "| `audio/*.mp3` | 37 段语音 |"
new2 = "| `audio/*.mp3` | 37 段语音 + `bgm.mp3`（96 秒循环） |"
assert old2 in d
d = d.replace(old2, new2)

old3 = """场景图的处理管线是 `_work/story/comicize3.py`"""
assert old3 in d
d = d.replace(old3, """场景图的处理管线是 `_work/story/comicize.py`（v1：提亮—平涂—网点，漫画感最强的那一版；v2/v3 试过保真优先，效果见 `_work/anime_test/`，最终按观感选了 v1）""")
io.open(p, "w", encoding="utf-8", newline="\n").write(d)
print("readme ok")

# ---------------- 主 README ----------------
p = r"README_交付说明.md"
m = io.open(p, encoding="utf-8").read()
old4 = "含 37 段 TTS 语音（九叔 13 / 阿光 15 / 旁白 9）。"
new4 = "含 37 段 TTS 语音（九叔 13 / 阿光 15 / 旁白 9）与 96 秒程序化配乐。"
assert old4 in m
io.open(p, "w", encoding="utf-8", newline="\n").write(m.replace(old4, new4))
print("main readme ok")
