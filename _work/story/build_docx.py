# -*- coding: utf-8 -*-
"""生成《凿光·第九次显影》互动叙事脚本 docx。"""
import os, sys, json
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
from nine_data import *  # noqa

sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)

SERIF, SANS = "宋体", "微软雅黑"
INK = RGBColor(0x1A, 0x1A, 0x1A)
GREY = RGBColor(0x5A, 0x5A, 0x5A)
LGREY = RGBColor(0x8A, 0x8A, 0x8A)
ACC = RGBColor(0x0B, 0x63, 0x7A)
AMBER = RGBColor(0x8A, 0x62, 0x2A)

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
         indent=None, line=1.45, left=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before, pf.space_after, pf.line_spacing = Pt(before), Pt(after), line
    if indent:
        pf.first_line_indent = Cm(indent)
    if left:
        pf.left_indent = Cm(left)
    if align:
        p.alignment = align
    if text:
        run(p, text, font, size, bold, color)
    return p


def h1(num, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(20)
    p.paragraph_format.space_after = Pt(7)
    p.paragraph_format.keep_with_next = True
    if num.startswith("附录"):
        run(p, num, SANS, 11, True, ACC)
        run(p, "　", SANS, 11)
    elif num:
        run(p, num + "、", SANS, 12, True, ACC)
    run(p, text, SERIF, 15.5, True, INK, spacing=1)
    pPr = p._element.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    b = OxmlElement("w:bottom")
    b.set(qn("w:val"), "single"); b.set(qn("w:sz"), "6")
    b.set(qn("w:space"), "4"); b.set(qn("w:color"), "0B637A")
    pbdr.append(b); pPr.append(pbdr)
    return p


def h2(text, size=11.5, before=12):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    run(p, text, SANS, size, True, INK)
    return p


def bullet(text, size=10.5, level=0, color=INK):
    p = doc.add_paragraph(style="List Bullet" if level == 0 else "List Bullet 2")
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.4
    run(p, text, SANS, size, False, color)
    return p


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexcolor)
    tcPr.append(shd)


def table(headers, rows, widths, font_size=9.0, header_fill="E8EEF1", align_center_cols=()):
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
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = ""
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.space_before = Pt(1)
        run(p, h, SANS, font_size, True, INK)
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
            if i in align_center_cols:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            txt = str(v)
            bold = txt.startswith("★")
            run(p, txt, SANS, font_size, bold, INK)
    for r in t.rows:
        for i, w in enumerate(widths):
            r.cells[i].width = Cm(w)
        if len(r._tr.findall(qn("w:trPr"))) == 0:
            r._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(0)
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.line_spacing = Pt(3)
    return t


