# -*- coding: utf-8 -*-
"""Build the submission document (docx) for the 凿光 series."""
import sys, os, glob, json, csv
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)

SERIF = "宋体"
SANS = "微软雅黑"
INK = RGBColor(0x1a, 0x1a, 0x1a)
GREY = RGBColor(0x5a, 0x5a, 0x5a)
ACC = RGBColor(0x0b, 0x63, 0x7a)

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


def run(p, text, font=SANS, size=10.5, bold=False, color=INK, italic=False, spacing=None):
    r = p.add_run(text)
    r.font.name = font
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    r._element.rPr.rFonts.set(qn("w:eastAsia"), font)
    if spacing:
        rPr = r._element.get_or_add_rPr()
        sp = OxmlElement("w:spacing")
        sp.set(qn("w:val"), str(int(spacing * 20)))
        rPr.append(sp)
    return r


def para(text="", font=SANS, size=10.5, bold=False, color=INK, align=None, before=0, after=4,
         indent=None, line=1.45):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    if indent:
        pf.first_line_indent = Cm(indent)
    if align:
        p.alignment = align
    if text:
        run(p, text, font, size, bold, color)
    return p


def h1(num, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(20)
    p.paragraph_format.space_after = Pt(6)
    run(p, num + "  ", SANS, 11, True, ACC)
    run(p, text, SERIF, 15.5, True, INK, spacing=1)
    # bottom rule
    pPr = p._element.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), "0B637A")
    pbdr.append(bottom)
    pPr.append(pbdr)
    return p


def h2(text, size=11.5):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(3)
    run(p, text, SANS, size, True, INK)
    return p


def bullet(text, size=10.5, level=0):
    p = doc.add_paragraph(style="List Bullet" if level == 0 else "List Bullet 2")
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.4
    run(p, text, SANS, size)
    return p


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexcolor)
    tcPr.append(shd)


def table(headers, rows, widths, font_size=9.2, header_fill="E8EEF1"):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = ""
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(1)
        run(p, h, SANS, font_size, True, INK)
        shade(c, header_fill)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.2
            run(p, str(v), SANS, font_size, False, INK)
    for r in t.rows:
        for i, w in enumerate(widths):
            r.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


# ------------------------------------------------------------------ cover
for _ in range(3):
    doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.LEFT
run(p, "凿 光", SERIF, 46, True, INK, spacing=6)
p = doc.add_paragraph()
run(p, "CHISELED LIGHT", SANS, 13, False, ACC, spacing=6)
p = doc.add_paragraph()
run(p, "— 广州浮雕的八次显影 —", SERIF, 17, True, INK, spacing=2)
doc.add_paragraph()
p = doc.add_paragraph()
run(p, "以陈家祠砖雕、灰塑、木雕、石雕为母题的 AI 视觉系列", SANS, 11, False, GREY)


def cover_line(label, value):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(3)
    run(p, label, SANS, 9, True, GREY)
    run(p, "　" + value, SANS, 9.5, False, INK)


doc.add_paragraph()
cover_line("参赛单元", "第六届粤港澳大湾区大学生艺术节 · 数智创新类")
cover_line("作品类别", "（一）人机协同视觉艺术 — 静态视觉作品")
cover_line("创作方向", "（三）文化遗产的数字化转译与活化")
cover_line("作品形态", "8 幅静态视觉作品（1920×1080）＋ 展示视频 ＋ 说明文档")
cover_line("参赛单位", "＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿")
cover_line("团队署名", "＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿")
cover_line("创作时间", "2026 年 11 月")

doc.add_page_break()

# ------------------------------------------------------------------ 一
h1("一", "概念：为什么是“凿光”")
para("陈家祠（陈氏书院）建成于 1888—1894 年，是岭南宗祠建筑中装饰密度最高的样本之一：砖雕、木雕、石雕、灰塑、陶塑、铜铁铸、彩绘壁画——“三雕两塑一铸一画”在同一组建筑里同时发生。它既是广州的城市记忆，也是一座“材料与光的实验室”。", indent=0.74)
para("浮雕的本体不是“形”，而是“减法的光”。凿去的部分凹下去，光以 35°—50° 掠射而过，阴影把刻线写成字；同一块砖，正午与黄昏会给出两套完全不同的纹样。换言之：雕刻家用减法写字，光负责朗读。", indent=0.74)
para("但今天常见的“数字化转译”有三种失效：", indent=0.74)
bullet("标本化——把雕刻拍成明信片，数字只是换了相纸，文物仍然沉默；")
bullet("贴图化——把纹样当皮肤，霓虹、故障、赛博当调料，传统沦为滤镜；")
bullet("技术化——把生成模型当作者，人退到 prompt 之后，作品只剩“像 AI 画的”。")
para("我们的命题是：如果浮雕是把光“凿”进材料，那么数字化转译就该把光“读”出来——让刻线成为数据通道，让粉化的灰塑成为噪点，让木纹成为电路，让裂缝成为接口，让屋脊成为天线。", indent=0.74)
para("于是有了《凿光》：八次“显影”。石头、砖、木、灰依次通电，从烛火走向霓虹，从物质走向信息。它不是给文物加特效，而是把文物内部本已存在的“光路”翻译给今天的人看。", indent=0.74)

