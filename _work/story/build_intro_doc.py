# -*- coding: utf-8 -*-
"""生成《作品介绍》docx（赛事要求的"作品介绍文档"）。"""
import os, sys
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.dirname(__file__))
sys.stdout.reconfigure(encoding="utf-8")
from nine_data import TEAM  # noqa

SERIF, SANS = "宋体", "微软雅黑"
INK = RGBColor(0x1A, 0x1A, 0x1A)
GREY = RGBColor(0x5A, 0x5A, 0x5A)
LGREY = RGBColor(0x8A, 0x8A, 0x8A)
ACC = RGBColor(0x0B, 0x63, 0x7A)

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2.2)
sec.top_margin = Cm(2.0)
sec.bottom_margin = Cm(2.0)

st = doc.styles["Normal"]
st.font.name = SANS
st.font.size = Pt(10.5)
st.font.color.rgb = INK
st.element.rPr.rFonts.set(qn("w:eastAsia"), SANS)
st.paragraph_format.line_spacing = 1.45
st.paragraph_format.space_after = Pt(4)


def run(p, text, font=SANS, size=10.5, bold=False, color=INK, spacing=None):
    r = p.add_run(text)
    r.font.name = font
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    r._element.rPr.rFonts.set(qn("w:eastAsia"), font)
    if spacing:
        rPr = r._element.get_or_add_rPr()
        sp = OxmlElement("w:spacing")
        sp.set(qn("w:val"), str(int(spacing * 20)))
        rPr.append(sp)
    return r


def para(text="", font=SANS, size=10.5, bold=False, color=INK, align=None,
         before=0, after=4, indent=None, line=1.45):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before, pf.space_after, pf.line_spacing = Pt(before), Pt(after), line
    if indent:
        pf.first_line_indent = Cm(indent)
    if align:
        p.alignment = align
    if text:
        run(p, text, font, size, bold, color)
    return p


def h1(num, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(18)
    p.paragraph_format.space_after = Pt(7)
    p.paragraph_format.keep_with_next = True
    if num:
        run(p, num + "、", SANS, 12, True, ACC)
    run(p, text, SERIF, 15, True, INK, spacing=1)
    pPr = p._element.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    b = OxmlElement("w:bottom")
    b.set(qn("w:val"), "single"); b.set(qn("w:sz"), "6")
    b.set(qn("w:space"), "4"); b.set(qn("w:color"), "0B637A")
    pbdr.append(b); pPr.append(pbdr)
    return p


def h2(text, size=11.2, before=11):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    run(p, text, SANS, size, True, INK)
    return p


def bullet(text, size=10.2):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.4
    run(p, text, SANS, size)
    return p


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexcolor)
    tcPr.append(shd)


def table(headers, rows, widths, font_size=9.0, header_fill="E8EEF1", center=()):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    tblPr = t._tbl.tblPr
    tblW = OxmlElement("w:tblW")
    tblW.set(qn("w:w"), str(int(sum(widths) * 567)))
    tblW.set(qn("w:type"), "dxa")
    tblPr.append(tblW)
    for i, w in enumerate(widths):
        t.columns[i].width = Cm(w)
    for i, hh in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = ""
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.space_before = Pt(1)
        run(p, hh, SANS, font_size, True, INK)
        shade(c, header_fill)
    trPr = t.rows[0]._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    trPr.append(OxmlElement("w:cantSplit"))
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.line_spacing = 1.25
            if i in center:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run(p, str(v), SANS, font_size, False, INK)
    for r in t.rows:
        for i, w in enumerate(widths):
            r.cells[i].width = Cm(w)
        if len(r._tr.findall(qn("w:trPr"))) == 0:
            r._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(0)
    sp.paragraph_format.line_spacing = Pt(3)
    return t


def rule(before=8, after=8):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    pPr = p._element.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    b = OxmlElement("w:bottom")
    b.set(qn("w:val"), "single"); b.set(qn("w:sz"), "4")
    b.set(qn("w:space"), "1"); b.set(qn("w:color"), "D8D5CF")
    pbdr.append(b); pPr.append(pbdr)