def rule(color="D8D5CF", before=6, after=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    pPr = p._element.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    b = OxmlElement("w:bottom")
    b.set(qn("w:val"), "single"); b.set(qn("w:sz"), "4")
    b.set(qn("w:space"), "1"); b.set(qn("w:color"), color)
    pbdr.append(b); pPr.append(pbdr)
    return p


def footer_pagenum():
    f = doc.sections[0].footer
    p = f.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run(p, "《凿光·第九次显影》互动叙事脚本　·　", SANS, 8, False, LGREY)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    r = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    sz = OxmlElement("w:sz"); sz.set(qn("w:val"), "18"); rPr.append(sz)
    r.append(rPr)
    fld.append(r)
    p._p.append(fld)


footer_pagenum()

# ================================================================== 封面
for _ in range(2):
    doc.add_paragraph()
p = doc.add_paragraph()
run(p, "凿 光", SERIF, 44, True, INK, spacing=6)
p = doc.add_paragraph()
run(p, "CHISELED LIGHT", SANS, 12.5, False, ACC, spacing=6)
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(4)
run(p, "第 九 次 显 影", SERIF, 30, True, INK, spacing=8)
p = doc.add_paragraph()
run(p, "THE NINTH IMPRESSION", SANS, 10, False, GREY, spacing=3)
doc.add_paragraph()
p = doc.add_paragraph()
run(p, "— 一次由观看者亲手完成的显影 —", SERIF, 14, True, INK, spacing=2)
p = doc.add_paragraph()
run(p, "分支互动叙事｜H5 网页端｜14 个节点 · 3 条路线 · 4 个结局", SANS, 10, False, GREY)
doc.add_paragraph()
p = doc.add_paragraph()
run(p, "叙事脚本 · 交互设计 · AI 生成层设计", SANS, 11, False, ACC)


def cover_line(label, value):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(3)
    run(p, label, SANS, 9, True, GREY)
    run(p, "　" + value, SANS, 9.5, False, INK)


doc.add_paragraph()
cover_line("参赛单元", META["unit"])
cover_line("作品类别", META["cat"])
cover_line("核心技术", "多模态大模型、实时语音生成、虚拟数字人、AI 剧本创作、图像生成")
cover_line("作品形态", "H5 互动叙事（在线 demo）＋ 5 分钟展示视频 ＋ 说明文档 ＋ AI 使用档案")
cover_line("单次时长", META["runtime"])
cover_line("参赛单位", "广东培正学院")
cover_line("团队名称", "外院创设")
cover_line("团队成员", "王梓欣（25 商英）　黄萍萍（25 商英）　蔡梓桓（25 英语）")
cover_line("", "黎雅文（25 英语）　张一凡（25 英语）　黄海龙（25 计科）")
cover_line("创作时间", META["date"])

doc.add_page_break()

# ================================================================== 目录
h1("", "目录")
toc = [
    ("一", "作品定位：为什么必须是互动"),
    ("二", "故事世界：一座少了一段的屋脊"),
    ("三", "叙事结构：变量、代价与分支"),
    ("四", "节点脚本 N00—N11"),
    ("五", "四个结局"),
    ("六", "AI 生成层：五个生成点与提示词全文"),
    ("七", "交互与界面"),
    ("八", "视听：八张成片如何变成十二个场景"),
    ("九", "跨专业协作"),
    ("十", "5 分钟展示视频脚本"),
    ("十一", "报送清单与关键步骤截图"),
    ("十二", "开发排期"),
    ("附录 A", "九叔与阿光台词表（可直接配音）"),
    ("附录 B", "结局判定矩阵与文本变体"),
    ("附录 C", "变量增减全表（开发用）"),
]
for num, title in toc:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.tab_stops.add_tab_stop(Cm(1.55), WD_TAB_ALIGNMENT.LEFT)
    lab = num if num.startswith("附录") else num + "、"
    run(p, lab, SANS, 9.5, True, ACC)
    run(p, "\t", SANS, 9.5)
    run(p, title, SANS, 10.5, False, INK)

rule(before=10, after=4)
para("说明：本文件是《凿光·第九次显影》的叙事脚本，可直接用于配音、前端实现与报送说明文档。"
     "第 4 章是完整可拍的脚本正文；第 6 章是 AI 生成层的技术规格；第 9—12 章是协作、视频与报送。",
     size=9.5, color=GREY, indent=0)

doc.add_page_break()

# ================================================================== 一
h1("一", "作品定位：为什么必须是互动")

h2("1.1　一句话", before=4)
p = doc.add_paragraph()
p.paragraph_format.left_indent = Cm(0.6)
p.paragraph_format.space_before = Pt(4)
p.paragraph_format.space_after = Pt(8)
run(p, LOGLINE, SERIF, 11.5, False, INK)

h2("1.2　延续《凿光》，但换一种减法")
para("《凿光》系列把浮雕读作“减法的光”：凿去处凹下，光掠过时阴影把刻线写成字。"
     "八幅成片回答的是“光怎么读”。这一部要回答的是下一步——如果光只够读一小块地方，谁来选那一块？",
     indent=0.74)
para("这个问题没法用视频回答。视频里所有的光都会被匀给整个画面，观众不会失去任何东西。"
     "而在《第九次显影》里，光是一个会耗尽的数：你照亮门楣的蝙蝠，就照不亮砖雕的指纹；"
     "你为了看清裂缝把手伸进去，就少看了一次屋脊。",
     indent=0.74)
para("所以互动在这里不是形式炫技，它是主题唯一的正确载体：只有亲手把光用掉，"
     "才会理解“被看见”是一种稀缺资源——而这正是那一整条屋脊、那个瞎掉的匠人、"
     "和今天所有正在剥落的灰塑，共同面对的事。", indent=0.74)

h2("1.3　三条设计原则")
bullet("不惩罚好奇，只标价好奇。每个“看”的选项都能选，但要付光。作品不教人该看什么，只让人自己算这笔账。")
bullet("技术不替人做决定。AI 只负责“回声”——把观众做过的事写成一句话；结局、路线、那一刀，全部由人选择。")
bullet("缺失是可见的。拿不到的东西不隐藏，灰显。观众要能看见自己错过了什么，才有遗憾可言。")

h2("1.4　与赛事条款的对应")
table(["赛事要求（附件 4）", "本作如何满足", "所在章节"],
      [["（五）2 互动叙事：设计分支剧情系统", "14 节点 / 3 条路线 / 4 结局的状态机，含隐藏结局", "第三、四章"],
       ["（五）2 观众通过选择触发 AI 生成的不同叙事走向", "5 个生成点：回声、裂缝显字、地名、终局图像、语音", "第六章"],
       ["（五）2 可结合小程序或网页端实现交互体验", "H5 网页端，提供在线 demo 链接", "第七章"],
       ["（五）1 多模态：文本／图像／音频／虚拟人融合", "文本 + 8 张场景图 + TTS + 数字人九叔 + 生成图像", "第四、六、八章"],
       ["总体（一）2—8 名不同专业学生", "6 人，三个专业：英语 / 商务英语 / 计算机科学与技术；分工与占比明确", "第九章"],
       ["总体（二）AI 显式／隐式标识", "网页常驻角标 2.8 vh、AI 气泡小标、视频起始 2 秒、元数据", "6.4"],
       ["总体（三）艺术为核心，避免技术堆砌", "AI 只做“回声”，叙事与伦理判断全部人工", "1.3、6.3"],
       ["总体（四）可展示：提供可运行 demo 或链接", "在线 demo + 6 秒超时回落，保证现场不断线", "7.4、6.3"],
       ["报送（一）5 分钟展示视频", "逐镜脚本与时间码", "第十章"]],
      [6.4, 8.0, 2.2], font_size=8.8)


# ================================================================== 二
h1("二", "故事世界：一座少了一段的屋脊")

h2("2.1　时间与地点", before=4)
para("广州，陈家祠（陈氏书院），冬至前夜。凌晨零点十二分你推门进去，天亮在六点三十七分出来。"
     "全片是一条真实的夜线：从 00:12 到 06:37，每一个节点都标着钟点，观众能感觉到天在亮。",
     indent=0.74)
para("陈家祠是岭南宗祠建筑里装饰密度最高的样本之一：“三雕两塑”——砖雕、木雕、石雕、陶塑、灰塑——"
     "在同一组建筑里同时发生。这条屋脊全长二十七米，由八段陶塑瓦脊拼接，每一段一个故事。"
     "本作的全部场景都在这座建筑里发生，不虚构空间，只虚构那缺失的第九段。", indent=0.74)

h2("2.2　三个角色")
table(["角色", "形态", "小传", "在作品里的功能"],
      [[c[0], c[1], c[2], c[3]] for c in CHARS], [2.4, 3.0, 7.4, 3.8], font_size=8.8)

h2("2.3　世界规则（三条，全片不解释，只执行）")
para("① 光只用一次。你照亮过的地方不会更亮，只会更暗——因为电在耗。", indent=0.74)
para("② 凹就是位置。凿掉的东西不占地方，但它占位置。第九段是一片连续的凹槽，不是空白。", indent=0.74)
para("③ 只有被看过的才成形。第九段必须被“读”过一次才算存在，所以它一直在等一个人来。", indent=0.74)
para("这三条规则构成了全部机制的合法性：为什么选择要付光（规则①），为什么第九段可以补"
     "（规则②），为什么观众的到场本身就是内容（规则③）。", indent=0.74, color=GREY, size=9.8)

h2("2.4　事实与虚构的界限")
para("必须说清楚，因为这是赛事“原创与合规”的硬要求：", indent=0.74)
bullet("真实的：陈家祠的建筑形制、“三雕两塑”的工艺、砖雕最薄处约两毫米、灰塑粉化、"
       "鳌鱼置于屋脊“压火”的民俗说法、广州塔的高度与方位、中山七路的走向。")
bullet("虚构的：第九段屋脊的存在与被凿除、匠人“陈九”及其一生、阿光这个数据残影。"
       "九叔是虚构人物，不对应任何真实匠人；他的形象由瓦片、灰塑碎片与点云拼合而成，"
       "全程不使用任何真实人脸照片。")
bullet("不作承诺的：本作不声称能“复原”任何已消失的文物。四个结局里出现的第九段图像，"
       "全部标注“AI 生成，非文物原貌”。")


# ================================================================== 三
h1("三", "叙事结构：变量、代价与分支")

h2("3.1　三幕与“三访屋脊”", before=4)
para("全片是回旋结构：屋脊出现三次，每次的目光都不同。第一次是数（发现缺一段），"
     "第二次是判（放它们走还是钉住），第三次是站（站到那个位置上）。", indent=0.74)
table(["幕", "节点", "这一幕在问什么", "功能"],
      [[s[0].replace("<br>", " "), s[1], s[2], s[3]] for s in STRUCT], [3.0, 2.2, 7.2, 4.2],
      font_size=8.8)

h2("3.2　四个变量")
table(["变量", "代号", "范围", "初值", "含义", "作用"], VARS, [1.9, 1.6, 2.2, 1.2, 7.0, 3.7],
      font_size=8.4, align_center_cols=(1, 2, 3))

h2("3.3　代价表：一次“看”值多少光")
para("这是全作的算术核心。初始 62，全部“最贵”的看一遍需要 77——也就是说，"
     "一个什么都想看的观众，一定会熄灯。这不是惩罚，这是设计：作品用数字把“看不过来”这件事说出来。",
     indent=0.74)
table(["节点", "最贵的看", "光耗", "最省的看", "光耗"],
      [["N01", "照门楣的蝙蝠", "−8", "直接跨进去，不看", "0"],
       ["N02", "伸手去摸那段空脊", "−5", "问：你是谁", "0"],
       ["N03", "用手电从侧面斜照", "−12", "关掉手电，只让月光进来", "0"],
       ["N04", "用竹凿刮掉一点金", "−10", "听它讲那段戏", "0"],
       ["N05", "把手伸进裂缝", "−14", "替它擦掉青苔", "−4"],
       ["N06", "放它们走", "−8", "先问它们要去哪儿", "−3"],
       ["N07", "走进中间那道缝", "−10", "什么也不做，看一会儿", "0"],
       ["N08", "给它形", "−10", "给它声音", "0"],
       ["合计", "—", "−77 → 必然熄灯（E4）", "—", "−7 → 剩余 55"]],
      [1.8, 6.6, 3.4, 6.6, 1.6], font_size=8.8, align_center_cols=(0, 2, 4))
para("反过来，最省的走法只花 7 点光。但它只换来很低的声值——光省下来了，人却没听见。"
     "两条极端路径都不通向最好的结局，这就是本作的道德设计。", indent=0.74)

h2("3.4　分支图")
pic = os.path.join(ROOT, "03_文档", "分支图.png")
doc.add_picture(pic, width=Cm(15.6))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run(p, "图 1　《凿光·第九次显影》分支结构（14 个节点 · 3 条路线 · 4 个结局）",
    SANS, 8.5, False, GREY)

h2("3.5　结局判定")
table(["序", "条件", "判定值", "结局", "备注"], DECISION, [1.0, 5.6, 3.6, 3.4, 5.0], font_size=8.6,
      align_center_cols=(0, 2))
para("判定逻辑刻意做得极简：前面所有变量只做两件事——解锁选项、改写文本。真正的决定永远是"
     "观众在第九刀上按下的那一下。这样作品不会变成一个“算分”的游戏，而是一部小说。",
     indent=0.74, color=GREY, size=9.8)

doc.add_page_break()

# ================================================================== 四
h1("四", "节点脚本 N00—N11")
para("以下为完整脚本正文。每个节点包含：画面、声音、交互、旁白与对白、选项与后果、设计注。"
     "可直接据此配音与实现。", size=9.8, color=GREY, indent=0)

for n in NODES:
    extra = "　★ 本节点含 AI 实时生成" if n.get("ai") else ""
    h2("%s　%s%s" % (n["id"], n["title"].replace("｜", "｜"), extra), size=11.5, before=14)
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(5)
    run(p, "%s　·　%s　·　%s 秒　·　场景素材：%s" %
        (n["clock"], n["place"], n["dur"], n["asset"]), SANS, 8.8, False, ACC)

    table(["项", "内容"],
          [["画面", n["picture"]], ["声音", n["sound"]], ["交互", n["ui"]]],
          [1.4, 14.8], font_size=8.6, header_fill="F2F0EC")

    if n["mono"]:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(2)
        run(p, "旁白", SANS, 8.5, True, GREY)
        for m in n["mono"]:
            para(m, font=SERIF, size=10.8, indent=0.74, after=3, line=1.55)

    if n["dial"]:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(2)
        run(p, "对白", SANS, 8.5, True, GREY)
        for who, line in n["dial"]:
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.74)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.45
            col = AMBER if who == "九叔" else (ACC if who == "阿光" else GREY)
            run(p, who + "：", SANS, 9.5, True, col)
            run(p, line, SERIF, 10.5, False, INK)

    if n["choices"]:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(5)
        p.paragraph_format.space_after = Pt(2)
        run(p, "选项", SANS, 8.5, True, GREY)
        rows = []
        for c in n["choices"]:
            dest = c["to"]
            if dest == "E?":
                dest = "按 3.5 判定 → E1—E4"
            elif dest.startswith("E"):
                dest = ["E1 守形者", "E2 放光者", "E3 第九段", "E4 熄灯的人"][int(dest[1]) - 1]
            elif dest.startswith("N"):
                dest = dest + " " + next((x["title"].split("｜")[-1] for x in NODES
                                          if x["id"] == dest), "")
            br = "　【" + c["branch"] + "】" if c.get("branch") else ""
            res = c["result"] + br + ("　→ " + dest if dest != "E?" else "")
            rows.append([c["k"], c["label"], c["cost"], res])
        table(["", "动作", "代价", "后果与去向"], rows, [0.9, 4.2, 3.9, 7.2], font_size=8.4,
              align_center_cols=(0,))

    if n["note"]:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.left_indent = Cm(0.4)
        run(p, "设计注　", SANS, 8.3, True, AMBER)
        run(p, n["note"], SANS, 8.6, False, GREY)