# ------------------------------------------------------------------ 二
h1("二", "主题阐释：转译的三个层级")
para("我们把“数字化转译”拆成三层，每一层都有明确的转译动作，而不是笼统的“加科技感”。", indent=0.74)
table(
    ["层级", "转译对象", "具体动作", "对应画面"],
    [["物质层", "青砖、花岗岩、樟木、灰泥的物理属性", "微距 + 掠射光 + 真实材质词约束；保留凿痕、开片、粉化、结晶颗粒", "01 03 04 05"],
     ["光图层", "刻线造成的阴影结构", "一主一辅布光；主光低角度切入刻线，辅光为霓虹边缘光", "01 02 04"],
     ["信息层", "纹样的“可读性”", "边缘提取 → 刻线点云 → 加性发光；电路化、粒子化、色彩超饱和", "02 03 05 08"]],
    [2.2, 5.2, 6.6, 3.2])
para("“活化”在这里不等于把文物搬进屏幕，而是让它在新的媒介里继续工作：成为城市记忆的接口——观众看到的不是“一张古董照片”，而是“一条仍在传输的数据线”。", indent=0.74)

# ------------------------------------------------------------------ 三
h1("三", "系列结构：八幅分镜")
para("八幅不是八张插图，而是一条连续的光谱：从烛火的暖，走到霓虹的冷；从“物”的实体，走到“信息”的粒子。第 1 幅定调，第 8 幅收束。", indent=0.74)

scenes = json.load(open("_work/spec_final.json", encoding="utf-8"))["scenes"]
extra = {
    1: ("主视觉 / 定调", "屋脊灰塑与石湾陶塑瓦脊。左烛火、右霓虹的双光源在同一件陶塑上交接，制造“时间被折叠”的第一印象。"),
    2: ("由物入数", "祠堂墙面砖雕花鸟。刻线不再是阴影，而是渗出青白色数据粒子的“缝隙”；纹样开始“漏数据”。"),
    3: ("材料即电路", "梁柱金漆木雕的人物故事。黑漆贴金的木纹里隐约浮现电路走线——材料的年轮被读成线路图。"),
    4: ("守与破", "守门石狮子。石面裂纹深处透出赛博蓝光：最坚硬的材料，最先被“接入”。"),
    5: ("色彩的高潮", "屋脊彩色灰塑（鳌鱼、宝珠）。色相做数字化高饱和处理，紫与金对撞，是全系列的色彩峰值。"),
    6: ("时间的并置", "岭南石门楼门框浮雕。以门框为取景器，门后是未来广州的天际线——一步跨过一百年。"),
    7: ("空间的并置", "浮雕长卷墙。镜头拉远，长卷就嵌在现代 CBD 楼下，行人成为尺度参照：文物不是被供起来，而是被“路过”。"),
    8: ("收束 / 升华", "浮雕纹样剥落，化为光粒子飘向广州塔。物质减到零，只剩光——回到“凿光”的命题。"),
}
rows = []
for s in scenes:
    fn, desc = extra[s["no"]]
    rows.append(["%02d" % s["no"], s["title"], s["material"], fn])
table(["序", "标题", "题材 / 工艺", "在系列中的功能"], rows, [1.2, 4.2, 6.0, 5.6], font_size=9.0)

for s in scenes:
    fn, desc = extra[s["no"]]
    h2("%02d　%s" % (s["no"], s["title"]), 11)
    para(desc + "　画面光色：" + "／".join(["#%02X%02X%02X" % tuple(s["accent"])]) + "。", size=10, indent=0.0)

doc.add_page_break()