# 页脚页码
f = doc.sections[0].footer
fp = f.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
run(fp, "《凿光·第九次显影》作品介绍　·　", SANS, 8, False, LGREY)
fld = OxmlElement("w:fldSimple")
fld.set(qn("w:instr"), "PAGE")
r = OxmlElement("w:r")
rPr = OxmlElement("w:rPr")
sz = OxmlElement("w:sz"); sz.set(qn("w:val"), "18"); rPr.append(sz)
r.append(rPr)
fld.append(r)
fp._p.append(fld)

# ================================================================== 封面
for _ in range(2):
    doc.add_paragraph()
p = doc.add_paragraph()
run(p, "凿 光", SERIF, 40, True, INK, spacing=6)
p = doc.add_paragraph()
run(p, "CHISELED LIGHT", SANS, 11.5, False, ACC, spacing=6)
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(2)
run(p, "第九次显影", SERIF, 26, True, INK, spacing=8)
p = doc.add_paragraph()
run(p, "THE NINTH IMPRESSION", SANS, 9, False, GREY, spacing=3)
doc.add_paragraph()
p = doc.add_paragraph()
run(p, "作 品 介 绍", SERIF, 18, True, INK, spacing=6)
p = doc.add_paragraph()
run(p, "开发平台 · 软件工具 · 创作流程 · 跨专业协作过程", SANS, 10, False, GREY)


def line(label, value):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(3)
    run(p, label, SANS, 9, True, GREY)
    run(p, "　" + value, SANS, 9.5, False, INK)


doc.add_paragraph()
line("参赛单位", "广东培正学院")
line("团队名称", "外院创设")
line("团队成员", "王梓欣（25 商务英语）　黄萍萍（25 商务英语）　蔡梓桓（25 英语）")
line("", "黎雅文（25 英语）　张一凡（25 英语）　黄海龙（25 计算机科学与技术）")
line("作品类别", "数智创新类 ·（五）多模态与生成叙事 —（2）互动叙事作品")
line("作品形态", "H5 互动叙事（在线 demo / 离线可运行包）＋ 展示视频 ＋ 介绍文档 ＋ AI 使用档案")
line("开发周期", "2026 年 11 月（原型一期）")
line("创作时间", "2026 年 11 月")

doc.add_page_break()

# ================================================================== 一
h1("一", "作品是什么")
para("《凿光·第九次显影》是一部发生在广州陈家祠的**分支互动叙事**作品。", indent=0.74)
para("故事只有一句话：陈家祠的屋脊本该有九段浮雕，第九段在半个世纪前被凿掉了，"
     "只留下一个一指深的凹槽。观众有一个夜晚的时间，把它重新显影一次——但手电的光只够照亮一小块地方。",
     indent=0.74)
para("作品的机制只有一个数字：**光**。初始 62，每一次“看”都要扣。"
     "照亮门楣的蝙蝠，就照不亮砖雕的指纹；为了看清石狮的裂缝把手伸进去，就少看了一次屋脊。"
     "把最贵的看一遍需要 77 点光——也就是说，一个什么都想看的观众，一定会熄灯。"
     "这不是惩罚，是把“看不过来”这件事写成可计算的东西。", indent=0.74)
para("14 个节点、3 条路线、4 个结局，单次通关约 19 分钟，跑满四结局约 60 分钟。", indent=0.74)

h2("它与前作的关系")
para("本作品与《凿光 CHISELED LIGHT——广州浮雕的八次显影》（人机协同视觉艺术·静态视觉作品）共用一套视觉系统："
     "前作的八张成片在本作中降级为“场景底图”，主线换成一次由观众亲手完成的分支叙事。"
     "两部作品是同一系列的两个部分，前作回答“光怎么读”，本作回答“光不够时，谁来选那一块”。", indent=0.74)

