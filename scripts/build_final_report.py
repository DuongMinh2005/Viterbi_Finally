#!/usr/bin/env python3
"""
Build the complete Final Technical Report (.docx) for viterbi_project/
Simple, clean black-and-white academic format covering:
  - Section 1: Headings kept as placeholders (Theory overview)
  - Section 2: Design overview (state table, trellis, block diagram, I/O)
  - Section 3: Architecture (6 distinct blocks >= 5 required, instance table)
  - Section 4: Detailed block diagram (all 6 blocks: u_ctrl, u_pmu, u_bmu, u_acs, u_min, u_tb)
  - Section 5: Optimization & Real Before/After Comparison (Yosys 0.33 + Icarus + Verilator)
  - Section 6: Top-level Layout Floorplan (6 blocks >= 5) & Verification Summary
  - Section 7: Project Directory Structure (exact match to course screenshot)
"""
from pathlib import Path
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

BASE_DIR = Path(__file__).resolve().parent.parent
FIG_DIR = BASE_DIR / "docs" / "figures"
OUT_DOCX = BASE_DIR / "docs" / "Bao_Cao_Cuoi_Cung_Viterbi_Decoder.docx"

FONT_TEXT = "Times New Roman"
FONT_MONO = "DejaVu Sans Mono"
BLACK = RGBColor(0x00, 0x00, 0x00)
GRAY_DARK = RGBColor(0x33, 0x33, 0x33)


def set_run_font(run, font_name=FONT_TEXT, size_pt=10.5, bold=False, italic=False, color=BLACK):
    run.font.name = font_name
    run._element.rPr.rFonts.set(qn("w:ascii"), font_name)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), font_name)
    run._element.rPr.rFonts.set(qn("w:cs"), font_name)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font_name)
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = color


def set_cell_shading(cell, fill_hex="E6E6E6"):
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))


def set_cell_margins(cell, top=48, bottom=48, left=80, right=80):
    tcMar = OxmlElement("w:tcMar")
    for m, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    cell._tc.get_or_add_tcPr().append(tcMar)


def set_table_borders(table, color="000000", sz="4"):
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="666666"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="666666"/>'
        f'</w:tblBorders>'
    )
    table._tbl.tblPr.append(borders)


def prevent_row_split(row):
    row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))


def repeat_header_row(row):
    row._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))


def add_p(doc, text="", space_before=0, space_after=4.5, line_spacing=1.14,
          align=WD_ALIGN_PARAGRAPH.JUSTIFY, bold=False, italic=False, size_pt=10.5, keep_with_next=False):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = line_spacing
    pf.keep_with_next = keep_with_next
    if text:
        set_run_font(p.add_run(text), size_pt=size_pt, bold=bold, italic=italic)
    return p


def add_bullet(doc, lead_bold, body_text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.left_indent = Cm(0.65)
    pf.first_line_indent = Cm(-0.32)
    pf.space_before = Pt(0)
    pf.space_after = Pt(2.5)
    pf.line_spacing = 1.13
    set_run_font(p.add_run("– "), size_pt=10.5)
    if lead_bold:
        set_run_font(p.add_run(lead_bold), size_pt=10.5, bold=True)
    if body_text:
        set_run_font(p.add_run(body_text), size_pt=10.5)
    return p


def add_h(doc, text, level=1, space_before=None):
    p = doc.add_heading(text, level=level)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.keep_with_next = True
    if level == 1:
        pf.space_before = Pt(space_before if space_before is not None else 12)
        pf.space_after = Pt(5)
        sz = 13.5
    elif level == 2:
        pf.space_before = Pt(space_before if space_before is not None else 8.5)
        pf.space_after = Pt(3.5)
        sz = 11.5
    else:
        pf.space_before = Pt(space_before if space_before is not None else 6)
        pf.space_after = Pt(2.5)
        sz = 10.5
    for r in p.runs:
        set_run_font(r, size_pt=sz, bold=True, color=BLACK)
    return p


def add_table(doc, headers, rows, widths_cm, alignments=None, font_size=9.0, caption=None):
    if caption:
        add_p(doc, caption, space_before=5, space_after=2.5, align=WD_ALIGN_PARAGRAPH.CENTER,
              bold=True, size_pt=9.5, keep_with_next=True)
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)
    for i, w in enumerate(widths_cm):
        table._tbl.tblGrid.gridCol_lst[i].set(qn("w:w"), str(int(w * 567)))

    hdr = table.rows[0]
    repeat_header_row(hdr)
    prevent_row_split(hdr)
    for i, h in enumerate(headers):
        c = hdr.cells[i]
        c.width = Cm(widths_cm[i])
        tcW = OxmlElement("w:tcW")
        tcW.set(qn("w:w"), str(int(widths_cm[i] * 567)))
        tcW.set(qn("w:type"), "dxa")
        c._tc.get_or_add_tcPr().append(tcW)
        set_cell_shading(c, "E6E6E6")
        set_cell_margins(c, top=55, bottom=55, left=75, right=75)
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.05
        set_run_font(p.add_run(h), size_pt=font_size, bold=True)

    for r_i, rdata in enumerate(rows):
        row = table.rows[r_i + 1]
        prevent_row_split(row)
        for c_i, val in enumerate(rdata):
            c = row.cells[c_i]
            c.width = Cm(widths_cm[c_i])
            tcW = OxmlElement("w:tcW")
            tcW.set(qn("w:w"), str(int(widths_cm[c_i] * 567)))
            tcW.set(qn("w:type"), "dxa")
            c._tc.get_or_add_tcPr().append(tcW)
            set_cell_margins(c, top=42, bottom=42, left=75, right=75)
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = c.paragraphs[0]
            p.alignment = alignments[c_i] if (alignments and alignments[c_i]) else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.08
            set_run_font(p.add_run(val), size_pt=font_size)
    add_p(doc, "", space_before=0, space_after=3, size_pt=3)
    return table


def add_fig(doc, filename, caption, width_cm=14.8):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(FIG_DIR / filename), width=Cm(width_cm))
    add_p(doc, caption, space_before=0, space_after=5, align=WD_ALIGN_PARAGRAPH.CENTER,
          italic=True, size_pt=9.2)


