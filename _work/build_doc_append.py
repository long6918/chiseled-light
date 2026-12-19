# -*- coding: utf-8 -*-
"""Append gallery + appendices, then save the document."""
import sys, os, glob, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
exec(open("_work/build_doc.py", encoding="utf-8").read())

# ------------------------------------------------------------------ gallery
doc.add_page_break()
h1("图", "作品图版")
para("以下为八幅作品的成片（展览版）。每幅均为 1920×1080，可单独展陈，亦可横向拼接为长卷。", size=10, indent=0.74)

plates = sorted(glob.glob("01_作品/[0-9][0-9]_*.jpg"))
meta = json.load(open("_work/gen_meta.json", encoding="utf-8")) if os.path.exists("_work/gen_meta.json") else {}
by_no = {v.get("no"): v for v in meta.values()}

for i, p in enumerate(plates):
    if i and i % 2 == 0:
        doc.add_page_break()
    doc.add_picture(p, width=Cm(15.2))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap = doc.add_paragraph()
    cap.paragraph_format.space_before = Pt(6)
    cap.paragraph_format.space_after = Pt(0)
    cap.alignment = WD_ALIGN_PARAGRAPH.LEFT
    name = os.path.splitext(os.path.basename(p))[0]
    no = name.split("_")[0]
    title = name.split("_", 1)[1]
    run(cap, "NO.%s　" % no, SANS, 9, True, ACC)
    run(cap, title, SERIF, 11, True, INK)
    m = by_no.get(int(no))
    if m:
        p2 = doc.add_paragraph()
        p2.paragraph_format.space_after = Pt(0)
        run(p2, "%s　|　%s" % (m.get("material", ""), m.get("sub", "")), SANS, 8.5, False, GREY)

# ------------------------------------------------------------------ appendix A
doc.add_page_break()
h1("附录 A", "Prompt 全文与参数")
para("以下为实际使用的生成指令（英文原文），中文为对照释义。统一参数：模型 sana，尺寸 1024×576，seed 见档案，负向约束以“dark background / no text”等正向词替代。", size=9.5, indent=0.0)

cn = {
 1: "广州祠堂屋脊的彩色釉陶脊饰：一条龙鱼与宝珠、两个戏曲人物，釉面残缺，朱红、翠绿与金，灰泥风化；深色背景，左侧暖烛光、右侧品红霓虹轮廓光，近景，超高细节。",
 2: "广州祠堂墙面的青砖浮雕：孔雀与梅花，凿痕深峻，砖面青灰做旧；单侧掠射光，深色背景，微距摄影，超高细节。",
 3: "金漆与黑漆木雕：高浮雕的粤剧武将，金箔剥落，深色木地；深阴影，暖琥珀侧光，深色背景，微距摄影，超高细节。",
 4: "风化的花岗岩石狮头部：鬃毛卷曲处生苔，凿痕清晰，裂纹深重；冷蓝轮廓光，夜间，深色背景，超精细石材纹理，电影感。",
 5: "两条彩色陶瓷鳌鱼夹护金色宝珠：岭南屋脊灰塑，朱红、靛蓝、翠绿与金箔，灰泥开裂；深阴影，超高细节，电影感。",
 6: "雕花花岗岩门框：门楣浮雕蝙蝠与牡丹，前景是暗巷；门洞内透出发光的未来城市天际线与一座高塔，青绿与品红光，雾气，超高细节，电影感。",
 7: "横向的红色砂岩浮雕长卷：江河与龙舟，嵌在临街墙面；夜晚湿地面反射霓虹，玻璃幕墙高楼在上方升起，电影感，超高细节。",
 8: "一面中国浮雕墙正在溶解：数以千计的光粒子向上飘升，流向远处一座细长的电视塔；墙面一半已是素灰泥，光迹、雾气，电影感，超高细节。",
}
for s in scenes:
    h2("NO.%02d　%s" % (s["no"], s["title"]), 10.5)
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(2)
    run(p, s["prompt"], "Consolas", 8.6, False, RGBColor(0x22, 0x33, 0x3a))
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(2)
    run(p, "中文对照：", SANS, 8.6, True, GREY)
    run(p, cn.get(s["no"], ""), SANS, 8.6, False, GREY)
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(8)
    m = by_no.get(s["no"], {})
    run(p, "参数：model=%s　size=%s　seed=%s　sha256=%s" % (m.get("model", "sana"), m.get("size", "1024x576"),
        m.get("seed", "-"), m.get("sha256", "-")), "Consolas", 7.8, False, RGBColor(0x77, 0x77, 0x77))

# ------------------------------------------------------------------ appendix B
h1("附录 B", "关键步骤截图清单")
rows = [["S1", "AI 底图（1024×576 原始输出）", "展示生成结果与“未加工”状态"],
        ["S2", "裁切校正与去水印", "16:9 构图修正，镜像修补生成服务角标"],
        ["S3", "刻线点云中间图", "梯度阈值、种子点、加性发光合成过程"],
        ["S4", "分离色调与颗粒", "暗部偏青、亮部偏暖、3.6σ 颗粒"],
        ["S5", "版式与标识植入", "标签系统与 34 px “AI生成”标识"]]
table(["编号", "截图内容", "说明"], rows, [1.8, 7.4, 7.2], font_size=9.0)

# ------------------------------------------------------------------ appendix C
h1("附录 C", "参考与延伸")
refs = [
 "陈氏书院（陈家祠）建筑装饰：“三雕两塑一铸一画”之砖雕、灰塑、木雕、石雕形制与题材。",
 "广东民间工艺博物馆（陈家祠）官方展陈资料：石湾陶塑瓦脊、灰塑工艺说明。",
 "岭南传统建筑灰塑工艺：灰批、纸筋灰、矿物颜料与金箔贴饰的做法。",
 "第六届粤港澳大湾区大学生艺术节·数智创新类相关要求（附件 4）：类别、原创与 AI 标识规范、报送格式。",
 "参考站点：广东省教育厅通知、广州大学/岭南师范等高校转发通知、维基百科“陈家祠”条目、视觉中国与中新社图库（仅作形制参考，未入画）。",
]
for r in refs:
    bullet(r, size=9.2)

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(18)
run(p, "说明：本文件为创作方案与作品说明；《参考图》文件夹中的图片仅用于研究比对，版权归原作者所有，不进入作品、不对外发布。", SANS, 8.6, False, GREY)

os.makedirs("03_文档", exist_ok=True)
out = "03_文档/凿光_广州浮雕AI视觉系列_创作方案.docx"
doc.save(out)
print("saved", out)