# ================================================================== 五
h1("五", "四个结局")
para("四个结局不是四种“完成度”，是四种伦理。它们都成立，也都有代价。", size=10, color=GREY, indent=0)

for e in ENDINGS:
    h2("%s　%s　%s" % (e["id"], e["name"], e["en"]), size=12, before=14)
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(5)
    run(p, "触发：" + e["cond"] + "　·　影像调性：" + e["tone"], SANS, 8.8, False, ACC)
    for t in e["text"]:
        para(t, font=SERIF, size=10.8, indent=0.74, after=4, line=1.6)
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.left_indent = Cm(0.74)
    run(p, e["last"], SERIF, 12.5, True, INK)
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(10)
    p.paragraph_format.left_indent = Cm(0.4)
    run(p, "生成图像 prompt　", SANS, 8.3, True, AMBER)
    run(p, e["gen"], SANS, 8.2, False, GREY)


# ================================================================== 六
h1("六", "AI 生成层：五个生成点与提示词全文")
h2("6.1　五个生成点", before=4)
table(["代号", "名称", "触发位置", "产出", "模型 / 工具", "作用"], AI_POINTS,
      [1.2, 2.6, 2.6, 3.6, 4.0, 4.4], font_size=8.2, align_center_cols=(0,))
para("五个生成点里，只有 P1 和 P2 会真正改写“观众读到的话”，P3 会改写“世界里的一个词”，"
     "P4 改写“最后一张图”。九叔的全部台词是预写文本，不参与实时生成——理由是："
     "一个已经看不见的人，他不该再被模型改写一次。", indent=0.74)

