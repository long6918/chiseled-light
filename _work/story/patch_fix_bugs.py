# -*- coding: utf-8 -*-
import io

# ---------------- build_docx.py ----------------
p = r"_work/story/build_docx.py"
t = io.open(p, encoding="utf-8").read()
n = 0


def rep(a, b):
    global t, n
    assert a in t, "NOT FOUND: " + a[:70]
    t = t.replace(a, b)
    n += 1


# 1) 星号泄漏
rep('para("视觉方向为**彩色漫画分格**：纸底、墨框、网点与气泡对话框，八张成片经“提亮—平涂—网点”三道处理，"',
    'para("视觉方向为彩色漫画分格：纸底、墨框、网点与气泡对话框，八张成片经“提亮—平涂—网点”三道处理，"')
rep('para("**口径**：这是“算法生成 / 程序化作曲”，不是神经音乐模型生成。报送的 AI 使用说明里必须这样写，"',
    'para("口径：这是“算法生成 / 程序化作曲”，不是神经音乐模型生成。报送的 AI 使用说明里必须这样写，"')

# 2) 7.4 技术栈：区分“当前原型”与“生产版”
rep('''h2("7.4　技术栈")
table(["层", "选型与说明"], TECH, [2.6, 13.6], font_size=8.6)''',
    '''h2("7.4　技术栈")
para("先说清楚：随本文件交付的 H5 demo 是原型——原生 JS、零构建、可直接双击打开，"
     "目的是让评审当场就能玩到；下表是正式上线版的技术选型。两者交互逻辑与数据结构完全一致，"
     "`story_graph.json` 与 `data.js` 双向可换。", size=9.6, color=GREY, indent=0.74)
table(["层", "选型与说明"], TECH, [2.6, 13.6], font_size=8.6)
para("原型实测：8 张场景图（JPEG 1280 宽）+ 38 段音频，交付目录共 5.2 MB，"
     "无需服务器、无外部依赖，断网可用。", size=9.6, color=GREY, indent=0.74)''')

io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("docx patched", n)

# ---------------- nine_data.py：TECH 表按实际情况修 ----------------
p = r"_work\story\nine_data.py"
d = io.open(p, encoding="utf-8").read()
m = 0


def rep2(a, b):
    global d, m
    assert a in d, "NOT FOUND: " + a[:70]
    d = d.replace(a, b)
    m += 1


rep2('''    ["语音合成", "CosyVoice / edge-tts（P5），预生成音频缓存到 CDN，不实时合成"],
    ["数字人", "SVG 分层 + 音频驱动 viseme（自研脚本），不用真人素材、不用人脸模型"],
    ["资源", "8 张场景图 AVIF / WebP 双格式，懒加载；总包 < 6 MB；首屏 < 1.5 s"],''',
     '''    ["语音合成", "edge-tts 神经语音，37 段预生成 mp3（九叔 YunJian／阿光 YunXi／旁白 YunYang），不实时合成"],
    ["数字人", "SVG 分层 + 音量包络驱动口型（decodeAudioData 取 24 帧/秒包络），不用真人素材、不用人脸模型；未做 viseme"],
    ["资源", "8 张场景图 JPEG（1280 宽）+ 38 段音频，交付约 5 MB；原型零构建、断网可用"],''')

# 3) 提示词里那段星号
rep2("**后处理（必须实现）**：输出经本地地名白名单校验；不在白名单内则从参考池随机取一个。",
     "【后处理，必须实现】输出经本地地名白名单校验；不在白名单内则从参考池随机取一个。")

io.open(p, "w", encoding="utf-8", newline="\n").write(d)
print("nine_data patched", m)