# ================================================================== 二
h1("二", "开发平台与软件工具")
para("全部工具均为免费或开源，无商业授权成本。", size=9.6, color=GREY, indent=0.74)
table(["用途", "工具 / 平台", "版本", "说明"],
      [["运行平台", "浏览器（Chromium / Safari / Firefox）", "—", "桌面与移动端自适应；无插件、无依赖"],
       ["交互实现", "原生 JavaScript（ES2019）+ CSS3 + SVG", "—", "零框架、零构建，双击 index.html 即可运行"],
       ["内容数据", "JSON → data.js", "—", "剧情图 story_graph.json 自动生成为运行数据"],
       ["剧本与文档", "python-docx + LibreOffice", "—", "叙事脚本 36 页，导出 PDF 报送"],
       ["场景图处理", "Python 3 + Pillow + NumPy", "3.12", "提亮→软量化→Sobel 描线→网点→暖纸混合"],
       ["扉页绘制", "Python 3 + Pillow + NumPy", "3.12", "网点光晕、朱红日轮、墨色屋脊，全部代码绘制"],
       ["角色语音", "edge-tts（神经语音）", "7.3.1", "37 段，三个音色：九叔 / 阿光 / 旁白"],
       ["配乐合成", "NumPy + lameenc", "—", "96 秒无缝循环，D 羽调式，程序化生成"],
       ["数字人", "SVG + Web Audio decodeAudioData", "—", "约 300 块瓦片拼成剪影，音量包络驱动口型"],
       ["截图与验证", "Microsoft Edge（headless）+ 模板页", "—", "自动化截取全部界面状态，核对排版"],
       ["版本与档案", "本地目录结构 + CSV 记录", "—", "51 行生成记录，参数可复现"]],
      [3.0, 6.4, 1.6, 5.6], font_size=8.8, center=(2,))

# ================================================================== 三
h1("三", "创作流程")
para("五个阶段，每个阶段都有明确的可交付物。", indent=0.74)
table(["阶段", "主要工作", "交付物"],
      [["① 选题与考据", "读赛事附件 4；确定“延续《凿光》世界”的方向；核陈家祠“三雕两塑”形制与工艺名词",
        "选题说明、形制词表"],
       ["② 剧本与分支", "故事世界设定；三幕结构；14 节点 3 路线 4 结局；变量与代价表；四结局全文",
        "叙事脚本 36 页"],
       ["③ 原型实现", "状态机；光量尺；字幕框与气泡；十格光量；结局判定；60 秒兜底",
        "可运行 H5 原型"],
       ["④ 视听制作", "8 张场景图处理 + 1 张扉页；37 段语音；96 秒配乐；九叔数字人与口型",
        "全部音视频资产"],
       ["⑤ 合规与报送", "AI 显式/隐式标识；生成记录；介绍文档；展示视频脚本；离线与在线两种交付",
        "报送包"]],
      [3.2, 9.6, 4.2], font_size=8.8)

h2("流程里的三个转折")
bullet("第一版只做“一次看一个场景”的线性叙事，跑不通——因为观众没有“失去”的感觉。改成光量可耗尽后，取舍才成立。")
bullet("图像先后做了三版处理：纯平涂（糊）、保真优先（像加过滤镜的照片）、最后选的“平涂+网点”（漫画感最强）。"
       "三版对比留在过程档案里。")
bullet("配音换了两次音色：最初选的音色在服务里不存在，改用 Yunjian 并压慢 20%、降低 6Hz，才像 65 岁的人。")

# ================================================================== 四
h1("四", "技术实现")
h2("4.1　整体架构")
para("整站是零构建的静态站点：`index.html` + `style.css` + `app.js` + `data.js` + `audio.js` + `img_c/` + `audio/`。"
     "剧情与选项全部数据驱动，`story_graph.json` 是唯一数据源，改剧情不用碰代码。", indent=0.74)

h2("4.2　叙事状态机")
para("四个变量：光（0—100，初始 62）、纹（−100—+100，初始 0）、声（0—100，初始 12）、凿痕（动作标签集合）。"
     "每个选项声明它的增减与去向，进入节点时结算。结局判定极简：", indent=0.74)