h2("6.2　提示词全文")
for title, where, body in PROMPTS:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(2)
    run(p, title, SANS, 10, True, INK)
    run(p, "　·　" + where, SANS, 8.5, False, GREY)
    t = doc.add_table(rows=1, cols=1)
    t.style = "Table Grid"
    t.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    c = t.rows[0].cells[0]
    c.text = ""
    shade(c, "F7F5F1")
    first = True
    for ln in body.split("\n"):
        p = c.paragraphs[0] if first else c.add_paragraph()
        first = False
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.line_spacing = 1.3
        run(p, ln if ln else " ", SANS, 8.4, False, INK)
    c.width = Cm(16.2)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)

h2("6.3　兜底策略（现场 demo 不能断）")
bullet("超时：任一生成请求 6 秒未返回，直接切预写文本（P1 备 3 套、P2 备 3 套，按 trace 哈希取模选取）。")
bullet("断网：全部生成关闭，界面右下角出现一枚很小的“离线”记号，叙事照常走完——"
       "作品必须能在一台没有网络的电脑上跑完整。")
bullet("内容安全：生成文本先过关键词过滤，再过一次语义检查（是否出现真实人名、地名争议、"
       "身体伤害描写）；不通过即回落。")
bullet("地名白名单：P3 的输出必须命中本地维护的广州地名表，否则从参考池取——"
       "绝不让模型编造一个不存在的“南边”。")

