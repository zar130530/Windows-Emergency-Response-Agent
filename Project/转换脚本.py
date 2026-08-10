#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
智能体功能手册 Markdown → Word 文档转换脚本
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
    """将 Markdown 文件转换为 Word 文档"""
    # 读取 Markdown
    with open(md_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    doc = Document()

    # ========== 全局样式设置 ==========
    style = doc.styles['Normal']
    font = style.font
    font.name = '微软雅黑'
    font.size = Pt(10.5)
    style.element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    style.paragraph_format.line_spacing = 1.5
    style.paragraph_format.space_after = Pt(4)

    # ========== 封面 ==========
    for _ in range(6):
        doc.add_paragraph('')

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run('Windows 应急响应等级智能体')
    run.font.size = Pt(28)
    run.font.bold = True
    run.font.color.rgb = RGBColor(0x1A, 0x47, 0x8A)

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run('实训系统功能手册')
    run.font.size = Pt(22)
    run.font.bold = True
    run.font.color.rgb = RGBColor(0x2E, 0x75, 0xB6)

    doc.add_paragraph('')

    info = doc.add_paragraph()
    info.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = info.add_run('文档版本：v1.0  |  最后更新：2026-07-17')
    run.font.size = Pt(12)
    run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    doc.add_page_break()

    # ========== 目录页 ==========
    toc_title = doc.add_heading('目录', level=1)
    toc_items = [
        '1. 系统概述',
        '2. 快速启动',
        '3. 角色体系',
        '4. 三级响应模式详解',
        '5. 四大功能模块',
        '6. 命令参考手册',
        '7. 知识点体系',
        '8. 报告体系',
        '9. 评分标准',
        '10. 项目结构',
        '11. 常见问题',
    ]
    for item in toc_items:
        p = doc.add_paragraph(item)
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.left_indent = Cm(1)

    doc.add_page_break()

    # ========== 正文解析 ==========
    i = 0
    in_code_block = False
    code_buffer = []
    in_table = False
    table_buffer = []

    while i < len(lines):
        line = lines[i]
        stripped = line.rstrip()

        # 代码块处理
        if stripped.startswith('```'):
            if in_code_block:
                # 结束代码块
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

        # 表格处理
        if '|' in stripped and stripped.strip().startswith('|'):
            table_buffer.append(stripped)
            i += 1
            # 检查下一行是否还是表格
            while i < len(lines) and '|' in lines[i] and lines[i].strip().startswith('|'):
                table_buffer.append(lines[i].rstrip())
                i += 1
            _add_table(doc, table_buffer)
            table_buffer = []
            continue

        # 标题处理
        if stripped.startswith('# ') or stripped.startswith('## ') or stripped.startswith('### '):
            _add_heading(doc, stripped)
            i += 1
            continue

        # 分隔线
        if stripped.startswith('---') or stripped.startswith('==='):
            _add_divider(doc)
            i += 1
            continue

        # 列表项
        if stripped.startswith('- ') or stripped.startswith('* '):
            text = re.sub(r'^[-*]\s+', '', stripped)
            text = _format_inline(text)
            p = doc.add_paragraph(text, style='List Bullet')
            p.paragraph_format.line_spacing = 1.3
            i += 1
            continue

        # 数字列表
        if re.match(r'^\d+[\.\、]\s', stripped):
            text = re.sub(r'^\d+[\.\、]\s+', '', stripped)
            text = _format_inline(text)
            p = doc.add_paragraph(text, style='List Number')
            p.paragraph_format.line_spacing = 1.3
            i += 1
            continue

        # 引用块
        if stripped.startswith('> '):
            text = re.sub(r'^>\s*', '', stripped)
            if text.startswith('**') and '**' in text[2:]:
                # NPC 对话格式
                text = _format_inline(text)
                p = doc.add_paragraph(text)
                p.paragraph_format.left_indent = Cm(1)
                # 给引用块加灰色背景
                shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F0F0F0"/>')
                p.paragraph_format.element.get_or_add_pPr().append(shading)
            else:
                text = _format_inline(text)
                p = doc.add_paragraph(text)
                p.paragraph_format.left_indent = Cm(1)
            i += 1
            continue

        # 普通段落
        if stripped:
            text = _format_inline(stripped)
            doc.add_paragraph(text)
        else:
            # 空行
            pass

        i += 1

    # 保存
    doc.save(docx_path)
    print(f'✅ Word 文档已生成: {docx_path}')


def _format_inline(text):
    """处理行内格式：加粗、代码、颜色"""
    # 加粗 **text**
    text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
    # 代码 `text`
    text = re.sub(r'`(.+?)`', r'\1', text)
    return text


def _add_heading(doc, line):
    """添加标题"""
    level = line.count('#', 0, line.index(' '))
    text = line.strip('#').strip()
    text = _format_inline(text)

    if level == 1:
        h = doc.add_heading(text, level=1)
    elif level == 2:
        h = doc.add_heading(text, level=2)
    else:
        h = doc.add_heading(text, level=3)


def _add_code_block(doc, lines):
    """添加代码块（用缩进段落模拟）"""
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
        # 灰色背景
        shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F5F5F5"/>')
        p.paragraph_format.element.get_or_add_pPr().append(shading)


def _add_table(doc, lines):
    """添加表格"""
    if len(lines) < 2:
        return

    # 跳过表头分隔行（包含 :--- 的）
    header_line = lines[0]
    data_lines = [l for l in lines[1:] if '---' not in l]

    # 解析表头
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

    # 创建表格
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # 表头
    for j, h in enumerate(headers):
        cell = table.rows[0].cells[j]
        cell.text = _format_inline(h)
        for paragraph in cell.paragraphs:
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in paragraph.runs:
                run.font.bold = True
                run.font.size = Pt(10)
        # 表头背景色
        shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="2E75B6"/>')
        cell._tc.get_or_add_tcPr().append(shading)
        # 表头文字白色
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    # 数据行
    for i, row in enumerate(rows):
        for j, cell_text in enumerate(row):
            if j < len(headers):
                cell = table.rows[i + 1].cells[j]
                cell.text = _format_inline(cell_text)
                for paragraph in cell.paragraphs:
                    for run in paragraph.runs:
                        run.font.size = Pt(9.5)
                # 交替行背景
                if i % 2 == 0:
                    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F2F7FB"/>')
                    cell._tc.get_or_add_tcPr().append(shading)

    doc.add_paragraph('')  # 表后空行


def _add_divider(doc):
    """添加分隔线"""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    # 添加底部边框作为分隔线
    pPr = p._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        '  <w:bottom w:val="single" w:sz="6" w:space="1" w:color="CCCCCC"/>'
        '</w:pBdr>'
    )
    pPr.append(pBdr)


if __name__ == '__main__':
    md_path = 'e:\\学习资料\\2026实训\\1\\文档\\智能体功能手册.md'
    docx_path = 'e:\\学习资料\\2026实训\\1\\文档\\智能体功能手册.docx'
    md_to_docx(md_path, docx_path)