table(["条件", "结局"],
      [["光归零（任意节点）", "E4 熄灯的人"],
       ["第九刀选「补一段」", "E1 守形者"],
       ["第九刀选「凿空它」", "E2 放光者"],
       ["第九刀选「放下凿子」（需声 ≥ 55）", "E3 第九段（隐藏）"],
       ["60 秒无操作", "自动选第一项，保证现场演示不死机"]],
      [9.0, 6.6], font_size=8.8)
para("前面所有变量只做两件事：解锁选项、改写文本。真正的决定永远是观众在最后一刀上按下的那一下。"
     "这样作品不会变成“算分游戏”，而更接近一部小说。", size=9.6, color=GREY, indent=0.74)

h2("4.3　生成层：AI 与算法的边界")
para("这一节关系到报送材料的可信度，所以写清楚。", indent=0.74)
table(["环节", "由谁产出", "是否生成式 AI"],
      [["剧本、分支、全部台词、交互逻辑、版式", "人工", "否"],
       ["8 张场景图的二次加工", "人工写的图像算法", "否"],
       ["N00 扉页", "人工写的绘制代码", "否"],
       ["九叔数字人（SVG 瓦片剪影 + 口型）", "人工写的代码", "否"],
       ["96 秒配乐", "人工写的合成算法", "否"],
       ["37 段角色语音", "edge-tts 神经语音", "**是**"],
       ["回声 / 裂缝显字 / 地名 / 第九段图像", "调用位已实现，演示走回落", "接模型后为是"]],
      [7.6, 5.2, 3.0], font_size=8.8, center=(2,))

h2("4.4　音频管线")
bullet("37 段语音按角色分三个音色；九叔的播放速率随“声”值变化（1.15× / 1.00× / 0.88×），听得越多他越慢。")
bullet("配乐 96 秒无缝循环，有人说话时 120 毫秒内压到三成，说完半秒回到原量，进结局再压一次。")
bullet("九叔的口型由真实语音驱动：进节点时用 decodeAudioData 解出 24 帧/秒音量包络，播放时按时间取包络值。"
       "解码只读、不接管播放，所以不会把声音弄哑。")

# ================================================================== 五
h1("五", "跨专业协作过程")
para("团队 6 人，三个专业：英语、商务英语、计算机科学与技术。分工等量，各约 1/6、无主次。", indent=0.74)
table(["成员", "年级 / 专业", "核心贡献", "占比"], TEAM, [2.8, 4.6, 8.0, 1.8],
      font_size=8.6, center=(0, 3))
para("占比按六人均分列出；实际投入仍在各自分工内浮动，此处只表示责任等量。", size=9.2, color=GREY, indent=0)

h2("协作是怎么发生的")
para("三个专业各说一种语言：一边是“这句话对不对”，另一边是“这个跑不跑得起来”。"
     "跨专业的价值不在于名册好看，而在于这两种语言必须互相翻译一次——翻不过去的，就是作品里最容易垮的地方。",
     indent=0.74)
bullet("剧本写“浮雕是减法的光”，技术侧必须把它变成可执行规则——“照亮即消耗、凹槽即位置”；"
       "反过来，状态机跑出来太像游戏，叙事侧要求把所有数值藏起来，只留底部一条十格的光量尺。")
bullet("语言侧去查《营造法式》与陈家祠的工艺名词，把“灰塑”“挂线砖雕”“黑漆贴金”核到对得上实物；"
       "技术侧负责把这些词变成场景参数与画面处理流程，而不是滤镜名字。")
bullet("配音是本项目最长的单点工作：37 段、105 秒。语言侧逐句校听，技术侧调语速与混音，"
       "来回四轮，才让一个虚构的 65 岁匠人听起来不像报幕员。")
para("剧本第七稿里有三处修改是技术侧提出的——比如“拿不到的东西灰显，不要隐藏”。"
     "理由是：观众得看见自己错过了什么，遗憾才成立。这句话最后被写进了第一幕的设计原则。", indent=0.74)