h2("6.4　标识与合规")
table(["项", "具体做法", "状态"], COMPLIANCE, [2.8, 11.4, 2.0], font_size=8.6,
      align_center_cols=(2,))


# ================================================================== 七
h1("七", "交互与界面")
h2("7.1　屏幕与控件", before=4)
bullet("竖屏优先（手机），横屏与桌面自适应；不使用“按钮”这一控件——选择靠移动光斑触发，轻点确认。")
bullet("三件常驻 UI：右上角 AI 标识（2.8 vh）；底部一条极细的光量线（暖色，从左往右变暗）；"
       "右下角凿痕计数（不显示数字，显示为刻痕的道数）。")
bullet("转场一律 0.6 秒黑场加一声瓦片轻响，不用淡入淡出——这是“换一块材料看”，不是“切换页面”。")
bullet("文字逐字浮现，90 ms/字；标点后停 220 ms。全片没有一句“请选择”，没有一次“正确／错误”反馈。")

h2("7.2　光量条：唯一可见的规则")
para("底部那条线是观众唯一能随时读到的信息。它不闪烁、不报警，只是慢慢地从右往左暗下去。"
     "当它剩不到 20，线会开始轻微抖动——不是提醒，是手电快没电时的那种抖。"
     "归零的瞬间没有音效，只有黑场，然后直接进入 E4。", indent=0.74)

h2("7.3　无障碍")
bullet("全部文案可朗读（Web Speech API 或预生成音频）；")
bullet("色弱模式：光量改用纹理表达（横纹→斜纹→实心），不依赖颜色；")
bullet("键盘可完成全流程：Tab 在光斑间移动，Enter 确认，Esc 暂停；")
bullet("尊重 prefers-reduced-motion：关闭粒子与抖动，只保留黑场转场。")

h2("7.4　技术栈")
para("先说清楚：随本文件交付的 H5 demo 是原型——原生 JS、零构建、可直接双击打开，"
     "目的是让评审当场就能玩到；下表是正式上线版的技术选型。两者交互逻辑与数据结构完全一致，"
     "`story_graph.json 与 data.js 双向可换。", size=9.6, color=GREY, indent=0.74)
table(["层", "选型与说明"], TECH, [2.6, 13.6], font_size=8.6)
para("原型实测：8 张场景图（JPEG 1280 宽）+ 38 段音频，交付目录共 5.2 MB，"
     "无需服务器、无外部依赖，断网可用。", size=9.6, color=GREY, indent=0.74)


# ================================================================== 八
h1("八", "视听：八张成片如何变成十二个场景")
h2("8.1　场景映射", before=4)
para("视觉方向为彩色漫画分格：纸底、墨框、网点与气泡对话框，八张成片经“提亮—平涂—网点”三道处理，"
     "从夜景转为明亮的印刷质感，不再是暗调电影感。页面本身是一张漫画页：上方一格画面，下方字幕框与气泡，"
     "底部一条十格的光量尺。", indent=0.74)
para("《凿光》系列的八张成片直接作为本作的场景底图——这是两部作品共用一套视觉系统的原因，"
     "也是“延续《凿光》世界”这句话的具体含义。三个节点复用同一张图，靠局部裁切、"
     "光位变化与 UI 层区分。", indent=0.74)