# ------------------------------------------------------------------ 四
h1("四", "视觉系统")
h2("4.1　画幅与构图")
bullet("统一 16:9 电影画幅（1920×1080），既是屏幕的比率，也是“观看文物”的新展台；")
bullet("单一母题占画面 60% 以上，浅景深把背景压成暗场，让刻线自己发光；")
bullet("视平线取“人的视线高度”——观众不是俯视标本，而是与雕刻平视；")
bullet("第 6、7 幅刻意使用对称与纵深两种相反构图，制造“时间—空间”的对照。")
h2("4.2　光")
bullet("主光：35°—50° 掠射，唯一硬光，负责把刻线读出来；")
bullet("辅光：5600K 冷调或霓虹色边缘光，只打轮廓，负责“通电”；")
bullet("两束光在第 1 幅同一件陶塑上交接，是全系列的“时间轴”。")
h2("4.3　色彩脚本（Color Script）")
para("八幅的主色按“烛火 → 霓虹 → 数据青 → 粒子白”推进，形成可被一眼读出的时间感。", size=10, indent=0.74)
rows = []
for s in scenes:
    rows.append(["%02d" % s["no"], s["title"], "#%02X%02X%02X" % tuple(s["accent"]), s["sub"]])
table(["序", "标题", "主色", "色彩意图"], rows, [1.2, 4.0, 3.0, 8.8], font_size=9.0)
h2("4.4　材质词表（提示词词典）")
para("让模型“认得材料”，是这一系列成立的前提。我们把岭南建筑雕刻的材质拆成可被模型识别的词：青砖 / 挂线砖雕 / 灰塑（灰批）/ 石湾陶塑瓦脊 / 黑漆贴金 / 花岗岩（麻石）/ 樟木 / 蚝壳 / 矿物颜料（朱红、靛蓝、翠绿、金箔）。", size=10, indent=0.74)
h2("4.5　版式：博物馆标签 + 档案编号")
bullet("左上：系列标记“凿光 CHISELED LIGHT / 广州浮雕·数字化转译系列”；")
bullet("左下：编号（NO. 01—08）、中文标题、材质工艺、一句画面说明；")
bullet("右下：“AI生成 AI-GENERATED”显式标识（字高 34 px）；")
bullet("字体：标题用 Noto Serif SC（宋体骨架，字距 +2），信息用 Noto Sans SC；")
bullet("整体形成“文物标本 + 数字档案”的双重身份——既像展签，又像数据记录。")

# ------------------------------------------------------------------ 五
h1("五", "技术实现：三段式人机协同")
para("这一系列不是“一键生成”。生成只完成约 40%，其余 60% 发生在算法与排印。", indent=0.74)
h2("阶段一　生成（AI）")
bullet("文本生成图像：以“材质 + 母题 + 光位 + 画幅”四段式写 prompt（全文见附录 A）；")
bullet("控制变量：固定模型与尺寸（1024×576），逐条记录 seed、时间、文件哈希，便于复现与迭代；")
bullet("产出：8 张概念底图，承担材质与光影的“基底”。")
h2("阶段二　转译（算法）")
para("这是“人类写的算法”对 AI 素材的二次创作，也是本系列“刻线渗出粒子”的技术来源——粒子不是画上去的，是从刻线里“算”出来的：", size=10, indent=0.74)
bullet("灰度化 → 梯度（Sobel / 一阶差分）→ 取 99.2 分位强边缘作为“刻线种子”；")
bullet("在种子上采样 600—1600 个点，按材质区域分配密度；")
bullet("以径向衰减光斑做加性发光合成，叠加 12 px 高斯 bloom；")
bullet("另加 240 个随机漂浮微粒，形成刻线表面“光尘”的空气感。")
h2("阶段三　编排（人工）")
bullet("分离色调（split-toning）：暗部偏青、亮部偏暖，统一八幅的“胶片感”；")
bullet("S 曲线对比 + 饱和度分幅控制（第 5 幅单独拉高至 1.22）；")
bullet("3.6σ 细颗粒、暗角 0.24—0.30，掩盖生成模型的高频缺失；")
bullet("排印、版式、AI 标识、EXIF 元数据写入。")
rows = [["概念、分镜、文本", "人", "20%"],
        ["Prompt 设计与生成", "人 + AI", "20%"],
        ["AI 图像生成", "AI", "40%"],
        ["刻线点云算法", "人（代码）", "10%"],
        ["调色、排印、标识", "人", "10%"]]
table(["环节", "主体", "贡献占比"], rows, [7.0, 5.6, 4.4], font_size=9.2)

