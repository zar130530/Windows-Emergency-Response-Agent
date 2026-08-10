#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
安全审计报告 Markdown → Word 文档转换脚本
"""
import sys, io, re, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml


def md_to_docx(md_path, docx_path):
    with open(md_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    doc = Document()

    # 全局样式
    style = doc.styles['Normal']
    font = style.font
    font.name = '微软雅黑'
    font.size = Pt(10.5)
    style.element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    style.paragraph_format.line_spacing = 1.5
    style.paragraph_format.space_after = Pt(4)

    # 封面
    for _ in range(5):
        doc.add_paragraph('')
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run('智能体源代码安全审计报告')
    run.font.size = Pt(26)
    run.font.bold = True
    run.font.color.rgb = RGBColor(0xC0, 0x39, 0x2B)

    doc.add_paragraph('')
    info = doc.add_paragraph()
    info.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = info.add_run('审计日期：2026-07-17  |  审计等级：内部安全审计  |  综合评分：92/100')
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    doc.add_page_break()

    # 正文解析
    i = 0
    in_code_block = False
    code_buffer = []
    in_table = False
    table_buffer = []

    while i < len(lines):
        line = lines[i]
        stripped = line.rstrip()

        if stripped.startswith('```'):
            if in_code_block:
                _add_code_block(doc, code_buffer)
                code_buffer = []
                in_code_block = False
            else:
                in_code_block = True
                code_buffer = []
            i += 1
            continue

        if in_code_block:
            code_buffer.append(stripped)
            i += 1
            continue

        if '|' in stripped and stripped.strip().startswith('|'):
            table_buffer.append(stripped)
            i += 1
            while i < len(lines) and '|' in lines[i] and lines[i].strip().startswith('|'):
                table_buffer.append(lines[i].rstrip())
                i += 1
            _add_table(doc, table_buffer)
            table_buffer = []
            continue

        if stripped.startswith('# ') or stripped.startswith('## ') or stripped.startswith('### '):
            _add_heading(doc, stripped)
            i += 1
            continue

        if stripped.startswith('---') or stripped.startswith('==='):
            _add_divider(doc)
            i += 1
            continue

        if stripped.startswith('- ') or stripped.startswith('* '):
            text = re.sub(r'^[-*]\s+', '', stripped)
            text = _format_inline(text)
            p = doc.add_paragraph(text, style='List Bullet')
            p.paragraph_format.line_spacing = 1.3
            i += 1
            continue

        if re.match(r'^\d+[\.\、]\s', stripped):
            text = re.sub(r'^\d+[\.\、]\s+', '', stripped)
            text = _format_inline(text)
            p = doc.add_paragraph(text, style='List Number')
            p.paragraph_format.line_spacing = 1.3
            i += 1
            continue

        if stripped.startswith('> '):
            text = re.sub(r'^>\s*', '', stripped)
            text = _format_inline(text)
            p = doc.add_paragraph(text)
            p.paragraph_format.left_indent = Cm(1)
            i += 1
            continue

        if stripped:
            text = _format_inline(stripped)

            # 检测风险等级标记行
            risk_levels = {
                '🔴': ('严重', RGBColor(0xC0, 0x39, 0x2B)),
                '🟠': ('高危', RGBColor(0xE6, 0x7E, 0x22)),
                '🟡': ('中危', RGBColor(0xF3, 0x9C, 0x12)),
                '🔵': ('低危', RGBColor(0x29, 0x80, 0xB9)),
                '⚪': ('信息', RGBColor(0x7F, 0x8C, 0x8D)),
            }
            for emoji, (label, color) in risk_levels.items():
                if emoji in text:
                    p = doc.add_paragraph()
                    run = p.add_run(f'[{label}] ')
                    run.font.bold = True
                    run.font.color.rgb = color
                    run.font.size = Pt(10)
                    run2 = p.add_run(text.replace(emoji, '').strip())
                    run2.font.size = Pt(10)
                    break
            else:
                doc.add_paragraph(text)
        else:
            pass

        i += 1

    doc.save(docx_path)
    print(f'✅ Word 文档已生成: {docx_path}')


def _format_inline(text):
    text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
    text = re.sub(r'`(.+?)`', r'\1', text)
    return text


def _add_heading(doc, line):
    level = line.count('#', 0, line.index(' '))
    text = line.strip('#').strip()
    text = _format_inline(text)
    doc.add_heading(text, level=min(level, 3))


def _add_code_block(doc, lines):
    for code_line in lines:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(1.5)
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.line_spacing = 1.0
        run = p.add_run(code_line)
        run.font.name = 'Consolas'
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
        shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F5F5F5"/>')
        p.paragraph_format.element.get_or_add_pPr().append(shading)


def _add_table(doc, lines):
    if len(lines) < 2:
        return
    header_line = lines[0]
    data_lines = [l for l in lines[1:] if '---' not in l]
    headers = [h.strip() for h in header_line.strip().strip('|').split('|')]
    headers = [h for h in headers if h]
    if not headers:
        return
    rows = []
    for line in data_lines:
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        cells = [c for c in cells if c]
        if cells:
            rows.append(cells)
    if not rows:
        return
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(headers):
        cell = table.rows[0].cells[j]
        cell.text = _format_inline(h)
        for paragraph in cell.paragraphs:
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in paragraph.runs:
                run.font.bold = True
                run.font.size = Pt(10)
        shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="C0392B"/>')
        cell._tc.get_or_add_tcPr().append(shading)
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for i, row in enumerate(rows):
        for j, cell_text in enumerate(row):
            if j < len(headers):
                cell = table.rows[i + 1].cells[j]
                cell.text = _format_inline(cell_text)
                for paragraph in cell.paragraphs:
                    for run in paragraph.runs:
                        run.font.size = Pt(9.5)
                if i % 2 == 0:
                    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="FDEDEC"/>')
                    cell._tc.get_or_add_tcPr().append(shading)
    doc.add_paragraph('')


def _add_divider(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    pPr = p._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        '  <w:bottom w:val="single" w:sz="6" w:space="1" w:color="CCCCCC"/>'
        '</w:pBdr>'
    )
    pPr.append(pBdr)


if __name__ == '__main__':
    md_path = 'e:\\学习资料\\2026实训\\1\\文档\\智能体源代码安全审计报告.md'
    docx_path = 'e:\\学习资料\\2026实训\\1\\文档\\智能体源代码安全审计报告.docx'
    md_to_docx(md_path, docx_path)