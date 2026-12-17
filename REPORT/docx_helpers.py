"""Bộ công cụ định dạng Word (.docx) chuyên sâu cho Báo cáo BTL Học phần Trí tuệ nhân tạo
(IT6094 - HaUI), kết hợp chuẩn trình bày mẫu tham khảo 6 Chương của Khoa CNTT&TT:
- Trang bìa khung viền nghệ thuật twistedLines1 + Banner chính thức HaUI SICT.
- Đầy đủ LỜI MỞ ĐẦU, MỤC LỤC, DANH MỤC HÌNH ẢNH (tự động), DANH MỤC BẢNG BIỂU (tự động).
- Công thức toán học Word Equation chuẩn gốc (OMML <m:oMath>) kèm đánh số (c.k).
- Khổ giấy A4 (lề trái 3.0cm, phải 2.5cm, trên 2.5cm, dưới 2.0cm), đánh số trang góc dưới phải.
"""
from pathlib import Path
from xml.sax.saxutils import escape
import docx
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

BLACK = RGBColor(0, 0, 0)
NAVY = RGBColor(18, 52, 99)
M_NS = 'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'


def set_run_font(run, name="Times New Roman", size_pt=13, bold=None, italic=None, color=BLACK):
    run.font.name = name
    run.font.size = Pt(size_pt)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color is not None:
        run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rFonts.set(qn(attr), name)


def _apply_style_font(st, size_pt, bold=False, italic=False, color=BLACK):
    st.font.name = "Times New Roman"
    st.font.size = Pt(size_pt)
    st.font.bold = bold
    st.font.italic = italic
    st.font.color.rgb = color
    rPr = st.element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rFonts.set(qn(attr), "Times New Roman")


def configure_section_margins(sec, top_cm=2.5, bottom_cm=2.0, left_cm=3.0, right_cm=2.5):
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(top_cm)
    sec.bottom_margin = Cm(bottom_cm)
    sec.left_margin = Cm(left_cm)
    sec.right_margin = Cm(right_cm)
    sec.header_distance = Cm(1.25)
    sec.footer_distance = Cm(1.25)


def add_haui_twisted_cover_border(sec):
    """Khung viền góc xoắn nghệ thuật twistedLines1 giống hệt mẫu BTL_TTNT Khoa CNTT&TT HaUI."""
    sectPr = sec._sectPr
    for el in sectPr.findall(qn("w:pgBorders")):
        sectPr.remove(el)
    pgBorders = parse_xml(
        f'<w:pgBorders {nsdecls("w")} w:offsetFrom="page">'
        '  <w:top w:val="twistedLines1" w:sz="30" w:space="24" w:color="001A72"/>'
        '  <w:left w:val="twistedLines1" w:sz="30" w:space="24" w:color="001A72"/>'
        '  <w:bottom w:val="twistedLines1" w:sz="30" w:space="24" w:color="001A72"/>'
        '  <w:right w:val="twistedLines1" w:sz="30" w:space="24" w:color="001A72"/>'
        "</w:pgBorders>"
    )
    sectPr.append(pgBorders)


def remove_section_borders(sec):
    sectPr = sec._sectPr
    for el in sectPr.findall(qn("w:pgBorders")):
        sectPr.remove(el)


def setup_page_numbering_right(sec, start_at=2):
    """Đánh số trang ở cuối trang, bên phải (trang Lời mở đầu bắt đầu là trang 2 như mẫu tham khảo)."""
    sec.footer.is_linked_to_previous = False
    sec.header.is_linked_to_previous = False

    sectPr = sec._sectPr
    for old in sectPr.findall(qn("w:pgNumType")):
        sectPr.remove(old)
    pgNumType = OxmlElement("w:pgNumType")
    pgNumType.set(qn("w:start"), str(start_at))
    sectPr.append(pgNumType)

    p = sec.footer.paragraphs[0] if sec.footer.paragraphs else sec.footer.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)

    fld1 = OxmlElement("w:fldChar"); fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve"); instr.text = " PAGE "
    fld2 = OxmlElement("w:fldChar"); fld2.set(qn("w:fldCharType"), "separate")
    fld3 = OxmlElement("w:fldChar"); fld3.set(qn("w:fldCharType"), "end")

    r = p.add_run()
    set_run_font(r, "Times New Roman", 12, bold=False)
    r._r.append(fld1); r._r.append(instr); r._r.append(fld2)
    t = OxmlElement("w:t"); t.text = str(start_at)
    r._r.append(t); r._r.append(fld3)