# ------------------------------------------------------------------ 六
h1("六", "跨专业协作（2—8 人）")
para("按赛事要求，团队由不同专业学生组成。建议分工如下（可按实际成员调整）：", size=10, indent=0.74)
rows = [["概念与考据", "建筑学 / 艺术史 / 文物", "陈家祠“三雕两塑”形制考据、八幅母题选择、工艺名词校准", "15%"],
        ["提示工程与生成", "数字媒体艺术 / 动画", "Prompt 撰写与迭代、生成参数控制、图像筛选", "20%"],
        ["算法与后期", "计算机 / 数字媒体技术", "刻线点云与发光合成、调色管线、元数据写入", "25%"],
        ["排印与展陈", "视觉传达 / 平面设计", "版式系统、字体与标识、展签与海报", "20%"],
        ["文本与传播", "中文 / 传播学", "创作阐述、展陈文案、短视频脚本", "10%"],
        ["项目管理", "艺术管理", "进度、合规审核、报送材料整合", "10%"]]
table(["角色", "建议专业", "核心贡献", "占比"], rows, [3.4, 4.4, 8.4, 1.8], font_size=9.0)

# ------------------------------------------------------------------ 七
h1("七", "AI 使用说明（合规）")
h2("7.1　工具清单")
rows = [["图像生成", "pollinations.ai（SANA 架构）", "文本生成图像，1024×576 概念底图"],
        ["后期算法", "Python 3 / Pillow / NumPy", "刻线点云、加性发光、调色、排印、元数据"],
        ["字体", "Noto Serif SC / Noto Sans SC（SIL OFL）", "标题与信息排印，可商用"],
        ["文档", "python-docx / LibreOffice", "说明文档与版式输出"]]
table(["环节", "工具", "用途"], rows, [3.0, 7.6, 6.4], font_size=9.0)
h2("7.2　显式标识")
para("每幅作品右下角标注“AI生成　AI-GENERATED”，字高 34 px。按赛事要求，图像类标识字体高度不低于画面最短边的 2.8%（1080×2.8% ≈ 30.2 px），本系列为 3.15%，并保证与背景对比度不低于 4.5:1。另提供不带标识的“展览版”，仅用于非报送场景。", size=10, indent=0.74)
h2("7.3　隐式标识与过程档案")
bullet("JPEG EXIF 写入 ImageDescription / Software / UserComment，记录模型、seed、prompt 哈希；")
bullet("《AI使用过程档案.csv》逐幅记录：prompt 原文、模型、尺寸、seed、生成时间、文件哈希、迭代次数；")
bullet("保留 5—10 张关键步骤截图：底图、裁切校正、刻线点云、调色、版式、标识植入。")
h2("7.4　版权与数据来源")
bullet("生成模型为公开服务，不对第三方摄影作品做图生图；")
bullet("《参考图》文件夹内的图片仅用于形制考据与研究，不进入作品、不对外发布；")
bullet("字体为 SIL OFL 授权；软件均为开源或公开服务；")
bullet("概念、分镜、prompt、算法与版式由团队原创，如涉及第三方素材将另行标注。")

# ------------------------------------------------------------------ 八
doc.add_page_break()
h1("八", "报送清单与规格")
rows = [["01_作品/（8 幅）", "JPG 1920×1080，sRGB，300 dpi 元数据", "展览与传播版（无标识）"],
        ["01_作品/送审版_带AI标识/（8 幅）", "JPG 1920×1080", "报送版，含“AI生成”显式标识"],
        ["02_总览/作品总览.jpg", "4000×2250", "一图看懂八幅关系"],
        ["03_文档/创作方案.docx（本文件）", "A4，含附录", "说明文档（可导出 PDF）"],
        ["04_过程档案/AI使用过程档案.csv", "UTF-8", "prompt、参数、哈希、时间"],
        ["04_过程档案/关键步骤_*.jpg", "1920×1080 ×3", "关键步骤截图（5—10 张要求）"],
        ["展示视频（待渲染）", "MP4 1920×1080，≤5 min，≤1G", "脚本见第九章"]]
table(["文件", "规格", "说明"], rows, [6.8, 6.4, 3.8], font_size=8.8)

h1("九", "展示视频脚本（≤5 分钟）")
rows = [["00:00—00:15", "黑场，环境声（西关街巷、鸟鸣、远处粤曲）", "字幕：1888，广州西关"],
        ["00:15—00:45", "陈家祠屋脊仰拍空镜（实拍或授权素材）", "一声“凿”的音效，切入第 1 幅"],
        ["00:45—03:45", "八幅依次呈现，每幅 20—22 秒，缓慢推近", "左下标签淡入；幅间 0.8 秒黑场 + 凿击声"],
        ["03:45—04:30", "回到第 1 幅，镜头拉远，八幅并置为长卷", "字幕：凿去的是石，留下的是光"],
        ["04:30—05:00", "片尾：AI 工具与 prompt 说明、团队署名、AI 生成标识", "标识停留不少于 2 秒"]]
table(["时间", "画面", "声音 / 字幕"], rows, [3.2, 8.4, 5.4], font_size=8.8)