MAP = [("N01", "门｜门里的天际线", "06", "整幅，压暗门框，提亮门洞"),
       ("N02", "脊｜屋脊上的光", "01", "整幅，缓慢横移，由左至右数过八段"),
       ("N03", "砖｜刻线里的光尘", "02", "微距裁切左三分之一，粒子层加强"),
       ("N04", "木｜木纹电路", "03", "整幅，金箔高光压低 10%，电路走线浮现"),
       ("N05", "狮｜石狮的裂缝", "04", "裂缝局部 2.4 倍推近，裂缝内光呼吸"),
       ("N06", "鳌｜鳌鱼与宝珠", "05", "整幅，饱和度 +22%，为全片色彩峰值"),
       ("N07A", "长卷｜CBD 下的长卷", "07", "整幅，湿地面倒影加强"),
       ("N07B", "塔｜剥落，升向广州塔", "08", "整幅，粒子上升速度 × 1.4"),
       ("N07C", "两处｜缝里", "07 + 08", "左右分屏，中间一道竖缝（缝内为 01 的凿痕微距）"),
       ("N08", "脊｜空第九段", "01 局部", "第九段区域抠空，其余压暗至 8%"),
       ("N09", "九叔｜数字人", "原创合成", "01 的屋脊 + 瓦片／点云剪影，叠加式生成"),
       ("N11", "回光｜你的第九段", "AI 生成", "以 01 为底图 inpaint，见 P4")]
table(["节点", "场景", "素材", "处理方式"], [list(r) for r in MAP], [1.6, 4.6, 2.2, 7.8],
      font_size=8.4, align_center_cols=(0, 2))

h2("8.2　声音设计")
para("全片只有一层极薄的环境音乐，其余全是声音本身。原则是：配乐只负责“房间的空气”，不负责情绪。"
     "所以它没有旋律主题、没有鼓点、没有起伏——96 秒无缝循环，只在低频托住画面。", indent=0.74)
para("音乐会随叙事让路：有人开口，配乐在 120 毫秒内压到三成；说完半秒内回到原量；进入结局再压一次。"
     "听不见的配乐才是对的配乐。", indent=0.74)
table(["层", "内容", "处理"],
      [["配乐", "D 羽调式环境音乐，96 秒无缝循环", "程序化生成，见 8.3"],
       ["环境", "雨、滴水、屋脊上的风、电车、洒水车、卷闸门、粤语广播", "实景采集，单声道，不做立体声铺陈"],
       ["动作", "竹凿击青砖、金箔卷起、石面吸水、瓦片轻响", "近场录音，保留齿音与摩擦，不加混响"],
       ["人声", "九叔（砖石混响 RT60 ≈ 0.5 s）、阿光（气声 + 句尾瓦片摩擦）", "见 P5 参数表"],
       ["静默", "每次选择后强制 1.2—2.0 秒静音", "★ 全片最重要的“音效”"]],
      [1.6, 8.6, 6.0], font_size=8.6)

h2("8.3　配乐：程序化生成")
para("配乐由 _work/story/make_music.py 合成，不调用任何音乐模型。构成如下：", indent=0.74)
table(["层", "做法"],
      [["调式", "D 羽调式（D–F–G–A–C），全曲不出现导音，因此没有“解决感”"],
       ["持续低音", "D2 / A2 / D3 三组微失谐正弦（±0.13 Hz 拍频），23 秒一周期缓变"],
       ["拨弦", "加性合成：6 次谐波按 1/k 衰减、随次数加快衰减，模拟古琴散音；音高取自五声音阶"],
       ["石磬", "非谐分音（1 : 2.76 : 5.40 : 8.93）长衰减，全曲四次，落在 8／33.5／61／84 秒"],
       ["雨声", "白噪经两级低通（1.4 kHz / 2.6 kHz），37 秒一周期起伏"],
       ["混响", "与 1.7 秒合成脉冲响应做 FFT 卷积，干湿比 0.62 : 0.55"],
       ["循环", "末 4 秒与开头 4 秒交叉淡化，接缝处无电平跳变"]],
      [2.6, 13.6], font_size=8.6)
para("口径：这是“算法生成 / 程序化作曲”，不是神经音乐模型生成。报送的 AI 使用说明里必须这样写，"
     "否则与事实不符。若主办方要求必须由生成式模型产出，替换 bgm.mp3 即可，代码无需改动。",
     indent=0.74, size=9.6, color=GREY)

h2("8.4　时间轴")
para("全片是一条真实的夜线，观众能感觉到天在亮。这个时间轴同时是文本、是 UI、也是节奏表：",
     indent=0.74)