def configure_styles(doc):
    styles = doc.styles

    normal = styles["Normal"]
    _apply_style_font(normal, 13, bold=False, italic=False)
    pf = normal.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf.line_spacing = 1.06
    pf.space_before = Pt(0)
    pf.space_after = Pt(3.5)
    pf.first_line_indent = Cm(1.0)

    # Heading 1: Tên chương / Mục lớn cấp 1 (CHƯƠNG 1: ..., LỜI MỞ ĐẦU...) - 16pt Bold căn giữa giống mẫu
    h1 = styles["Heading 1"]
    _apply_style_font(h1, 16, bold=True)
    h1.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h1.paragraph_format.line_spacing = 1.25
    h1.paragraph_format.space_before = Pt(4)
    h1.paragraph_format.space_after = Pt(9)
    h1.paragraph_format.first_line_indent = Cm(0)
    h1.paragraph_format.keep_with_next = True

    # Heading 2: Đề mục lớn (1.1. ...) - 14pt Bold
    h2 = styles["Heading 2"]
    _apply_style_font(h2, 14, bold=True)
    h2.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    h2.paragraph_format.line_spacing = 1.2
    h2.paragraph_format.space_before = Pt(8)
    h2.paragraph_format.space_after = Pt(4)
    h2.paragraph_format.first_line_indent = Cm(0)
    h2.paragraph_format.keep_with_next = True

    # Heading 3: Đề mục nhỏ (1.2.1. ...) - 13pt Bold
    h3 = styles["Heading 3"]
    _apply_style_font(h3, 13, bold=True)
    h3.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    h3.paragraph_format.line_spacing = 1.15
    h3.paragraph_format.space_before = Pt(6)
    h3.paragraph_format.space_after = Pt(3)
    h3.paragraph_format.first_line_indent = Cm(0)
    h3.paragraph_format.keep_with_next = True

    # Style riêng cho chú thích Hình ('chu_thich') & Bảng ('bang') để Word lập Danh mục tự động
    for st_name in ("chu_thich", "bang"):
        st = styles[st_name] if st_name in styles else styles.add_style(st_name, WD_STYLE_TYPE.PARAGRAPH)
        _apply_style_font(st, 12, bold=False, italic=True)
        st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        st.paragraph_format.first_line_indent = Cm(0)
        st.paragraph_format.line_spacing = 1.12
        st.paragraph_format.space_before = Pt(2)
        st.paragraph_format.space_after = Pt(6)

    # Định dạng đẹp cho các style Mục lục & Danh mục hình/bảng của Word
    for toc_name, bld, ind_cm, sb, sa, ls in (
        ("TOC 1", True, 0.0, 3.5, 1.5, 1.12),
        ("TOC 2", False, 0.65, 1.0, 1.0, 1.10),
        ("TOC 3", False, 1.3, 0.5, 1.0, 1.08),
        ("table of figures", False, 0.0, 1.0, 2.0, 1.12),
    ):
        st = styles[toc_name] if toc_name in styles else styles.add_style(toc_name, WD_STYLE_TYPE.PARAGRAPH)
        _apply_style_font(st, 13, bold=bld, italic=False)
        st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        st.paragraph_format.first_line_indent = Cm(0)
        st.paragraph_format.left_indent = Cm(ind_cm)
        st.paragraph_format.line_spacing = ls
        st.paragraph_format.space_before = Pt(sb)
        st.paragraph_format.space_after = Pt(sa)


def create_haui_document():
    doc = docx.Document()
    configure_styles(doc)
    configure_section_margins(doc.sections[0], top_cm=2.2, bottom_cm=2.0, left_cm=2.8, right_cm=2.5)
    add_haui_twisted_cover_border(doc.sections[0])
    return doc


def start_content_section(doc):
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_section_margins(sec, top_cm=2.5, bottom_cm=2.0, left_cm=3.0, right_cm=2.5)
    remove_section_borders(sec)
    setup_page_numbering_right(sec, start_at=2)
    return sec


def add_chapter(doc, text, page_break=True):
    if page_break:
        doc.add_page_break()
    p = doc.add_paragraph(style="Heading 1")
    r = p.add_run(text)
    set_run_font(r, "Times New Roman", 16, bold=True)
    return p


