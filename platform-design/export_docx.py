# -*- coding: utf-8 -*-
"""把《需求文档-软件全生命周期管控平台.md》转成 docx。

复用 platform/backend/app/services/exporters.py 的 Markdown 渲染件
（微软雅黑 CJK / 表格 / 代码块 / 加粗 / 行内码），在此之上补齐需求
文档的排版诉求：A4 页面、页脚页码、每章另起一页、封面标题、目录
锚点链接清理。

用法：
    platform/backend/.venv/Scripts/python.exe platform-design/export_docx.py
"""
from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPORTERS = HERE.parent / "platform" / "backend" / "app" / "services" / "exporters.py"
SRC = HERE / "需求文档-软件全生命周期管控平台.md"
DST = HERE / "需求文档-软件全生命周期管控平台.docx"

# 按文件路径直接加载 exporters，避免连带 app 包初始化
# （必须先注册进 sys.modules，否则模块内 @dataclass 会解析失败）
spec = importlib.util.spec_from_file_location("exporters", EXPORTERS)
exporters = importlib.util.module_from_spec(spec)
sys.modules["exporters"] = exporters
spec.loader.exec_module(exporters)

from docx import Document  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Cm, Pt, RGBColor  # noqa: E402

TITLE = "软件全生命周期管控平台 需求规格说明书"


def add_page_number(paragraph) -> None:
    """页脚居中 PAGE 域（打开即显示，无需手工更新目录域）。"""
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    for el in (begin, instr, end):
        run._r.append(el)
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(0x80, 0x80, 0x80)


def main() -> None:
    md = SRC.read_text(encoding="utf-8")

    # —— 预处理 ——
    # 1) 目录里的内部锚点链接 [文字](#x) → 纯文字（Word 里锚点无效）
    md = re.sub(r"\[([^\]]+)\]\(#[^)]*\)", r"\1", md)
    # 2) 首个 H1 作为封面标题，从正文移除（避免与封面重复）
    lines = md.splitlines()
    for idx, line in enumerate(lines):
        if line.startswith("# "):
            lines[idx] = ""
            break
    md = "\n".join(lines)

    doc = Document()
    exporters._set_east_asian(doc)

    # A4 + 常规页边距 + 页脚页码
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2.5)
    sec.top_margin = sec.bottom_margin = Cm(2.54)
    add_page_number(sec.footer.paragraphs[0])

    # 封面：标题 + 版本副题（文档内的元信息表会紧随其后）
    cover = doc.add_heading(TITLE, 0)
    cover.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = sub.add_run("v1.0 ｜ 2026-11-10 ｜ 逆向工程版")
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    first_h1_done = False
    for block in exporters.parse_markdown(md):
        kind = block.kind
        if kind == "heading":
            level = min(block.level, 4)
            para = doc.add_heading(block.text, level)
            if block.level == 1:
                if first_h1_done:
                    para.paragraph_format.page_break_before = True
                first_h1_done = True
        elif kind == "para":
            exporters._add_runs(doc.add_paragraph(), block.text)
        elif kind == "list":
            style = "List Number" if block.ordered else "List Bullet"
            for item in block.items or []:
                exporters._add_runs(doc.add_paragraph(style=style), item)
        elif kind == "quote":
            para = doc.add_paragraph()
            exporters._add_runs(para, block.text.replace("\n", " "))
            for r in para.runs:
                r.italic = True
                r.font.color.rgb = RGBColor(0x59, 0x59, 0x59)
        elif kind == "code":
            para = doc.add_paragraph()
            r = para.add_run(block.text)
            r.font.name = "Consolas"
            r.font.size = Pt(9)
        elif kind == "table":
            table = doc.add_table(rows=1, cols=len(block.header or []))
            table.style = "Table Grid"
            for col, text in enumerate(block.header or []):
                cell = table.rows[0].cells[col]
                r = cell.paragraphs[0].add_run(exporters._inline_plain(text))
                r.bold = True
                r.font.size = Pt(9)
            for row in block.rows or []:
                cells = table.add_row().cells
                for col, text in enumerate(row[: len(cells)]):
                    r = cells[col].paragraphs[0].add_run(
                        exporters._inline_plain(text)
                    )
                    r.font.size = Pt(9)
        elif kind == "hr":
            continue  # 章节已分页，水平线冗余

    doc.core_properties.title = TITLE
    doc.core_properties.author = "软件造价平台项目组"
    doc.save(DST)

    # 回读自检：段落数 / 表格数 / 文件大小
    check = Document(str(DST))
    print(
        f"OK -> {DST.name}: "
        f"{len(check.paragraphs)} paragraphs, {len(check.tables)} tables, "
        f"{DST.stat().st_size / 1024:.0f} KB"
    )


if __name__ == "__main__":
    sys.exit(main())
