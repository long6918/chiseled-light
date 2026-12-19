# -*- coding: utf-8 -*-
import io, re

# ---------- 演示 README：加语音与扉页 ----------
p = r"05_H5演示/README.md"
t = io.open(p, encoding="utf-8").read()

old = """## 五、文件"""
new = """## 五、声音

全片 **37 段语音**已生成（共 105 秒，80 kbps / 48 kHz mp3，合计 1.0 MB），由 `edge-tts` 合成：

| 角色 | 音色 | 参数 | 段数 |
| --- | --- | --- | --- |
| 九叔 | `zh-CN-YunjianNeural` | 语速 −20%、音高 −6Hz | 13 |
| 阿光 | `zh-CN-YunxiNeural` | 语速 +4%、音高 +3Hz | 15 |
| 旁白（序章 + 三结局） | `zh-CN-YunyangNeural` | 语速 −8%、音高 −1Hz | 9 |

**语速是活的**：九叔的播放速率随当前「声」值变化——声 < 40 用 1.15×（急促、不耐烦），40–59 用 1.00×，≥ 60 用 0.88×（慢、沉）。阿光的音量则随「声」下降，越听它越安静。这对应脚本 P5 的设计，只是把"调参"换成了"改 playbackRate"。

右上角的 `♪` 按钮开关声音（默认开）。浏览器要求先有一次交互才允许播放，所以序章第一句是静音的，点一下之后才出声。

## 六、N00 扉页

`img_c/00.jpg` 不是照片，是代码画的：浅网点天光 + 朱红朝日 + 一条薄墨屋脊，中间留白给标题。由 `_work/story/make_n00.py` 生成，比例按分格（960×760）做，避免 16:9 被裁掉两端。

## 七、文件"""
assert old in t
t = t.replace(old, new, 1)

# 后续编号顺延
for a, b in [("## 六、和脚本的关系", "## 八、和脚本的关系"),
             ("## 七、接真模型时改哪里", "## 九、接真模型时改哪里"),
             ("## 八、还没做的", "## 十、还没做的")]:
    t = t.replace(a, b)

old2 = """- **语音（P5）**：九叔 13 句、阿光 15 句 TTS 未录制，全片仍静音（只有选择时一声合成「凿」）
- **九叔数字人**：只有压暗的屋脊当底，没有叠加瓦片剪影与口型"""
new2 = """- **九叔数字人**：只有压暗的屋脊当底，没有叠加瓦片剪影与口型（语音已有，缺的是画面）"""
assert old2 in t
t = t.replace(old2, new2)

# 文件表补 audio
old3 = "| `img_c/01—08.jpg` | **漫画处理版，页面实际使用** |"
new3 = ("| `img_c/01—08.jpg` | **漫画处理版，页面实际使用** |\n"
        "| `img_c/00.jpg` | N00 扉页（代码绘制） |\n"
        "| `audio/*.mp3` | 37 段语音 |\n"
        "| `audio.js` | 语音清单（由 `_work/story/make_voice.py` 生成） |")
assert old3 in t
t = t.replace(old3, new3)

io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("demo README ok")

# ---------- 主 README ----------
p = r"README_交付说明.md"
t = io.open(p, encoding="utf-8").read()
old4 = "场景图为八幅成片经“提亮—平涂—网点”处理后的明亮印刷版（`img_c/`）。详见该目录的 `README.md` |"
new4 = ("场景图为八幅成片经“提亮—平涂—网点”处理后的明亮印刷版（`img_c/`），另有代码绘制的 N00 扉页；"
        "含 37 段 TTS 语音（九叔 13 / 阿光 15 / 旁白 9）。详见该目录的 `README.md` |")
assert old4 in t
io.open(p, "w", encoding="utf-8", newline="\n").write(t.replace(old4, new4))
print("main README ok")

# ---------- docx 里的语音数量 ----------
p = r"_work/story/build_docx.py"
d = io.open(p, encoding="utf-8").read()
old5 = '["台词语音 Demo", "MP3，九叔 12 句 + 阿光 8 句", "附件，证明音色设计"]'
new5 = ('["台词语音（已生成）", "MP3，九叔 13 段 + 阿光 15 段 + 旁白 9 段，共 37 段 / 105 秒",\n'
        '        "随作品提交，可现场播放"]')
assert old5 in d
io.open(p, "w", encoding="utf-8", newline="\n").write(d.replace(old5, new5))
print("build_docx ok")