def add_unnumbered_title(doc, text, page_break=True):
    """Tiêu đề không nằm trong Mục lục (dùng cho chính tiêu đề 'MỤC LỤC')."""
    if page_break:
        doc.add_page_break()
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run(text)
    set_run_font(r, "Times New Roman", 16, bold=True)
    return p


def add_h2(doc, text):
    p = doc.add_paragraph(style="Heading 2")
    r = p.add_run(text)
    set_run_font(r, "Times New Roman", 14, bold=True)
    return p


def add_h3(doc, text):
    p = doc.add_paragraph(style="Heading 3")
    r = p.add_run(text)
    set_run_font(r, "Times New Roman", 13, bold=True)
    return p


def add_para(doc, text, bold_prefix=None, indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=3.5):
    p = doc.add_paragraph(style="Normal")
    p.alignment = align
    p.paragraph_format.line_spacing = 1.06
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.first_line_indent = Cm(1.0) if indent else Cm(0)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        set_run_font(rb, "Times New Roman", 13, bold=True)
    r = p.add_run(text)
    set_run_font(r, "Times New Roman", 13, bold=False)
    return p


def add_bullet(doc, bold_lead, text):
    """Gạch đầu dòng gạch ngang '–' thụt lề chuẩn giống hệt mẫu BTL_TTNT HaUI."""
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.06
    p.paragraph_format.left_indent = Cm(1.1)
    p.paragraph_format.first_line_indent = Cm(-0.55)
    p.paragraph_format.space_after = Pt(2.8)
    r0 = p.add_run("–  ")
    set_run_font(r0, "Times New Roman", 13, bold=False)
    if bold_lead:
        r1 = p.add_run(bold_lead)
        set_run_font(r1, "Times New Roman", 13, bold=True)
    r2 = p.add_run(text)
    set_run_font(r2, "Times New Roman", 13, bold=False)
    return p


# ==========================================================================
# BỘ DỰNG CÔNG THỨC TOÁN HỌC WORD EQUATION GỐC (OMML <m:oMath>)
# ==========================================================================
def mr(txt, italic=True, bold=False):
    sty = ""
    if not italic and not bold:
        sty = '<m:sty m:val="p"/>'
    elif bold and not italic:
        sty = '<m:sty m:val="b"/>'
    elif bold and italic:
        sty = '<m:sty m:val="bi"/>'
    return f'<m:r><m:rPr>{sty}</m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/><w:sz w:val="26"/></w:rPr><m:t>{escape(txt)}</m:t></m:r>'


def mt(txt):
    """Chữ thẳng (operator/hằng số/tên hàm như log, exp, max, Top-K)."""
    return mr(txt, italic=False, bold=False)


def mb(txt):
    """Ký hiệu vector/ma trận in đậm thẳng hoặc nghiêng."""
    return mr(txt, italic=False, bold=True)


def msub(base_xml, sub_xml):
    return f"<m:sSub><m:e>{base_xml}</m:e><m:sub>{sub_xml}</m:sub></m:sSub>"


def msup(base_xml, sup_xml):
    return f"<m:sSup><m:e>{base_xml}</m:e><m:sup>{sup_xml}</m:sup></m:sSup>"


def msubsup(base_xml, sub_xml, sup_xml):
    return f"<m:sSubSup><m:e>{base_xml}</m:e><m:sub>{sub_xml}</m:sub><m:sup>{sup_xml}</m:sup></m:sSubSup>"


def mfrac(num_xml, den_xml):
    return f"<m:f><m:num>{num_xml}</m:num><m:den>{den_xml}</m:den></m:f>"


def msqrt(body_xml):
    return f"<m:rad><m:radPr><m:degHide m:val=\"1\"/></m:radPr><m:deg/><m:e>{body_xml}</m:e></m:rad>"


def mnary(sym, sub_xml, sup_xml, body_xml):
    hide_sup = '<m:supHide m:val="1"/>' if not sup_xml else ""
    return (
        f'<m:nary><m:naryPr><m:chr m:val="{escape(sym)}"/><m:limLoc m:val="undOvr"/>{hide_sup}</m:naryPr>'
        f"<m:sub>{sub_xml}</m:sub><m:sup>{sup_xml}</m:sup><m:e>{body_xml}</m:e></m:nary>"
    )