h2("协作留下的痕迹")
table(["痕迹", "位置"],
      [["剧本七稿的版本差异", "_work 目录下的 build_docx.py 历史与 nine_data.py 修改记录"],
       ["场景图三版处理方案对比", "_work/anime_test/compare.jpg、v3_all.jpg"],
       ["37 段语音的参数与时长", "04_过程档案/AI使用过程档案_H5.csv"],
       ["配乐的三次参数调整", "_work/story/make_music.py 中的参数注释"],
       ["界面改版（暗黑 → 漫画分格）的对比", "05_H5演示/预览_六屏.png 与过程截图"]],
      [6.6, 9.6], font_size=8.8)

# ================================================================== 六
h1("六", "完成度与可运行性")
table(["项", "状态"],
      [["14 节点全流程", "已完成，可从头玩到结局"],
       ["3 条路线 / 4 个结局", "已完成，含隐藏结局 E3（需 声 ≥ 55）"],
       ["光量耗尽短路 E4", "已完成，任意节点触发"],
       ["60 秒兜底", "已完成，现场演示不会卡死"],
       ["37 段语音 / 96 秒配乐", "已完成，可现场播放"],
       ["九叔数字人 + 口型", "已完成（2D 分层，无 viseme 元音区分）"],
       ["AI 生成点 P1—P4", "调用位已实现；演示走本地回落文本，页面明标「演示回落文本」"],
       ["在线访问", "需部署后提供链接"],
       ["展示视频", "已完成：1920×1080 / 30fps / AAC 立体声 / 3 分 51 秒 / 37 MB"]],
      [5.4, 12.4], font_size=8.8)

para("运行方式有三种，任选其一：", indent=0.74, before=6)
bullet("在线链接：部署到静态托管后访问（推荐给评审）。")
bullet("离线包：解压 05_H5演示.zip，双击 index.html 即可玩，无需联网、无需安装。")
bullet("本地服务：目录内执行 python -m http.server 8777，浏览器打开 127.0.0.1:8777。")

# ================================================================== 七
h1("七", "报送清单")
table(["文件 / 目录", "规格", "用途"],
      [["凿光·第九次显影_作品介绍_外院创设黄萍萍.docx（本文件）", "A4，约 10 页", "赛事「作品介绍文档」"],
       ["凿光·第九次显影_互动叙事脚本_外院创设黄萍萍.docx / .pdf", "A4，36 页", "叙事脚本（剧本正文、四结局、提示词全文）"],
       ["05_H5演示.zip", "4.9 MB，54 个文件", "离线可运行 demo"],
       ["（在线链接）", "部署后填写", "赛事「可运行的 demo 或在线访问链接」"],
       ["关键步骤截图 10 张", "PNG 1600×1000", "赛事「关键步骤截图 5—10 张」"],
       ["AI使用过程档案_H5.csv", "51 行", "赛事「AI 使用过程档案」"],
       ["AI使用说明.md", "—", "工具、环节、占比、版权"],
       ["分支图.png", "1000×1340", "14 节点／3 路线／4 结局结构图"],
       ["story_graph.json", "49 KB", "机器可读剧情图，供技术复核"],
       ["凿光·第九次显影_展示视频_外院创设黄萍萍.mp4", "1920×1080 / 30fps / 3:51 / 37 MB", "赛事「展示视频」"]],
      [6.4, 4.6, 6.8], font_size=8.6)

rule(before=14, after=8)
p = doc.add_paragraph()
run(p, "凿去的地方，光才进得来。", SERIF, 12.5, True, INK)
p = doc.add_paragraph()
run(p, "可光进来了，凿去的东西就回不来了。", SERIF, 12.5, True, INK)

out = os.path.join(ROOT, "03_文档", "凿光·第九次显影_作品介绍_外院创设黄萍萍.docx")
doc.save(out)
print("saved", out, os.path.getsize(out) // 1024, "KB")
