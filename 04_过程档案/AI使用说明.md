# AI 使用说明（作品档案）

参赛单位：**广东培正学院**
赛事：第六届粤港澳大湾区大学生艺术节 · 数智创新类

本目录覆盖**两件互相关联的作品**，口径分别写清楚，不混着说：

| | 作品 | 类别 | 本说明的对应章节 |
| --- | --- | --- | --- |
| **主件** | 《凿光·第九次显影》互动叙事（H5） | （五）多模态与生成叙事 —（2）互动叙事作品 | 第 1—4 节 |
| 前作 | 《凿光 CHISELED LIGHT——广州浮雕的八次显影》 | （一）人机协同视觉艺术 — 静态视觉作品 | 第 5—6 节 |

> **一句话说到底**：本组作品里，**真正由生成式模型产出的是"八张静态图"与"37 段语音"两样**；
> 其余（分镜脚本、交互、数字人、配乐、场景图的二次加工）是**人工创作或人工写的算法**。
> 下文凡属算法/人工的，一律不写"AI 生成"。

---

# 第一部分　《凿光·第九次显影》互动叙事（主件）

## 1. 工具与环节

| 环节 | 谁做的 | 工具 / 算法 | 说明 |
| --- | --- | --- | --- |
| 故事、分支、四结局、全部台词 | 人工 | — | 14 节点／3 路线／4 结局，剧本改至第 7 稿 |
| 交互实现（状态机、光量尺、气泡、分页） | 人工 | 原生 JS / CSS / SVG | 零框架、零构建，双击即开 |
| 场景图二次加工 | 算法（人写的代码） | Python + Pillow + NumPy | 提亮→软量化→Sobel 描线→网点→暖纸混合 |
| 扉页（N00） | 算法（人写的代码） | Python + Pillow + NumPy | 网点光晕、日轮、屋脊多边形，非模型生成 |
| 九叔数字人 | 算法（人写的代码） | SVG + Canvas 分析 | 约 300 块瓦片拼成的半身剪影；`decodeAudioData` 取 24 帧/秒音量包络驱动口型 |
| **角色语音（37 段）** | **生成式模型** | **edge-tts 7.3.1** | 九叔 YunJian／阿光 YunXi／旁白 YunYang |
| 配乐（96 秒） | 算法（人写的代码） | NumPy 合成 + lameenc | D 羽调式，非音乐模型生成 |
| AI 生成点 P1—P4 | 调用位已实现，演示走回落 | 多模态大模型 / SDXL（待接） | 演示模式用本地回落文本，页面上明标「演示回落文本」 |

## 2. 贡献占比

| 类别 | 占比 | 内容 |
| --- | --- | --- |
| 生成式 AI 直接产出 | **约 22%** | 37 段角色语音（edge-tts） |
| 算法生成（代码产出） | 约 13% | 场景图二次加工、扉页、数字人、配乐 |
| 人工创作 | **约 65%** | 剧本、分支设计、交互与前端、版式、提示词、调参 |

## 3. 显式标识

- **网页常驻**：右上角红底白字印标「AI生成 / AI-GENERATED」，字号 15 px，为图像面板短边（约 392 px）的 **3.8%**，高于赛事 2.8% 的要求；
- **层级最高**：该印标 `z-index: 20`，结局页、生成页、裂缝页等全屏覆盖层都盖不住它；
- **逐处标注**：凡 AI 生成的内容另有小签——回声气泡左下「AI 生成」、裂缝显字下方「AI 生成 · 演示回落文本」、结局页「你的第九段」右上角同款；
- **演示诚实标注**：P1—P4 在当前 demo 中**并未真调模型**，页面凡回落内容一律标「演示回落文本」，不冒充模型输出。

## 4. 隐式标识与过程档案

- 生成音频写入 ID3 标签（标题、艺术家、注释含模型名与参数）；
- 《AI使用过程档案_H5.csv》逐条记录 **51 行**：8 张场景图、1 张扉页、37 段语音、1 条配乐、4 个 AI 生成点，含工具、输入、输出文件、参数、时长、人工介入；
- 语音参数可复现：`rate` / `pitch` / 音色名全部写入档案。

---

# 第二部分　《凿光》静态视觉系列（前作）

## 5. 工具与环节

| 环节 | 工具 | 说明 |
| --- | --- | --- |
| 概念与分镜 | 人工 | 八幅母题、光位、色彩脚本、版式系统 |
| 文本生成图像 | pollinations.ai（SANA 架构） | 8 条 prompt，输出 1024×576 概念底图 |
| 二次创作 | Python 3 / Pillow / NumPy | 刻线点云、加性发光、调色、排印、元数据 |
| 字体 | Noto Serif SC / Noto Sans SC（SIL OFL） | 标题与信息排印 |

**贡献占比**：AI 生成约 **40%**（材质与光影基底）；人工约 **60%**（概念、prompt 设计、算法二次创作、调色、排印、版式）。

