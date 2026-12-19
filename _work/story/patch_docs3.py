# -*- coding: utf-8 -*-
import io

p = r"_work/story/contact.py"
t = io.open(p, encoding="utf-8").read()

old_start = t.index("TILES = [")
old_end = t.index("]", t.index('("kE3.png"')) + 1
new = '''TILES = [
    ("k00.png", "00 · 序", "标题分格 · 推门"),
    ("k02.png", "02 · 屋脊", "对白气泡 · 数出缺失的第九段"),
    ("k05.png", "05 · 裂缝", "AI 生成 · 从石头里读出字"),
    ("q09.png", "09 · 九叔", "瓦片拼成的数字人 · 口型跟语音"),
    ("k10.png", "10 · 第九刀", "三个动作 · 第三个需声 ≥ 55"),
    ("kE3.png", "E3 · 第九段", "隐藏结局 · 影子填满凹槽"),
]'''
t = t[:old_start] + new + t[old_end:]
t = t.replace("· 37 段语音", "· 37 段语音 · 数字人 1 位")
io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("contact ok")

# ---------- demo README ----------
p = r"05_H5演示/README.md"
d = io.open(p, encoding="utf-8").read()

old = "## 七、文件"
new = """## 七、九叔的数字人

九叔不是照片，也不是真人换脸——是 **由瓦片碎片拼出来的 SVG 剪影**，在 N09 出现：

- 先用半透明实心轮廓把身形立住（头、收颈、宽肩），再在其上撒 ~300 块随机旋转、随机透明度的"瓦片"，其中约 1.5% 是朱红残片；每块瓦片有各自的漂移节奏，边缘因此一直在"轻微重构"。
- 脸上只有一只眼（他左眼在 1944 年被炸掉，所以画面上只剩我们左边那一只），嘴是一条可动裂缝。
- **口型对的是真语音**：进 N09 时把该句 mp3 用 `decodeAudioData` 解出 24 帧/秒的音量包络，播放时按 `currentTime` 取包络值驱动 `scaleY`。解码只读不接管播放，所以不会把声音弄哑；失败时退回正弦抖动。

**全程零真人素材**：无照片、无人脸模型、无声音克隆，不触"深度伪造"这条红线。

调试：`index.html?shadeonly=1` 可单独放大看剪影。

## 八、文件"""
assert old in d
d = d.replace(old, new, 1)
for a, b in [("## 八、和脚本的关系", "## 九、和脚本的关系"),
             ("## 九、接真模型时改哪里", "## 十、接真模型时改哪里"),
             ("## 十、还没做的", "## 十一、还没做的")]:
    d = d.replace(a, b)

old2 = """- **九叔数字人**：只有压暗的屋脊当底，没有叠加瓦片剪影与口型（语音已有，缺的是画面）"""
new2 = """- 剪影目前是 2D 分层，没有做头部轻微转动与呼吸起伏；口型只有开合，没有元音区分（viseme）"""
assert old2 in d
d = d.replace(old2, new2)
io.open(p, "w", encoding="utf-8", newline="\n").write(d)
print("readme ok")