def add_code(doc, text, size_pt=7.6):
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    set_table_borders(t, color="888888", sz="4")
    c = t.rows[0].cells[0]
    prevent_row_split(t.rows[0])
    c.width = Cm(16.0)
    tcW = OxmlElement("w:tcW")
    tcW.set(qn("w:w"), str(int(16.0 * 567)))
    tcW.set(qn("w:type"), "dxa")
    c._tc.get_or_add_tcPr().append(tcW)
    set_cell_shading(c, "F7F7F7")
    set_cell_margins(c, top=70, bottom=70, left=105, right=105)
    p = c.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.07
    set_run_font(p.add_run(text), font_name=FONT_MONO, size_pt=size_pt)
    add_p(doc, "", space_before=0, space_after=3, size_pt=3)


def add_toc_line(doc, label, page_num, level=1, bold=False):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(1.5 if level == 1 else 0)
    pf.space_after = Pt(1.0 if level == 1 else 0.5)
    pf.line_spacing = 1.12
    pf.left_indent = Cm(0.0 if level == 1 else (0.55 if level == 2 else 1.1))
    p._p.get_or_add_pPr().append(
        parse_xml(f'<w:tabs {nsdecls("w")}><w:tab w:val="right" w:leader="dot" w:pos="{int(16.0 * 567)}"/></w:tabs>')
    )
    set_run_font(p.add_run(label), size_pt=10.0, bold=bold)
    set_run_font(p.add_run("\t"), size_pt=10.0)
    set_run_font(p.add_run(str(page_num)), size_pt=10.0, bold=bold)