rows = [["00:12", "N01 门", "雨刚停", "夜黑"],
        ["02:38", "N02 脊", "第一访", "夜黑"],
        ["03:06", "N03 砖", "月亮转入西侧廊", "深蓝"],
        ["03:44", "N04 木", "厅内", "深蓝"],
        ["04:02", "N05 狮", "小雨复起", "深蓝"],
        ["04:20", "N06 鳌", "第二访", "靛青"],
        ["05:05", "N07 长卷／塔", "出祠堂，街上", "城市光污染"],
        ["05:41", "N08 脊", "第三访，凹槽积水", "天光初现"],
        ["05:49", "N09 九叔", "数字人出现", "青灰"],
        ["06:02", "N10 第九刀", "水下", "灰白"],
        ["06:37", "结局", "天亮", "白"]]
table(["钟点", "节点", "发生了什么", "画面基调"], rows, [2.0, 3.6, 7.2, 3.4], font_size=8.6,
      align_center_cols=(0,))


# ================================================================== 九
h1("九", "跨专业协作")
para("本作由广东培正学院「外院创设」团队 6 人完成：5 人来自外国语学院（英语、商务英语两个专业），"
     "1 人来自计算机科学与技术专业。六人分工等量，各承担约 1/6（16.7%），无主次之分：", indent=0.74)
table(["成员", "年级 / 专业", "核心贡献", "占比"], TEAM, [3.2, 5.2, 7.0, 1.8], font_size=8.6,
      align_center_cols=(0, 3))
para("占比按六人均分列出；实际投入仍在各自分工内浮动，此处只表示责任等量。",
     size=9.4, color=GREY, indent=0)
para("三个专业方向各自说一种语言：一边是“这句话对不对”，一边是“这个跑不跑得起来”。"
     "跨专业的价值不在于名册好看，而在于这两种语言必须互相翻译一次——翻不过去的，"
     "就是作品里最容易垮的地方。", indent=0.74)
bullet("剧本写“浮雕是减法的光”，技术侧必须把它变成可执行规则——“照亮即消耗、凹槽即位置”；"
       "反过来，状态机跑出来太像游戏，叙事侧要求把所有数值藏起来，只留底部一条十格的光量尺。")
bullet("语言侧去查《营造法式》与陈家祠的工艺名词，把“灰塑”“挂线砖雕”“黑漆贴金”核到对得上实物；"
       "技术侧负责把这些词变成场景参数与画面处理流程，而不是滤镜名字。")
bullet("配音是本项目最长的单点工作：37 段、105 秒。语言侧逐句校听，技术侧调语速与混音，"
       "来回四轮，才让一个虚构的 65 岁匠人听起来不像报幕员。")
para("剧本第七稿里有三处修改是技术侧提出的——比如“拿不到的东西灰显，不要隐藏”。"
     "理由是：观众得看见自己错过了什么，遗憾才成立。这句话最后被写进了第一幕的设计原则。", indent=0.74)


# ================================================================== 十
h1("十", "5 分钟展示视频脚本")
para("规格：1920×1080，MP4，≤5 分钟，≤1 GB。视频需清晰呈现作品创意、技术实现与最终效果。"
     "★ 第 0 秒起必须出现“AI 生成”显式标识并持续 ≥2 秒。", size=9.6, color=GREY, indent=0)
table(["时间码", "画面", "要点"], VIDEO, [2.4, 10.4, 3.4], font_size=8.6, align_center_cols=(0,))
para("剪法：全片不配音乐，只用作品原声；每次切换用一个 6 帧的黑场。"
     "最要紧的一段是 01:55—02:40 的分屏对比——那是唯一能在一屏之内证明“分支是真的”的段落，"
     "务必留够 45 秒。", indent=0.74, size=9.8, color=GREY)

# ================================================================== 十一
h1("十一", "报送清单与关键步骤截图")
h2("11.1　文件清单", before=4)
table(["文件 / 目录", "规格", "用途"],
      [["在线 demo（H5）", "可访问链接，桌面与移动端", "赛事“可运行的 demo 或在线访问链接”"],
       ["展示视频", "MP4 1920×1080，≤5 min，≤1 GB", "报送主件"],
       ["叙事脚本（本文件）", "A4，含图 1", "说明文档主体"],
       ["AI 使用过程档案.csv", "逐次记录：节点、提示词版本、模型、耗时、输出哈希", "过程档案"],
       ["配乐 bgm.mp3", "96 秒无缝循环，96 kbps / 44.1 kHz", "程序化生成，口径见 8.3"],
       ["关键步骤截图 10 张", "PNG 1920×1080", "见 11.2"],
       ["story_graph.json", "机器可读剧情图", "开发交接 / 技术展示"],
       ["台词语音（已生成）", "MP3，九叔 13 段 + 阿光 15 段 + 旁白 9 段，共 37 段 / 105 秒",
        "随作品提交，可现场播放"]],
      [4.6, 6.6, 5.0], font_size=8.6)

h2("11.2　关键步骤截图（10 张）")
table(["序", "截图内容", "对应要求"], SHOTS, [1.0, 11.6, 3.6], font_size=8.4,
      align_center_cols=(0,))

# ================================================================== 十二
h1("十二", "开发排期")
table(["周", "阶段", "交付", "里程碑"], SCHEDULE, [1.2, 2.8, 9.4, 2.8], font_size=8.6,
      align_center_cols=(0,))