def mdelim(body_xml, beg="(", end=")"):
    return (
        f'<m:d><m:dPr><m:begChr m:val="{escape(beg)}"/><m:endChr m:val="{escape(end)}"/></m:dPr>'
        f"<m:e>{body_xml}</m:e></m:d>"
    )


def mhat(body_xml, chr_val="\u0302"):
    return f'<m:acc><m:accPr><m:chr m:val="{chr_val}"/></m:accPr><m:e>{body_xml}</m:e></m:acc>'


def add_omml_equation(doc, omath_inner_xml, eq_num=None):
    """Chèn công thức toán học Word Equation (OMML) căn giữa kèm số thứ tự công thức bên phải."""
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl._tbl.tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '  <w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '  <w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        "</w:tblBorders>"
    ))
    row = tbl.rows[0]
    row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    c0, c1 = row.cells[0], row.cells[1]
    c0.width = Cm(13.7)
    c1.width = Cm(1.8)
    c0.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    p0 = c0.paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p0.paragraph_format.first_line_indent = Cm(0)
    p0.paragraph_format.space_before = Pt(2.5)
    p0.paragraph_format.space_after = Pt(2.5)
    omath_el = parse_xml(f"<m:oMathPara {M_NS}><m:oMath>{omath_inner_xml}</m:oMath></m:oMathPara>")
    p0._p.append(omath_el)

    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p1.paragraph_format.first_line_indent = Cm(0)
    p1.paragraph_format.space_before = Pt(2.5)
    p1.paragraph_format.space_after = Pt(2.5)
    if eq_num:
        r1 = p1.add_run(f"({eq_num})")
        set_run_font(r1, "Times New Roman", 13, bold=False)


# ==========================================================================
# HÌNH ẢNH, BẢNG BIỂU, MÃ NGUỒN & CÁC TRƯỜNG MỤC LỤC TỰ ĐỘNG
# ==========================================================================
def add_figure(doc, img_path, caption_text, width_cm=13.8):
    img_path = Path(img_path)
    p_img = doc.add_paragraph(style="Normal")
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.first_line_indent = Cm(0)
    p_img.paragraph_format.space_before = Pt(4)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Cm(width_cm))

    p_cap = doc.add_paragraph(style="chu_thich")
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.first_line_indent = Cm(0)
    rc = p_cap.add_run(caption_text)
    set_run_font(rc, "Times New Roman", 12, italic=True)


def add_styled_table(doc, headers, rows, caption_text, col_widths_cm=None, alignments=None, font_pt=11.5):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False

    tblPr = tbl._tbl.tblPr
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '  <w:top w:val="single" w:sz="6" w:space="0" w:color="1F2937"/>'
        '  <w:left w:val="single" w:sz="6" w:space="0" w:color="1F2937"/>'
        '  <w:bottom w:val="single" w:sz="6" w:space="0" w:color="1F2937"/>'
        '  <w:right w:val="single" w:sz="6" w:space="0" w:color="1F2937"/>'
        '  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="6B7280"/>'
        '  <w:insideV w:val="single" w:sz="4" w:space="0" w:color="6B7280"/>'
        "</w:tblBorders>"
    ))
    tblPr.append(parse_xml(
        f'<w:tblCellMar {nsdecls("w")}>'
        '  <w:top w:w="62" w:type="dxa"/><w:bottom w:w="62" w:type="dxa"/>'
        '  <w:left w:w="85" w:type="dxa"/><w:right w:w="85" w:type="dxa"/>'
        "</w:tblCellMar>"
    ))

    if col_widths_cm is None:
        col_widths_cm = [15.5 / len(headers)] * len(headers)

    hdr_row = tbl.rows[0]
    trPr = hdr_row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    trPr.append(OxmlElement("w:cantSplit"))
    for j, h_text in enumerate(headers):
        cell = hdr_row.cells[j]
        cell.width = Cm(col_widths_cm[j])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="D9E2F3"/>'))
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.line_spacing = 1.05
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(str(h_text))
        set_run_font(r, "Times New Roman", font_pt, bold=True)

    for i, r_data in enumerate(rows):
        row = tbl.rows[i + 1]
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        bg = "F8FAFC" if i % 2 == 1 else None
        for j, val in enumerate(r_data):
            cell = row.cells[j]
            cell.width = Cm(col_widths_cm[j])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if bg:
                cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{bg}"/>'))
            p = cell.paragraphs[0]
            al = alignments[j] if alignments else WD_ALIGN_PARAGRAPH.LEFT
            p.alignment = al
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.line_spacing = 1.1
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            if i == len(rows) - 1:
                p.paragraph_format.keep_with_next = True
            s_val = str(val)
            is_bold = s_val.startswith("**") and s_val.endswith("**")
            if is_bold:
                s_val = s_val[2:-2]
            r = p.add_run(s_val)
            set_run_font(r, "Times New Roman", font_pt, bold=is_bold)

    p_cap = doc.add_paragraph(style="bang")
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.first_line_indent = Cm(0)
    rc = p_cap.add_run(caption_text)
    set_run_font(rc, "Times New Roman", 12, italic=True)