**显式标识**：每幅右下角「AI生成　AI-GENERATED」，字高 34 px，为 1080 短边的 3.15%，高于 2.8%（≈30.2 px）；另存无标识"展览版"仅供非报送场景。

**隐式标识**：JPEG EXIF 写入 ImageDescription（含 prompt 摘要）、Software、UserComment（prompt 哈希）、Copyright；seed、尺寸、时间、sha256 见《AI使用过程档案.csv》。

## 6. 数据与版权（两件作品通用）

- 未做图生图、未将第三方照片输入模型；《参考图》仅作形制考据，不进入作品；
- 字体为 SIL OFL 授权；生成服务为公开服务；
- 数字人全程**不使用任何真实人脸照片**，不做人脸替换、不做声音克隆；
- 概念、分镜、prompt、算法、版式均为团队原创；
- 九叔（陈九）为**虚构人物**，与任何真实匠人无关。

## 7. Prompt 全文（静态系列）

### NO.01 屋脊上的光（灰塑 · 石湾陶塑瓦脊）

```
a colourful glazed ceramic relief panel of a dragon and two Chinese opera figures, turquoise amber and gold glaze, mounted on a temple wall, dark background, warm golden light from the left and magenta rim light, macro photograph, ultra detailed
```

- model: sana ｜ size: 1024x576 ｜ seed: 800
- 生成时间：2026-11-02 ｜ sha256: 103f0aa1bc9a10ca

### NO.02 刻线里的光尘（青砖 · 挂线砖雕）

```
a Chinese grey brick relief carving of a peacock and plum blossom on an ancestral hall wall, deep chiselled lines, aged blue grey brick, single raking side light, dark background, macro photograph, ultra detailed
```

- model: sana ｜ size: 1024x576 ｜ seed: 379
- 生成时间：2026-11-02 ｜ sha256: e2e3d3e183821c0c

### NO.03 木纹电路（金漆木雕 · 黑漆贴金）

```
a gilt relief carving panel of a Cantonese opera warrior in armour, gold leaf on black lacquer, deep shadows, warm amber side light, dark background, macro photograph, ultra detailed
```

- model: sana ｜ size: 1024x576 ｜ seed: 1100
- 生成时间：2026-11-02 ｜ sha256: 7962e6c8e7ae55b9

### NO.04 石狮的裂缝（花岗岩 · 石雕）

```
a weathered granite Chinese guardian lion statue sitting on a stone pedestal in front of a temple gate, moss and chisel marks, moonlight and cold blue rim light, dark background, ultra detailed stone texture, cinematic photograph
```

- model: sana ｜ size: 1024x576 ｜ seed: 700
- 生成时间：2026-11-02 ｜ sha256: e6f0521367445e25

### NO.05 鳌鱼与宝珠（灰塑 · 矿物颜料）

```
two colourful ceramic dragon fish flanking a golden flaming pearl, Cantonese roof ridge sculpture, mineral pigments of vermilion indigo jade green and gold, cracked lime plaster, deep shadow, ultra detailed, cinematic
```

- model: sana ｜ size: 1024x576 ｜ seed: 472
- 生成时间：2026-11-02 ｜ sha256: 45748a8408e7bdde

### NO.06 门里的天际线（花岗岩 · 门楼石雕）

```
a carved granite Chinese gate frame with relief of bats and peonies, dark alley foreground, glowing futuristic city skyline and a tall television tower visible through the doorway, teal and magenta light, mist, ultra detailed, cinematic
```

- model: sana ｜ size: 1024x576 ｜ seed: 503
- 生成时间：2026-11-02 ｜ sha256: 8e94896bc06f8c36

### NO.07 CBD 下的长卷（红砂岩 · 浮雕长卷）

```
a long grey stone relief frieze carved with a river landscape and dragon boats, mounted on a low wall along a city street at night, wet pavement with neon reflections, tall glass skyscrapers above, a few pedestrians, wide shot, cinematic
```

- model: sana ｜ size: 1024x576 ｜ seed: 700
- 生成时间：2026-11-02 ｜ sha256: 85a740231282fb85

### NO.08 剥落，升向广州塔（灰塑纹样 · 光粒子）

```
a tall slender twisted lattice television tower glowing magenta and cyan in the far distance at night, thousands of glowing particles rising toward it from a half dissolved carved stone wall in the foreground, mist, cinematic, long exposure
```

- model: sana ｜ size: 1024x576 ｜ seed: 934
- 生成时间：2026-11-02 ｜ sha256: ef0f498fc1d63130

---

# 附：互动叙事作品的提示词全文

P1—P4 的完整提示词见《凿光·第九次显影_互动叙事脚本》**第 6.2 节**（回声、裂缝显字、地名 G1、第九段图像），
P5 语音参数见同节。当前 demo 未调用真实模型，故不产生生成记录；接入后按《AI使用过程档案_H5.csv》同表续记。