doc.add_page_break()

# ================================================================== 附录 A
h1("附录 A", "九叔与阿光台词表（可直接配音）")
para("按出场顺序排列，含建议时长。九叔全部 13 句，阿光 15 句。配音时注意："
     "九叔的句子之间要留白，阿光的句子之间不要留白。", size=9.2, color=GREY, indent=0)

rows_a = []
for n in NODES:
    for who, line in n["dial"]:
        if who in ("九叔", "阿光"):
            rows_a.append([n["id"], who, line, "%.1f s" % max(1.6, len(line) * 0.19)])
table(["节点", "角色", "台词", "建议时长"], rows_a, [1.4, 1.6, 11.4, 2.0], font_size=8.2,
      align_center_cols=(0, 1, 3))
para("注：九叔的第 1—12 句按“声”值分段释放——声 < 40 只出第 1、2、13 句；40—59 出第 1—4、10—13 句；"
     "≥ 60 全出。这个规则本身就是台词的一部分：你听了多少，才配听到多少。",
     size=9.2, color=GREY, indent=0.74)


# ================================================================== 附录 B
h1("附录 B", "结局判定矩阵与文本变体")
para("四个结局各有三种文本变体，由终局时的“纹”值决定。以下为三段替换句——"
     "主段落不变，只有这三个位置随变体替换，因此配音只需录一遍主线，加八句变体。",
     size=9.4, color=GREY, indent=0)
table(["结局", "纹 ≤ −25（让形流动）", "纹 −25—+25（中立）", "纹 ≥ +25（守形）"],
      [["E1 守形者",
        "“你补得很准。准得有点像，你自己也知道。”",
        "“你用了三小时。第三个小时你在发呆。”",
        "“你补了一整夜。手很稳，稳得不像第一次。”"],
       ["E2 放光者",
        "“你甚至没有回头看。你怕一回头，它们就不走了。”",
        "“你站在原地看着它们走完。雨又下起来了，你没有撑伞。”",
        "“你走的时候把它们整理了一下。像出门前把桌上的东西摆正。”"],
       ["E3 第九段",
        "“你没有留下任何东西。地上连脚印都很快干了。”",
        "“你站了很久。久到保安来巡了两次，都没看见你。”",
        "“你把凿子收进包里，拉链拉好。这个动作你做了很多年。”"],
       ["E4 熄灯的人",
        "“你在黑暗里把口袋里的照片摸了出来。照片也是黑的。”",
        "“你没有找出口。你知道出口在哪，你只是不想走。”",
        "“你把竹凿放在脚边，摆得很正。这是你今晚最后一个动作。”"]],
      [2.6, 4.6, 4.6, 4.4], font_size=8.2)
table(["项", "规则"],
      [["变体切换", "仅替换上表对应的一行台词，其余段落、生成图像、回声文本不变"],
       ["回声叠加", "P1 生成的 60—90 字回声另行插入到 last 句之前，位置固定"],
       ["配音成本", "主线录 1 遍，变体另录 8 句，共 9 段音频"],
       ["未命中", "纹值落在区间边界时取中立变体，不报错"]],
      [2.2, 14.0], font_size=8.4)


# ================================================================== 附录 C
h1("附录 C", "变量增减全表（开发用）")
para("下表可直接映射为 JSON 配置。空值表示该选项不改变该变量。",
     size=9.4, color=GREY, indent=0)
rows_c = []
for n in NODES:
    for c in n["choices"]:
        m = c.get("mod") or {}
        if not m:
            continue
        rows_c.append([n["id"], c["k"], c["label"],
                       ("%+d" % m["lumen"]) if m.get("lumen") else "0",
                       ("%+d" % m["form"]) if m.get("form") else "0",
                       ("%+d" % m["voice"]) if m.get("voice") else "0",
                       c.get("trace", "")])
table(["节点", "", "动作", "光", "纹", "声", "凿痕"], rows_c, [1.4, 0.8, 6.4, 1.4, 1.4, 1.4, 3.6],
      font_size=8.0, align_center_cols=(0, 1, 3, 4, 5))
para("初始值：光 62 / 纹 0 / 声 12。上限：光 100、声 100；纹 限制在 −100—+100。"
     "所有增减在节点进入时结算，倒序不追溯。", size=9.2, color=GREY, indent=0.6)

# ================================================================== 尾
rule(before=18, after=10)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.LEFT
run(p, "凿去的地方，光才进得来。", SERIF, 13, True, INK)
p = doc.add_paragraph()
run(p, "可光进来了，凿去的东西就回不来了。", SERIF, 13, True, INK)
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(8)
run(p, "《凿光·第九次显影》　第六届粤港澳大湾区大学生艺术节　数智创新类", SANS, 8.5, False, GREY)

out = os.path.join(ROOT, "03_文档", "凿光·第九次显影_互动叙事脚本_外院创设黄萍萍.docx")
doc.save(out)
print("saved", out, os.path.getsize(out) // 1024, "KB")