def add_code_box(doc, title, code_text):
    if title:
        pt = doc.add_paragraph(style="Normal")
        pt.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pt.paragraph_format.first_line_indent = Cm(0)
        pt.paragraph_format.space_before = Pt(6)
        pt.paragraph_format.space_after = Pt(2)
        pt.paragraph_format.keep_with_next = True
        rt = pt.add_run(title)
        set_run_font(rt, "Times New Roman", 12.5, bold=True, italic=True, color=NAVY)

    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tblPr = tbl._tbl.tblPr
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '  <w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '  <w:left w:val="single" w:sz="14" w:space="0" w:color="1E4E79"/>'
        '  <w:bottom w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '  <w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        "</w:tblBorders>"
    ))
    tblPr.append(parse_xml(
        f'<w:tblCellMar {nsdecls("w")}>'
        '  <w:top w:w="90" w:type="dxa"/><w:bottom w:w="90" w:type="dxa"/>'
        '  <w:left w:w="140" w:type="dxa"/><w:right w:w="120" w:type="dxa"/>'
        "</w:tblCellMar>"
    ))
    cell = tbl.rows[0].cells[0]
    cell.width = Cm(15.5)
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="F6F8FA"/>'))
    lines = code_text.strip("\n").split("\n")
    for idx, line in enumerate(lines):
        p = cell.paragraphs[0] if idx == 0 else cell.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.line_spacing = 1.08
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(line if line else " ")
        set_run_font(r, "Consolas", 9.5, bold=False)

    sp = doc.add_paragraph(style="Normal")
    sp.paragraph_format.space_after = Pt(3)
    sp.paragraph_format.first_line_indent = Cm(0)


def _insert_field(p, instr_str, placeholder):
    r = p.add_run()
    set_run_font(r, "Times New Roman", 13)
    fld1 = OxmlElement("w:fldChar"); fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve"); instr.text = instr_str
    fld2 = OxmlElement("w:fldChar"); fld2.set(qn("w:fldCharType"), "separate")
    fld3 = OxmlElement("w:fldChar"); fld3.set(qn("w:fldCharType"), "end")
    t = OxmlElement("w:t"); t.text = placeholder
    r._r.append(fld1); r._r.append(instr); r._r.append(fld2); r._r.append(t); r._r.append(fld3)


def add_toc_and_lists(doc):
    """Tạo trang MỤC LỤC, trang DANH MỤC HÌNH ẢNH và trang DANH MỤC BẢNG BIỂU giống hệt mẫu BTL_TTNT."""
    add_unnumbered_title(doc, "MỤC LỤC", page_break=True)
    p_toc = doc.add_paragraph(style="Normal")
    p_toc.paragraph_format.first_line_indent = Cm(0)
    _insert_field(p_toc, ' TOC \\o "1-3" \\h \\z \\u ', "Mục lục tự động.")

    add_chapter(doc, "DANH MỤC HÌNH ẢNH", page_break=True)
    p_tof = doc.add_paragraph(style="Normal")
    p_tof.paragraph_format.first_line_indent = Cm(0)
    _insert_field(p_tof, ' TOC \\h \\z \\t "chu_thich,1" \\c ', "Danh mục hình ảnh tự động.")

    add_chapter(doc, "DANH MỤC BẢNG BIỂU", page_break=True)
    p_tot = doc.add_paragraph(style="Normal")
    p_tot.paragraph_format.first_line_indent = Cm(0)
    _insert_field(p_tot, ' TOC \\h \\z \\t "bang,1" \\c ', "Danh mục bảng biểu tự động.")