def build_doc(toc_pages=None):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(1.9)
    sec.bottom_margin = Cm(1.9)
    sec.left_margin = Cm(2.5)
    sec.right_margin = Cm(2.5)
    sec.different_first_page_header_footer = True

    doc.styles["Normal"].font.name = FONT_TEXT
    doc.styles["Normal"].font.size = Pt(10.5)

    hdr = sec.header.paragraphs[0]
    hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_run_font(hdr.add_run("Báo cáo cuối cùng – Bộ giải mã Viterbi (K=3, R=1/2)"),
                 size_pt=8.8, italic=True, color=GRAY_DARK)
    hdr._p.get_or_add_pPr().append(
        parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="4" w:space="3" w:color="999999"/></w:pBdr>')
    )
    ftr = sec.footer.paragraphs[0]
    ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    ftr._p.get_or_add_pPr().append(
        parse_xml(f'<w:pBdr {nsdecls("w")}><w:top w:val="single" w:sz="4" w:space="3" w:color="999999"/></w:pBdr>')
    )
    set_run_font(ftr.add_run("Trang "), size_pt=9.2, color=GRAY_DARK)
    ftr._p.append(parse_xml(
        f'<w:fldSimple {nsdecls("w")} w:instr="PAGE">'
        f'<w:r><w:rPr><w:rFonts w:ascii="{FONT_TEXT}" w:hAnsi="{FONT_TEXT}"/>'
        f'<w:sz w:val="18"/><w:color w:val="333333"/></w:rPr><w:t>1</w:t></w:r></w:fldSimple>'
    ))

    # =========================================================================
    # TRANG BÌA
    # =========================================================================
    add_p(doc, "IC DESIGN LAB – 824 C7", space_before=44, space_after=8,
          align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size_pt=13)
    add_p(doc, "──────────────────────────", space_before=0, space_after=30,
          align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=11)
    add_p(doc, "BÁO CÁO CUỐI CÙNG", space_before=16, space_after=10,
          align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size_pt=18)
    add_p(doc, "THIẾT KẾ & TỐI ƯU HÓA\nBỘ GIẢI MÃ VITERBI", space_before=0, space_after=8,
          align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size_pt=21)
    add_p(doc, "Constraint Length K = 3  |  Coding Rate R = 1/2\nĐa thức sinh: G1 = x² + x + 1,  G2 = x² + 1",
          space_before=6, space_after=48, align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=11.5)

    add_table(
        doc,
        ["Thông số dự án", "Kết quả cuối cùng sau tối ưu hóa"],
        [
            ["Tên dự án / top module", "viterbi_project / viterbi_top"],
            ["Kiến trúc phân cấp top", "6 blocks chức năng (đạt yêu cầu ≥ 5 blocks): u_ctrl, u_pmu, u_bmu, u_acs, u_min, u_tb"],
            ["Tối ưu số cell (Yosys cmos2)", "890 → 704 (phân cấp, −20.9%) | 598 (flatten, −32.8%)"],
            ["Tối ưu Flip-Flop & LTP", "93 → 76 DFF (−18.3%) | Đường tới hạn: 25 → 18 levels (−28.0%)"],
            ["Mục tiêu PPA (Sky130 ước lượng)", "Fmax ~476 MHz (≥ 200) | Core ~5,636 µm² (≤ 7,000) | P ~0.3 mW (≤ 1.5)"],
            ["Kết quả kiểm thử", "Lint 0 cảnh báo | Unit 100% | File 256/256 | 1-bit error 3584/3584"],
            ["Code Coverage (Verilator)", "Line 100.00% | Branch 100.00% | Toggle 93.1%–100.0%"],
        ],
        [6.2, 9.8],
        font_size=9.5,
    )
    add_p(doc, "Ghi chú: Phần 1 (Theory overview) giữ nguyên đề mục trống để bổ sung sau.\n"
               "Mọi số liệu tổng hợp, độ trễ và coverage đều được đo thực tế bằng Yosys 0.33, Icarus Verilog 12.0 và Verilator 5.020.",
          space_before=56, space_after=0, align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, size_pt=9.5)
    doc.add_page_break()

    # =========================================================================
    # MỤC LỤC
    # =========================================================================
    add_p(doc, "MỤC LỤC", space_before=2, space_after=8, align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size_pt=14.5)
    default_toc = [
        ("1  Theory overview", 1, True),
        ("1.1  Tổng quan về mã chập", 2, False),
        ("1.1.1  Khái niệm mã chập", 3, False),
        ("1.1.2  Vai trò và ứng dụng của mã chập", 3, False),
        ("1.2  Thuật toán Viterbi", 2, False),
        ("1.2.1  Khái niệm", 3, False),
        ("1.2.2  Ý tưởng cơ bản của thuật toán", 3, False),
        ("1.3  Các khái niệm cốt lõi trong thuật toán Viterbi", 2, False),
        ("1.4  Quy trình giải mã Viterbi", 2, False),
        ("2  Design overview", 1, True),
        ("2.1  Tổng quan chức năng", 2, False),
        ("2.2  Bảng chuyển đổi trạng thái bộ mã chập", 2, False),
        ("2.3  Block diagram", 2, False),
        ("2.4  I/O table", 2, False),
        ("3  Architecture (6 blocks phân cấp)", 1, True),
        ("3.1  Detail block diagram", 2, False),
        ("3.2  Instance table", 2, False),
        ("4  Detailed block diagram", 1, True),
        ("4.1  Khối điều khiển FSM (u_ctrl – viterbi_fsm)", 2, False),
        ("4.2  Khối bộ đệm & Path Metric (u_pmu – viterbi_pmu)", 2, False),
        ("4.3  Khối tính khoảng cách nhánh (u_bmu – viterbi_bmu)", 2, False),
        ("4.4  Khối Add-Compare-Select (u_acs – viterbi_acs)", 2, False),
        ("4.5  Khối tìm trạng thái nhỏ nhất (u_min – viterbi_min)", 2, False),
        ("4.6  Khối LIFO Survivor & Traceback (u_tb – viterbi_traceback)", 2, False),
        ("5  Tối ưu hóa & So sánh kết quả", 1, True),
        ("5.1  Nhận xét kết quả Baseline (v0)", 2, False),
        ("5.2  Các giải pháp tối ưu hóa đã thực hiện", 2, False),
        ("5.3  Kết quả mô phỏng & tổng hợp (Baseline v0 vs Tối ưu v1)", 2, False),
        ("5.4  Nhận xét & ước lượng PPA trên SkyWater 130nm", 2, False),
        ("6  Layout top (6 blocks) & Kết quả kiểm thử", 1, True),
        ("6.1  Sơ đồ Floorplan phân cấp (6 blocks ≥ 5 yêu cầu)", 2, False),
        ("6.2  Kết quả kiểm thử, Coverage & ghi chú PDK", 2, False),
        ("7  Cấu trúc thư mục dự án (viterbi_project/)", 1, True),
    ]
    for idx, (lbl, lvl, bld) in enumerate(default_toc):
        pnum = toc_pages[idx] if (toc_pages and idx < len(toc_pages)) else "—"
        add_toc_line(doc, lbl, pnum, level=lvl, bold=bld)
    doc.add_page_break()

    # =========================================================================
    # SECTION 1 (Placeholder)
    # =========================================================================
    add_h(doc, "1 Theory overview", 1, space_before=2)
    add_p(doc, "[Nội dung phần 1 giữ nguyên đề mục để bổ sung sau.]", italic=True, size_pt=10)
    add_h(doc, "1.1 Tổng quan về mã chập", 2)
    add_h(doc, "1.1.1 Khái niệm mã chập", 3); add_p(doc, "", space_after=4)
    add_h(doc, "1.1.2 Vai trò và ứng dụng của mã chập", 3); add_p(doc, "", space_after=4)
    add_h(doc, "1.2 Thuật toán Viterbi", 2)
    add_h(doc, "1.2.1 Khái niệm", 3); add_p(doc, "", space_after=4)
    add_h(doc, "1.2.2 Ý tưởng cơ bản của thuật toán", 3); add_p(doc, "", space_after=4)
    add_h(doc, "1.3 Các khái niệm cốt lõi trong thuật toán Viterbi", 2); add_p(doc, "", space_after=4)
    add_h(doc, "1.4 Quy trình giải mã Viterbi", 2); add_p(doc, "", space_after=4)
    doc.add_page_break()

    # =========================================================================
    # SECTION 2: DESIGN OVERVIEW
    # =========================================================================
    add_h(doc, "2 Design overview", 1, space_before=2)
    add_h(doc, "2.1 Tổng quan chức năng", 2)
    add_p(doc,
          "Thiết kế thực hiện bộ giải mã Viterbi (viterbi_top) cho mã chập K = 3, R = 1/2 với cặp đa thức sinh "
          "G1 = x² + x + 1 và G2 = x² + 1, giải mã 16 bit đầu vào (8 symbol 2 bit) thành 8 bit dữ liệu gốc. "
          "Quy ước bit hoàn toàn theo đúng ví dụ trong tài liệu yêu cầu: dịch LSB-first (011001 → 010111111011), "
          "không dùng tail bit flush về 00 nên trạng thái cuối ở bước t = 8 có thể là bất kỳ trạng thái nào trong "
          "{00, 01, 10, 11}. Tổng độ trễ xử lý là đúng 18 chu kỳ clock; output_done là xung rộng đúng 1 chu kỳ "
          "và output_data được giữ ổn định cho tới lần giải mã kế tiếp.")

    add_h(doc, "2.2 Bảng chuyển đổi trạng thái bộ mã chập", 2)
    add_p(doc, "O1 = Input ⊕ S0 ⊕ S1      |      O2 = Input ⊕ S1      |      {S0', S1'} = {Input, S0}",
          align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size_pt=10, space_after=3)
    add_table(
        doc,
        ["S0S1 hiện tại", "Input", "O1O2", "S0'S1' kế tiếp", "Nhánh đi vào ACS (prev0 / prev1)"],
        [
            ["00", "0", "00", "00", "Tới 00: từ 00 (00, surv=0) vs 01 (11, surv=1)"],
            ["00", "1", "11", "10", "Tới 10: từ 00 (11, surv=0) vs 01 (00, surv=1)"],
            ["01", "0", "11", "00", "Bit giải mã của trạng thái NS luôn là NS[1]"],
            ["01", "1", "00", "10", "prev_state = {curr_state[0], surv_bit}"],
            ["10", "0", "10", "01", "Tới 01: từ 10 (10, surv=0) vs 11 (01, surv=1)"],
            ["10", "1", "01", "11", "Tới 11: từ 10 (01, surv=0) vs 11 (10, surv=1)"],
            ["11", "0", "01", "01", "Chỉ cần lưu 1 bit survivor / trạng thái / bước"],
            ["11", "1", "10", "11", "PM_INF = 3'd5 (đủ tách trạng thái khởi đầu 00)"],
        ],
        [2.3, 1.3, 1.4, 2.5, 8.5],
        alignments=[WD_ALIGN_PARAGRAPH.CENTER]*4 + [WD_ALIGN_PARAGRAPH.LEFT],
        font_size=8.6,
        caption="Bảng 2.1. Bảng chuyển đổi trạng thái bộ mã chập và quy tắc ACS"
    )
    add_fig(doc, "fig2_1_trellis.png", "Hình 2.1. Sơ đồ lưới trellis trong 1 bước thời gian t → t+1", width_cm=11.8)

    add_h(doc, "2.3 Block diagram", 2)
    add_fig(doc, "fig2_2_top_block.png", "Hình 2.2. Sơ đồ khối mức top viterbi_top (giữ đúng 6 cổng yêu cầu)", width_cm=12.6)

    add_h(doc, "2.4 I/O table", 2)
    add_table(
        doc,
        ["Tên tín hiệu", "Hướng", "Độ rộng", "Mô tả chức năng"],
        [
            ["clk", "Input", "1", "Xung clock hệ thống kích hoạt sườn dương."],
            ["rstn", "Input", "1", "Reset bất đồng bộ tích cực mức thấp (đưa FSM về ST_IDLE, xóa thanh ghi về 0)."],
            ["viterbi_enable", "Input", "1", "Tín hiệu cho phép bắt đầu giải mã (lấy mẫu khi ST_IDLE và output_done = 0)."],
            ["input_data", "Input", "16", "Dữ liệu 16 bit mã hóa đầu vào ([1:0] là bước t=0, [15:14] là bước t=7)."],
            ["output_data", "Output", "8", "Dữ liệu 8 bit gốc đã giải mã (giữ nguyên đến lần giải mã kế tiếp)."],
            ["output_done", "Output", "1", "Xung (pulse) rộng đúng 1 chu kỳ clock báo hoàn tất giải mã."],
        ],
        [3.0, 1.6, 1.6, 9.8],
        alignments=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT],
        font_size=9.0,
        caption="Bảng 2.2. Bảng I/O chuẩn của viterbi_top"
    )

    # =========================================================================
    # SECTION 3: ARCHITECTURE (6 BLOCKS >= 5)
    # =========================================================================
    add_h(doc, "3 Architecture (6 blocks phân cấp)", 1)
    add_h(doc, "3.1 Detail block diagram", 2)
    add_p(doc,
          "Để đáp ứng yêu cầu layout top có tối thiểu 5 blocks và dễ dàng quản lý PPA/timing theo từng vùng, "
          "viterbi_top được phân tách sạch thành đúng 6 khối chức năng độc lập: u_ctrl, u_pmu, u_bmu, u_acs, "
          "u_min và u_tb (tổng cộng 76 flip-flop). Quá trình giữ nguyên phân cấp (set_db auto_ungroup none) "
          "cho phép đặt block rõ ràng trên floorplan.")
    add_fig(doc, "fig_arch_6blocks.png", "Hình 3.1. Kiến trúc phân cấp 6 blocks bên trong viterbi_top", width_cm=15.6)

    add_h(doc, "3.2 Instance table", 2)
    add_table(
        doc,
        ["Block / Instance", "Module", "Tệp RTL", "Loại", "Cell (Yosys)", "DFF", "Chức năng chính"],
        [
            ["Block 1: u_ctrl", "viterbi_fsm", "rtl/viterbi_fsm.v", "Tuần tự", "41", "6", "FSM 2-bit (4 trạng thái), cnt[2:0], cờ enable & xung output_done."],
            ["Block 2: u_pmu", "viterbi_pmu", "rtl/viterbi_pmu.v", "Tuần tự", "103", "28", "Thanh ghi dịch phải in_shift[15:0] & 4 thanh ghi pm0..3[2:0]."],
            ["Block 3: u_bmu", "viterbi_bmu", "rtl/viterbi_bmu.v", "Tổ hợp", "13", "0", "Tính khoảng cách Hamming 2-bit bm_00..bm_11."],
            ["Block 4: u_acs", "viterbi_acs", "rtl/viterbi_acs.v", "Tổ hợp", "312", "0", "Add-Compare-Select song song 4 trạng thái (cand 4b → pm 3b)."],
            ["Block 5: u_min", "viterbi_min", "rtl/viterbi_min.v", "Tổ hợp", "75", "0", "Cây so sánh nhị phân 2 tầng tìm best_state[1:0]."],
            ["Block 6: u_tb", "viterbi_traceback", "rtl/viterbi_traceback.v", "Tuần tự", "160", "42", "LIFO surv_mem[31:0], tb_state[1:0], output_data[7:0]."],
            ["Tổng top", "viterbi_top", "rtl/viterbi_top.v", "Wrapper", "704", "76", "Kết nối 6 block con & giữ đúng 6 cổng yêu cầu."],
        ],
        [2.4, 2.3, 2.9, 1.4, 1.6, 0.9, 4.5],
        alignments=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT,
                    WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT],
        font_size=8.1,
        caption="Bảng 3.1. Bảng instance và tài nguyên tổng hợp Yosys cho 6 block trong viterbi_top"
    )

    # =========================================================================
    # SECTION 4: DETAILED BLOCK DIAGRAM (6 blocks)
    # =========================================================================
    add_h(doc, "4 Detailed block diagram", 1)

    # 4.1 u_ctrl
    add_h(doc, "4.1 Khối điều khiển FSM (u_ctrl – viterbi_fsm)", 2)
    add_p(doc, "4.1.1 Tổng quan: Điều phối toàn bộ chu trình giải mã 18 chu kỳ bằng FSM 2-bit dùng đủ 4/4 mã trạng thái "
               "(ST_IDLE=00, ST_ACS=01, ST_MIN=10, ST_TB=11), loại bỏ nhánh default chết và đạt 100% FSM coverage. "
               "Tín hiệu start_decode = viterbi_enable && (!output_done) chặn tự kích hoạt lại trong chu kỳ pulse done.")
    add_table(doc, ["Tín hiệu", "Hướng", "Rộng", "Mô tả"],
              [["clk, rstn, viterbi_enable", "Input", "3×1", "Clock dương, reset bất đồng bộ mức thấp, cờ bắt đầu."],
               ["en_load, en_acs, en_min, en_tb", "Output", "4×1", "Tín hiệu strobe điều khiển cho u_pmu và u_tb."],
               ["output_done", "Output", "1", "Xung báo hoàn tất đúng 1 chu kỳ tại ST_IDLE sau ST_TB."]],
              [4.3, 1.5, 1.4, 8.8], [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT],
              font_size=8.6, caption="Bảng 4.1. I/O của viterbi_fsm (u_ctrl)")
    add_fig(doc, "fig4_4_fsm.png", "Hình 4.1. Biểu đồ chuyển trạng thái FSM 4 trạng thái trong u_ctrl", width_cm=13.6)

    # 4.2 u_pmu
    add_h(doc, "4.2 Khối bộ đệm & Path Metric (u_pmu – viterbi_pmu)", 2)
    add_p(doc, "4.2.1 Tổng quan & I/O: Chứa in_shift[15:0] (dịch phải 2 bit/chu kỳ thay cho mux 8:1) và 4 thanh ghi "
               "pm0..pm3[2:0] (chỉ 12 DFF nhờ tối ưu 3-bit, PM_INF = 3'd5). Khi en_load = 1, nạp input_data và đặt "
               "pm0 = 0, pm1..3 = 5. Khi en_acs = 1, dịch phải in_shift và cập nhật next_pm0..3 từ u_acs.")
    add_table(doc, ["Tín hiệu", "Hướng", "Rộng", "Mô tả"],
              [["clk, rstn, en_load, en_acs", "Input", "4×1", "Clock, reset và tín hiệu điều khiển từ u_ctrl."],
               ["input_data", "Input", "16", "Dữ liệu 16 bit mã hóa đầu vào."],
               ["next_pm0..next_pm3", "Input", "4×3", "Path metric mới từ u_acs."],
               ["sym_out", "Output", "2", "Cặp bit thấp nhất in_shift[1:0] cấp trực tiếp cho u_bmu."],
               ["pm0..pm3", "Output", "4×3", "Path metric hiện tại cấp cho u_acs và u_min."]],
              [4.1, 1.5, 1.4, 9.0], [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT],
              font_size=8.6, caption="Bảng 4.2. I/O của viterbi_pmu (u_pmu)")

    # 4.3 u_bmu
    add_h(doc, "4.3 Khối tính khoảng cách nhánh (u_bmu – viterbi_bmu)", 2)
    add_p(doc, "4.3.1 Tổng quan & Logic: Mạch tổ hợp thuần (13 cell cmos2, LTP = 3 levels) tính khoảng cách Hamming "
               "từ sym_in[1:0] = {r1, r0} tới 4 mã kỳ vọng 00, 01, 10, 11 (giá trị 0, 1 hoặc 2).")
    add_fig(doc, "fig4_1_bmu.png", "Hình 4.2. Sơ đồ khối chi tiết viterbi_bmu (u_bmu)", width_cm=12.4)
    add_code(doc,
        "assign bm_00 = {1'b0,  r1} + {1'b0,  r0};  // khoang cach toi 00\n"
        "assign bm_01 = {1'b0,  r1} + {1'b0, ~r0};  // khoang cach toi 01\n"
        "assign bm_10 = {1'b0, ~r1} + {1'b0,  r0};  // khoang cach toi 10\n"
        "assign bm_11 = {1'b0, ~r1} + {1'b0, ~r0};  // khoang cach toi 11"
    )

    # 4.4 u_acs
    add_h(doc, "4.4 Khối Add-Compare-Select (u_acs – viterbi_acs)", 2)
    add_p(doc, "4.4.1 Tổng quan & Logic: Mạch tổ hợp lớn nhất (312 cell, LTP = 14 levels) xử lý song song 4 trạng thái. "
               "Tổng ứng viên trung gian dùng 4-bit (max 6 + 2 = 8 ≤ 15, không tràn). Qua kiểm chứng vét cạn toàn bộ "
               "65,536 giá trị đầu vào 16-bit với PM_INF = 3'd5, metric thắng cuộc luôn ≤ 6 nên cắt gọn an toàn về 3-bit [2:0] "
               "và trùng khớp 100% với INF = 1000 (0 sai khác).")
    add_fig(doc, "fig4_2_acs.png", "Hình 4.3. Cấu trúc 1 nhánh ACS trong viterbi_acs (nhân bản ×4 trạng thái)", width_cm=13.2)

    # 4.5 u_min
    add_h(doc, "4.5 Khối tìm trạng thái nhỏ nhất (u_min – viterbi_min)", 2)
    add_p(doc, "4.5.1 Tổng quan & Logic: Cây so sánh nhị phân 2 tầng (75 cell, 3-bit PM) tách riêng vào chu kỳ ST_MIN "
               "để không kéo dài đường tới hạn của ACS. Chỉ số thắng rút gọn còn 1-bit (~cmp01, ~cmp23) ưu tiên "
               "trạng thái chỉ số nhỏ khi hòa (0 < 1 < 2 < 3).")
    add_fig(doc, "fig4_3_min.png", "Hình 4.4. Sơ đồ cây so sánh nhị phân 2 tầng viterbi_min (u_min)", width_cm=13.0)

    # 4.6 u_tb
    add_h(doc, "4.6 Khối LIFO Survivor & Traceback (u_tb – viterbi_traceback)", 2)
    add_p(doc, "4.6.1 Tổng quan & Logic: Quản lý 42 DFF gồm surv_mem[31:0] (LIFO 8 bước × 4 trạng thái × 1 bit), "
               "tb_state[1:0] và output_data[7:0]. Trong ST_ACS: đẩy surv_row vào [3:0] (dịch trái 4 bit). Trong ST_MIN: "
               "nạp best_state vào tb_state. Trong ST_TB: luôn đọc từ [3:0], chọn curr_surv_bit = surv_mem[tb_state], "
               "dịch trái tb_state[1] vào output_data và dịch phải surv_mem 4 bit. Cách làm này loại bỏ mux 8:1 "
               "và giảm một nửa số bit nhớ survivor so với Baseline.")
    add_fig(doc, "fig4_5_timing.png", "Hình 4.5. Giản đồ thời gian tổng thể chu trình giải mã (18 chu kỳ)", width_cm=15.4)

    # =========================================================================
    # SECTION 5: OPTIMIZATION & REAL COMPARISON
    # =========================================================================
    add_h(doc, "5 Tối ưu hóa & So sánh kết quả", 1)

    add_h(doc, "5.1 Nhận xét kết quả Baseline (v0)", 2)
    add_p(doc, "Phiên bản Baseline v0 (lưu tại docs/baseline_rtl/viterbi_top_baseline.v) giải mã đúng 100% chức năng "
               "nhưng khi tổng hợp thực tế bằng Yosys 0.33 (abc -g cmos2) bộc lộ nhiều điểm chưa tối ưu:")
    add_bullet(doc, "Số cổng & thanh ghi lớn: ", "Tổng 890 cell (93 DFF + 797 cổng tổ hợp). Diện tích core ước lượng "
               "trên Sky130 HD ở mức sử dụng ~70% đạt ~7,063 µm² — có nguy cơ vượt trần giới hạn 7,000 µm²!")
    add_bullet(doc, "Đường tới hạn dài (25 levels cmos2): ", "Do dùng mux 8:1 chọn cặp bit input_reg trước BMU, "
               "cộng/so sánh 5-bit trong ACS, mux 8:1 đọc hàng surv_mem và giải mã ghi output_data[cnt].")
    add_bullet(doc, "FSM dư trạng thái & cảnh báo tổng hợp: ", "Dùng FSM 5 trạng thái trên 3-bit (3 mã thừa gây 1 warning "
               "và phát sinh nhánh default khó phủ 100% coverage).")

    add_h(doc, "5.2 Các giải pháp tối ưu hóa đã thực hiện", 2)
    add_table(
        doc,
        ["#", "Giải pháp tối ưu hóa", "Hiệu quả trực tiếp trên RTL & phần cứng"],
        [
            ["1", "Rút gọn Path Metric: 5-bit → 3-bit (PM_INF = 3'd5)",
             "Chứng minh vét cạn 65,536 đầu vào: max PM thắng = 6, max tổng trung gian = 8 (4-bit). Giảm 8 DFF PM (20→12), rút ngắn carry chain cộng/so sánh."],
            ["2", "Nén Survivor Memory: 2-bit/trạng thái → 1-bit LIFO SR",
             "Tận dụng prev_state = {curr_state[0], surv_bit}: giảm surv_mem từ 64 bit xuống 32 bit (−50%), bỏ mux 8:1 khi đọc traceback."],
            ["3", "Thay mux 8:1 đầu vào & decoder đầu ra bằng thanh ghi dịch",
             "in_shift dịch phải 2 bit cấp trực tiếp vào u_bmu; output_data dịch trái 1 bit. Giảm mạnh độ trễ và diện tích định tuyến."],
            ["4", "Rút gọn FSM: 5 trạng thái (3-bit) → 4 trạng thái (2-bit)",
             "Dùng đủ 4/4 mã trạng thái với điều kiện start_decode = viterbi_enable && (!output_done). Hết warning, đạt 100% FSM coverage."],
            ["5", "Tối ưu cây min (viterbi_min) & tách chu kỳ ST_MIN",
             "Rút gọn idx01/idx23 thành 1-bit (~cmp01/~cmp23), cách ly đường so sánh 4 ngõ khỏi đường tới hạn ACS để đẩy Fmax cao nhất."],
            ["6", "Tách phân cấp 6 blocks sạch trong viterbi_top",
             "Tổ chức u_ctrl, u_pmu, u_bmu, u_acs, u_min, u_tb giúp layout top ≥ 5 blocks, dễ kiểm soát timing & floorplan."],
        ],
        [0.7, 5.7, 9.6],
        alignments=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
        font_size=8.6,
        caption="Bảng 5.1. Sáu giải pháp tối ưu hóa đã triển khai trong phiên bản cuối (v1)"
    )

    add_h(doc, "5.3 Kết quả mô phỏng & tổng hợp (Baseline v0 vs Tối ưu v1)", 2)
    add_table(
        doc,
        ["Chỉ số (Đo thực tế bằng Yosys 0.33 / Icarus / Verilator)", "Baseline v0", "Tối ưu v1\n(6 blocks hier)", "Tối ưu v1\n(flatten)", "Cải thiện\n(v1 flat vs v0)"],
        [
            ["Tổng số cell (abc -g cmos2)", "890", "704", "598", "−292 (−32.8%)"],
            ["Số Flip-Flop (DFF)", "93", "76", "76", "−17 (−18.3%)"],
            ["Số cổng tổ hợp (NAND + NOR + NOT)", "797", "628", "522", "−275 (−34.5%)"],
            ["Số wire / wire bits", "797 / 947", "629 / 866", "537 / 623", "−324 bits (−34.2%)"],
            ["Đường tới hạn LTP (cmos2 levels)", "25 levels", "18 levels", "18 levels", "−7 levels (−28.0%)"],
            ["Độ trễ giải mã (clock cycles)", "18 chu kỳ", "18 chu kỳ", "18 chu kỳ", "Giữ nguyên (18T)"],
            ["Cảnh báo tổng hợp Yosys", "1", "0", "0", "Sạch hoàn toàn"],
            ["Mô phỏng file output.txt vs input.txt", "256/256 PASS", "256/256 PASS", "—", "Đạt 100%"],
            ["Sửa lỗi 1 bit (bits 0..13)", "3584/3584 PASS", "3584/3584 PASS", "—", "Đạt 100%"],
        ],
        [6.1, 2.3, 2.6, 2.3, 2.7],
        alignments=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER,
                    WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER],
        font_size=8.3,
        caption="Bảng 5.2. So sánh định lượng thực tế trước và sau khi tối ưu hóa"
    )
    add_fig(doc, "fig_opt_comparison.png", "Hình 5.1. Biểu đồ so sánh số cell, số Flip-Flop và độ sâu đường tới hạn giữa v0 và v1", width_cm=15.4)

    add_h(doc, "5.4 Nhận xét & ước lượng PPA trên SkyWater 130nm", 2)
    add_p(doc, "Dựa trên số lượng cell thực tế của Yosys và thông số điển hình của thư viện SkyWater 130nm HD 1.8V TT "
               "(DFF ≈ 22.5 µm², NAND2/NOR2 ≈ 3.75 µm², INV ≈ 2.5 µm², trễ ~100 ps/cmos2 level + 300 ps clk-to-Q/setup), "
               "kết quả PPA ước lượng phân tích so với yêu cầu đề bài như sau (lưu ý: số liệu sign-off chính thức "
               "được xuất khi chạy Genus/Innovus với PDK Sky130 tại thư mục lab):")
    add_table(
        doc,
        ["Tiêu chí PPA", "Yêu cầu đề bài", "Baseline v0\n(ước lượng)", "Tối ưu v1 6 blocks\n(ước lượng)", "Đánh giá"],
        [
            ["Tần số cực đại (Fmax)", "≥ 200 MHz (cao nhất thắng)", "~357 MHz (2.80 ns)", "~476 MHz (2.10 ns)", "Vượt ~2.4×, tăng +33%"],
            ["Diện tích cell / Core (@70% util)", "≤ 7,000 µm²", "~4,944 / ~7,063 µm²", "~3,953 / ~5,636 µm²", "Đạt an toàn (−20.2%)"],
            ["Công suất động @ 200 MHz", "≤ 1.5 mW", "~0.38 mW", "~0.28 mW", "Đạt rất tốt (−26%)"],
        ],
        [4.5, 3.2, 2.8, 3.0, 2.5],
        alignments=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER,
                    WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER],
        font_size=8.3,
        caption="Bảng 5.3. Ước lượng PPA phân tích trên SkyWater 130nm (trước và sau tối ưu)"
    )

    # =========================================================================
    # SECTION 6: LAYOUT TOP (>= 5 BLOCKS) & VERIFICATION
    # =========================================================================
    add_h(doc, "6 Layout top (6 blocks) & Kết quả kiểm thử", 1)
    add_h(doc, "6.1 Sơ đồ Floorplan phân cấp (6 blocks ≥ 5 yêu cầu)", 2)
    add_p(doc, "Floorplan được bố trí theo luồng dữ liệu tự nhiên nhằm giảm tối đa chiều dài dây kết nối trên đường "
               "tới hạn: hàng trên đặt cụm thu/tính metric (u_pmu → u_bmu → u_acs), hàng dưới đặt cụm điều khiển và "
               "truy vết (u_ctrl, u_tb, u_min). Các chân input_data/clk/rstn/enable ở cạnh trái; output_data/output_done "
               "ở cạnh phải. Sơ đồ lưu đồng thời tại physical_design/reports/floorplan_6blocks.png.")
    add_fig(doc, "fig_floorplan_6blocks.png", "Hình 6.1. Sơ đồ Floorplan đề xuất gồm 6 blocks riêng biệt trong viterbi_top", width_cm=14.6)

    add_h(doc, "6.2 Kết quả kiểm thử, Coverage & ghi chú PDK", 2)
    add_table(
        doc,
        ["Bài test / Công cụ", "Phạm vi", "Kết quả", "Vị trí log / báo cáo"],
        [
            ["Verilator Lint (-Wall)", "Toàn bộ 7 file RTL", "0 warning, 0 error", "sim/logs/verilator_lint.log"],
            ["Unit test BMU", "4/4 tổ hợp sym_in", "4/4 PASS", "sim/logs/test_bmu.log"],
            ["Unit test ACS", "Biên PM 0..6 & 4 symbol", "4,608/4,608 PASS", "sim/logs/test_acs.log"],
            ["Unit test MIN", "Tất cả 7⁴ tổ hợp PM", "2,401/2,401 PASS", "sim/logs/test_min.log"],
            ["System v1 (6 blocks)", "File 256 + 1-bit + Reset + Proto", "100% PASS (3,584/3,584)", "sim/logs/sim_v1_optimized.log"],
            ["Coverage (Verilator)", "Line / Branch / Toggle", "Line 100% | Branch 100%", "coverage_html/index.html"],
        ],
        [3.6, 4.1, 3.6, 4.7],
        alignments=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT],
        font_size=8.2,
        caption="Bảng 6.1. Tổng hợp kết quả xác minh toàn hệ thống (bản 6 blocks)"
    )
    add_p(doc, "Ghi chú về file PDK & Cadence: Trên máy ảo hiện không có PDK SkyWater 130nm (.lib, .lef, .qrc) và "
               "license Cadence (Xcelium, Genus, Innovus). Do đó các script chuẩn (sim/run_xcelium.sh, "
               "synthesis/synthesis.tcl, constraints/constraints.sdc) cùng thư mục placeholder đã được chuẩn bị sẵn "
               "để chạy ngay tại phòng lab; file physical_design/viterbi.gds chỉ được xuất sau khi chạy PnR với PDK thật "
               "(không tạo GDS giả). File Vplan hoàn chỉnh nằm tại docs/Vplan_Viterbi.xlsx.", italic=True, size_pt=9.0)

    # =========================================================================
    # SECTION 7: PROJECT DIRECTORY STRUCTURE
    # =========================================================================
    add_h(doc, "7 Cấu trúc thư mục dự án (viterbi_project/)", 1)
    add_p(doc, "Toàn bộ dự án được tổ chức chính xác theo cây thư mục tiêu chuẩn của bài tập lớn:")
    tree_text = (
        "viterbi_project/\n"
        "├── constraints/\n"
        "│   └── constraints.sdc              # Ràng buộc thời gian SDC (min 200MHz, target 500MHz)\n"
        "├── cov_store/                       # Dữ liệu coverage (viterbi_opt_coverage.dat)\n"
        "├── coverage_html/                   # Báo cáo HTML coverage (index.html)\n"
        "├── docs/\n"
        "│   ├── timing_diagram/              # WaveDrom JSON (top, bmu_acs_pmu, min_traceback)\n"
        "│   ├── figures/                     # Toàn bộ hình vẽ sơ đồ & biểu đồ đen trắng 300 DPI\n"
        "│   ├── baseline_rtl/                # RTL Baseline v0 dùng để đối chiếu tối ưu hóa\n"
        "│   ├── Vplan_Viterbi.xlsx           # Kế hoạch kiểm thử Excel (15 test items PASS)\n"
        "│   └── Bao_Cao_Cuoi_Cung_Viterbi_Decoder.docx\n"
        "├── lef/                             # Hướng dẫn đặt LEF SkyWater 130nm\n"
        "├── lib/                             # Hướng dẫn đặt Liberty (.lib) SkyWater 130nm\n"
        "├── qrc/                             # Hướng dẫn đặt file RC parasitic (.qrc)\n"
        "├── rtl/                             # Mã nguồn Verilog RTL (viterbi_top + 6 block con)\n"
        "│   ├── viterbi_fsm.v                # Block 1: u_ctrl\n"
        "│   ├── viterbi_pmu.v                # Block 2: u_pmu\n"
        "│   ├── viterbi_bmu.v                # Block 3: u_bmu\n"
        "│   ├── viterbi_acs.v                # Block 4: u_acs\n"
        "│   ├── viterbi_min.v                # Block 5: u_min\n"
        "│   ├── viterbi_traceback.v          # Block 6: u_tb\n"
        "│   └── viterbi_top.v                # Top wrapper (đúng 6 cổng đặc tả)\n"
        "├── sim/\n"
        "│   ├── logs/                        # Log lint, unit tests, system regression, coverage\n"
        "│   ├── waves/                       # Waveform VCD thực tế từng bài test\n"
        "│   ├── waves.shm/                   # Placeholder waveform SHM (Cadence Xcelium)\n"
        "│   ├── xcelium.d/                   # Placeholder thư mục làm việc Xcelium\n"
        "│   ├── filelist.f                   # Danh sách file RTL\n"
        "│   ├── run_sim.sh                   # Script chạy Icarus + Verilator thực tế\n"
        "│   └── run_xcelium.sh               # Script chạy Cadence Xcelium tại phòng lab\n"
        "├── tb/\n"
        "│   ├── tb_top/                      # tb_viterbi_top.v, input.txt, output.txt\n"
        "│   ├── sva/                         # viterbi_sva.sv, viterbi_bind.sv\n"
        "│   └── tests/                       # test_bmu.v, test_acs.v, test_min.v\n"
        "├── synthesis/\n"
        "│   ├── outputs/                     # Gate-level netlist Yosys (v0 & v1)\n"
        "│   ├── reports/                     # Báo cáo Yosys & comparison_summary.md\n"
        "│   ├── synthesis.tcl                # Script Cadence Genus sẵn sàng cho lab\n"
        "│   ├── synthesis_yosys.ys           # Script Yosys (bản tối ưu v1 - 6 blocks)\n"
        "│   └── synthesis_baseline_yosys.ys  # Script Yosys (bản Baseline v0)\n"
        "└── physical_design/\n"
        "    ├── viterbi_sdc.sdc              # SDC copy từ constraints/\n"
        "    ├── viterbi_netlis.v             # Netlist copy từ synthesis/outputs/ (đúng tên)\n"
        "    ├── viterbi.gds.placeholder      # Placeholder GDS (cần Innovus/OpenROAD + Sky130)\n"
        "    └── reports/                     # floorplan_6blocks.png & ppa_summary.md"
    )
    add_code(doc, tree_text, size_pt=7.2)

    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT_DOCX)
    print("Saved:", OUT_DOCX)


