# -*- coding: utf-8 -*-
"""
生成实验B 实验报告 docx
读取 output/summary.json 与四张图，产出 docs/实验报告.docx
"""
import os
import json
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "output")
DOCS = os.path.join(BASE, "docs")
IMG_WIDTH = Cm(15.5)
CN_FONT = "宋体"
EN_FONT = "Times New Roman"


def set_run(run, size=10.5, bold=False, color=None):
    run.font.name = EN_FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.element.rPr.rFonts.set(qn("w:eastAsia"), CN_FONT)
    if color:
        run.font.color.rgb = RGBColor(*color)


def h(doc, text, level=1):
    p = doc.add_heading(level=level)
    r = p.add_run(text)
    set_run(r, size={1: 16, 2: 14, 3: 12}.get(level, 12), bold=True,
            color=(0x1F, 0x3A, 0x5F))
    return p


def para(doc, text, size=10.5, bold=False, align=None, space_after=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    if align:
        p.alignment = align
    r = p.add_run(text)
    set_run(r, size=size, bold=bold)
    return p


def table(doc, headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = t.rows[0].cells
    for i, htext in enumerate(headers):
        hdr[i].text = ""
        r = hdr[i].paragraphs[0].add_run(htext)
        set_run(r, size=9.5, bold=True)
        hdr[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            r = cells[i].paragraphs[0].add_run(str(val))
            set_run(r, size=9)
    if widths:
        for i, w in enumerate(widths):
            for row in t.rows:
                row.cells[i].width = w
    return t


def add_image(doc, path, caption, width=IMG_WIDTH):
    if os.path.exists(path):
        doc.add_picture(path, width=width)
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        cp = doc.add_paragraph()
        cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = cp.add_run(caption)
        set_run(r, size=9, bold=False, color=(0x60, 0x60, 0x60))
    else:
        para(doc, f"[缺少图片：{path}]", size=9)


def main():
    os.makedirs(DOCS, exist_ok=True)
    with open(os.path.join(OUT, "summary.json"), "r", encoding="utf-8") as f:
        res = json.load(f)

    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Cm(2.54)
        sec.bottom_margin = Cm(2.54)
        sec.left_margin = Cm(2.6)
        sec.right_margin = Cm(2.6)

    tp = doc.add_paragraph()
    tp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = tp.add_run("实验报告：用词云读懂“十五五”规划建议")
    set_run(r, size=18, bold=True)
    para(doc, "课程：Python 程序设计实验\t\t姓名：张娜丹\t\t日期：2026-12-10",
         size=10, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)

    h(doc, "一、实验目的", 1)
    for i, t in enumerate([
        "掌握从网页/文件中清洗文本（去 HTML 标签、实体、空白）的方法。",
        "掌握 jieba 中文分词与自定义停用词过滤，理解停用词对结果的影响。",
        "学会用 wordcloud 生成词云，并掌握蒙版（mask）的用法，做出不同形状的词云。",
        "学会统计高频词并用柱状图呈现，用可视化方式「读懂」一份政策文本的关注重点。",
    ], 1):
        para(doc, f"{i}. {t}")

    h(doc, "二、实验环境", 1)
    table(doc, ["项目", "配置"], [
        ["操作系统", "Windows"],
        ["Python 版本", "3.13"],
        ["核心依赖", "jieba、wordcloud、matplotlib、numpy、Pillow"],
        ["中文字体", "微软雅黑 / 微软雅黑 Bold"],
        ["语料来源", "课程自造的模拟规划建议文本（非官方原文）"],
    ], widths=[Cm(4), Cm(11)])

    h(doc, "三、需求分析与设计", 1)
    para(doc, "题目要求：取一份规划建议全文，清洗 HTML、用 jieba 分词、按自定义停用词过滤，"
              "再交给 wordcloud 生成词云；除矩形图外，还要做圆形蒙版和「十五五」文字蒙版两种形状，"
              "并统计出前 18 个高频词画成柱状图。")
    para(doc, "设计上分为「清洗 → 分词 → 词频 → 可视化」四步。关键点有两处：一是停用词要分两层——"
              "通用停用词（的/了/是）加上规划文本的领域套话（坚持/加快/推进），否则套话会霸占词云；"
              "二是蒙版（mask）的约定：wordcloud 只在掩膜值为 0（黑）的区域填词，所以圆形蒙版要在圆外涂黑，"
              "文字蒙版要白底黑字，词才会只填进「十五五」的笔画里。")

    h(doc, "四、数据处理", 1)
    para(doc, f"原始语料 {res['原始字符']} 字符，清洗 HTML 后 {res['清洗后字符']} 字符，"
              f"分词后得到 {res['总词数']} 个有效词、{res['不同词数']} 个不同词。"
              "清洗去除了 <p> 标签、HTML 实体和多余空白；分词后过滤了单字、通用停用词与规划领域套话。")
    para(doc, "分词后高频词统计如下（前 18）：", bold=True)
    rows = [[i, x["词"], x["次数"]] for i, x in enumerate(res["Top18"], 1)]
    table(doc, ["排名", "词", "次数"], rows, widths=[Cm(3), Cm(6), Cm(4)])

    h(doc, "五、任务完成情况", 1)
    table(doc, ["任务", "完成情况"], [
        ["清洗 HTML / 实体 / 空白", "✅ 已实现"],
        ["jieba 分词 + 自定义停用词", "✅ 已实现（通用 + 领域两层）"],
        ["矩形词云", "✅ 已生成"],
        ["圆形蒙版词云", "✅ 已生成"],
        ["「十五五」文字蒙版词云", "✅ 已生成"],
        ["前 18 高频词柱状图", "✅ 已生成"],
    ], widths=[Cm(8), Cm(7)])

    h(doc, "六、成果展示", 1)
    para(doc, "（1）矩形词云——基础款，字号大小反映词频高低：", bold=True)
    add_image(doc, os.path.join(OUT, "wordcloud_rect.png"), "图1  矩形词云")

    para(doc, "（2）圆形蒙版词云——所有词被约束在圆形区域内：", bold=True)
    add_image(doc, os.path.join(OUT, "wordcloud_circle.png"), "图2  圆形蒙版词云", width=Cm(12))

    para(doc, "（3）「十五五」文字蒙版词云——每个词只填充在三个字的笔画内部：", bold=True)
    add_image(doc, os.path.join(OUT, "wordcloud_text155.png"), "图3  “十五五”文字蒙版词云")

    para(doc, "（4）前 18 个高频词柱状图——更精确地比较各词出现次数：", bold=True)
    add_image(doc, os.path.join(OUT, "top18_bar.png"), "图4  前18高频词柱状图")

    h(doc, "七、问题与解决方法", 1)
    table(doc, ["问题", "原因", "解决方法"], [
        ["中文显示成方框", "wordcloud 默认字体不含中文", "指定 font_path = msyh.ttc"],
        ["HTML 标签被当成分词", "语料带 <p> 等标签", "正则去标签与 &nbsp; 实体"],
        ["词云全是「坚持/加快/推进」", "政策文本套话频率过高", "加入规划领域停用词二次过滤"],
        ["圆形蒙版填满整个图", "mask 黑白含义弄反", "圆外涂黑(0)、圆内留白，只在 0 区域填词"],
        ["文字蒙版没有字形", "文字方向/尺寸与画布不匹配", "按 textbbox 计算居中，白底黑字 420 号字"],
        ["柱状图中文乱码", "matplotlib 默认字体不支持中文", "rcParams 设 Microsoft YaHei，关掉负号乱码"],
    ], widths=[Cm(4.5), Cm(5), Cm(6.5)])

    h(doc, "八、实验总结", 1)
    para(doc, "本实验把一份规划建议文本变成了四张直观的图：词云让人一眼看出文本在强调什么，"
              "柱状图则给出精确的次数排序。过程中最有收获的是理解了「停用词决定词云质量」——"
              "如果不把「坚持、加快、推进」这类政策套话滤掉，词云就会被它们占满，看不到真正的内容。"
              "另外，蒙版的黑白约定是踩过坑才真正搞懂的：mask 值为 0 的区域才会填词。"
              "通过本实验，我掌握了文本清洗、分词与可视化的完整链路，也体会到可视化对快速理解长文本的价值。")

    out_path = os.path.join(DOCS, "实验报告.docx")
    doc.save(out_path)
    print(f"[完成] 报告已生成：{out_path}")


if __name__ == "__main__":
    main()