if __name__ == "__main__":
    import subprocess, sys
    # Two-pass build: pass 1 measures exact page numbers via LibreOffice PDF, pass 2 embeds exact TOC!
    build_doc(toc_pages=None)
    tmp_dir = Path("/tmp/final_rpt_chk")
    tmp_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(tmp_dir), str(OUT_DOCX)],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    pdf_txt = subprocess.check_output(["pdftotext", str(tmp_dir / (OUT_DOCX.stem + ".pdf")), "-"], text=True)
    pages = pdf_txt.split("\x0c")
    keys = [
        "1 Theory overview", "1.1 Tổng quan", "1.1.1 Khái niệm", "1.1.2 Vai trò",
        "1.2 Thuật toán", "1.2.1 Khái niệm", "1.2.2 Ý tưởng", "1.3 Các khái niệm", "1.4 Quy trình",
        "2 Design overview", "2.1 Tổng quan", "2.2 Bảng chuyển đổi", "2.3 Block diagram", "2.4 I/O table",
        "3 Architecture", "3.1 Detail block", "3.2 Instance table",
        "4 Detailed block", "4.1 Khối điều khiển", "4.2 Khối bộ đệm", "4.3 Khối tính",
        "4.4 Khối Add-Compare", "4.5 Khối tìm trạng thái", "4.6 Khối LIFO",
        "5 Tối ưu hóa", "5.1 Nhận xét kết quả", "5.2 Các giải pháp", "5.3 Kết quả mô phỏng", "5.4 Nhận xét & ước lượng",
        "6 Layout top", "6.1 Sơ đồ Floorplan", "6.2 Kết quả kiểm thử",
        "7 Cấu trúc thư mục",
    ]
    toc_pages = []
    for k in keys:
        found = "—"
        for pno, ptxt in enumerate(pages, 1):
            if pno <= 2:
                continue
            if k in ptxt:
                found = str(pno)
                break
        toc_pages.append(found)
    build_doc(toc_pages=toc_pages)
    print(f"Final 2-pass build complete ({len(pages)-1} pages). TOC synced: {toc_pages}")
