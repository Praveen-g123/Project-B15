"""Small python-docx helper layer shared by every document generator.
Formatting rule set: Times New Roman 12 body, 14 bold headings, 1.5 line spacing, justified, numbered captions, page numbers."""
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

FONT = "Times New Roman"


def set_font(run, size=12, bold=None, italic=None, name=FONT, color=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color:
        run.font.color.rgb = RGBColor(*color)


def fld(paragraph, instr, size=12, placeholder="1"):
    """Insert a complex field (PAGE, SEQ ..., TOC ...)."""
    r = paragraph.add_run()
    set_font(r, size)
    for kind, text in (("begin", None), (None, instr), ("separate", None), (None, placeholder), ("end", None)):
        if kind:
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), kind); r._r.append(e)
        elif text == instr:
            e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = f" {instr} "; r._r.append(e)
        else:
            e = OxmlElement("w:t"); e.text = text; r._r.append(e)
    return r


def shade(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    s = OxmlElement("w:shd"); s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), hex_fill); tcPr.append(s)


class Doc:
    def __init__(self, chapter_numbers=False, margins=(1.0, 1.0, 1.25, 1.0)):
        self.d = Document()
        self.chapter_numbers = chapter_numbers
        self.h1n = 0; self.h2n = 0; self.fig = 0; self.tab = 0; self.number_h2 = True
        s = self.d.sections[0]
        s.page_width, s.page_height = Inches(8.27), Inches(11.69)  # A4
        s.top_margin, s.bottom_margin, s.left_margin, s.right_margin = [Inches(m) for m in margins]
        st = self.d.styles
        n = st["Normal"]; n.font.name = FONT; n.font.size = Pt(12); n._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        pf = n.paragraph_format; pf.line_spacing = 1.5; pf.space_after = Pt(6); pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        for name, size, bold, italic in (("Heading 1", 14, True, False), ("Heading 2", 13, True, False), ("Heading 3", 12, True, True)):
            h = st[name]; h.font.name = FONT; h.font.size = Pt(size); h.font.bold = bold; h.font.italic = italic
            h.font.color.rgb = RGBColor(0, 0, 0); h._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
            h._element.rPr.rFonts.set(qn("w:ascii"), FONT); h._element.rPr.rFonts.set(qn("w:hAnsi"), FONT)
            h.paragraph_format.space_before = Pt(14 if name == "Heading 1" else 10); h.paragraph_format.space_after = Pt(6)
            h.paragraph_format.keep_with_next = True; h.paragraph_format.line_spacing = 1.5
            h.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        c = st["Caption"]; c.font.name = FONT; c.font.size = Pt(11); c.font.bold = True; c.font.italic = False
        c.font.color.rgb = RGBColor(0, 0, 0); c.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        c.paragraph_format.space_after = Pt(10); c.paragraph_format.line_spacing = 1.15
        self.footer_page_numbers(s)

    # ---- layout helpers
    def footer_page_numbers(self, section, fmt=None):
        section.footer.is_linked_to_previous = False
        p = section.footer.paragraphs[0]
        for r in list(p.runs):
            r._r.getparent().remove(r._r)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        fld(p, "PAGE", 11)
        if fmt:
            pg = section._sectPr.find(qn("w:pgNumType"))
            if pg is None:
                pg = OxmlElement("w:pgNumType")
                anchor = section._sectPr.find(qn("w:cols"))
                if anchor is None:
                    anchor = section._sectPr.find(qn("w:pgMar"))
                    anchor.addnext(pg)
                else:
                    anchor.addprevious(pg)
            pg.set(qn("w:fmt"), fmt)

    def new_section(self, fmt="decimal", start=1):
        s = self.d.add_section(WD_SECTION.NEW_PAGE)
        self.footer_page_numbers(s, fmt)
        pg = s._sectPr.find(qn("w:pgNumType"))
        pg.set(qn("w:start"), str(start))
        s.different_first_page_header_footer = False
        return s

    def pagebreak(self):
        self.d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    def _runs(self, p, text, size=12, bold=False, italic=False):
        """Supports **bold** and *italic* inline markup."""
        for tok in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", text):
            if not tok:
                continue
            if tok.startswith("**"):
                set_font(p.add_run(tok[2:-2]), size, True, italic)
            elif tok.startswith("*"):
                set_font(p.add_run(tok[1:-1]), size, bold, True)
            else:
                set_font(p.add_run(tok), size, bold, italic)

    # ---- text blocks
    def para(self, text, align=None, size=12, bold=False, italic=False, space_after=None, spacing=None, indent=None, keep=False):
        p = self.d.add_paragraph()
        self._runs(p, text, size, bold, italic)
        if align == "center":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif align == "left":
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        elif align == "right":
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        if space_after is not None:
            p.paragraph_format.space_after = Pt(space_after)
        if spacing:
            p.paragraph_format.line_spacing = spacing
        if indent:
            p.paragraph_format.left_indent = Inches(indent)
        if keep:
            p.paragraph_format.keep_with_next = True
        return p

    def h1(self, text, numbered=None, newpage=True):
        numbered = self.chapter_numbers if numbered is None else numbered
        if numbered:
            self.h1n += 1; self.h2n = 0
            text = f"CHAPTER {self.h1n}   {text.upper()}"
        if newpage:
            self.d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        h = self.d.add_heading(text, 1)
        h.alignment = WD_ALIGN_PARAGRAPH.CENTER if numbered else WD_ALIGN_PARAGRAPH.LEFT
        return h

    def h2(self, text, number=True):
        number = number and self.number_h2
        if self.chapter_numbers and number:
            self.h2n += 1
            text = f"{self.h1n}.{self.h2n}  {text}"
        elif not self.chapter_numbers and number:
            self.h2n += 1
            text = f"{self.h1n}.{self.h2n}  {text}"
        return self.d.add_heading(text, 2)

    def h3(self, text):
        return self.d.add_heading(text, 3)

    def h1_plain(self, text, newpage=True, center=True):
        """Unnumbered heading that still appears in the table of contents (references, appendices)."""
        if newpage:
            self.d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        h = self.d.add_heading(text, 1)
        h.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
        return h

    def numbered_h1(self, text):
        """Heading for standalone documents: '1. Title'."""
        self.h1n += 1; self.h2n = 0
        h = self.d.add_heading(f"{self.h1n}. {text}", 1)
        return h

    def bullets(self, items, style="List Bullet"):
        for it in items:
            p = self.d.add_paragraph(style=style)
            self._runs(p, it)
            p.paragraph_format.line_spacing = 1.5
            p.paragraph_format.space_after = Pt(3)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    def numbered(self, items):
        for i, it in enumerate(items, 1):
            p = self.d.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.4); p.paragraph_format.first_line_indent = Inches(-0.3)
            p.paragraph_format.space_after = Pt(3)
            self._runs(p, f"{i}.  " + it)

    def code(self, text, size=8.5):
        for line in text.rstrip("\n").split("\n"):
            p = self.d.add_paragraph()
            p.paragraph_format.line_spacing = 1.0; p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.left_indent = Inches(0.1); p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(line.replace("\t", "    ") or " ")
            set_font(r, size, name="Courier New")
        self.d.add_paragraph().paragraph_format.space_after = Pt(2)

    # ---- captions, figures, tables
    def _caption(self, label, text, kind):
        p = self.d.add_paragraph(style="Caption")
        set_font(p.add_run(f"{label} "), 11, True)
        n = self.fig if kind == "Figure" else self.tab
        fld(p, f"SEQ {kind} \\* ARABIC", 11, str(n))
        set_font(p.add_run(f". {text}"), 11, True)
        return p

    def figure(self, path, caption, width=6.0):
        path = Path(path)
        assert path.exists(), f"missing image {path}"
        self.fig += 1
        p = self.d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True; p.paragraph_format.line_spacing = 1.0
        p.add_run().add_picture(str(path), width=Inches(width))
        self._caption("Figure", caption, "Figure")

    def table(self, caption, headers, rows, widths=None, size=10):
        self.tab += 1
        cap = self._caption("Table", caption, "Table")
        cap.paragraph_format.keep_with_next = True
        t = self.d.add_table(rows=1, cols=len(headers)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, h in enumerate(headers):
            c = t.rows[0].cells[i]; c.text = ""
            pr = c.paragraphs[0]; pr.alignment = WD_ALIGN_PARAGRAPH.CENTER; pr.paragraph_format.line_spacing = 1.0
            set_font(pr.add_run(h), size, True); shade(c, "D9E2F3")
        for row in rows:
            cells = t.add_row().cells
            for i, v in enumerate(row):
                cells[i].text = ""
                pr = cells[i].paragraphs[0]; pr.paragraph_format.line_spacing = 1.0; pr.paragraph_format.space_after = Pt(1)
                pr.alignment = WD_ALIGN_PARAGRAPH.LEFT
                self._runs(pr, str(v), size)
        if widths:
            for row in t.rows:
                for i, w in enumerate(widths):
                    row.cells[i].width = Inches(w)
        self.d.add_paragraph().paragraph_format.space_after = Pt(4)
        return t

    def toc(self, title, instr):
        p = self.d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_font(p.add_run(title), 14, True)
        q = self.d.add_paragraph(); q.paragraph_format.line_spacing = 1.15
        fld(q, instr, 12, "Right-click and choose Update Field to build this list.")

    def title_block(self, lines):
        for text, size, bold, space in lines:
            self.para(text, "center", size, bold, space_after=space, spacing=1.15)

    def render(self, blocks):
        """blocks: list of tuples understood by the content modules."""
        for b in blocks:
            k = b[0]
            if k == "h1":
                self.numbered_h1(b[1]) if not self.chapter_numbers else self.h1(b[1])
            elif k == "h2":
                self.h2(b[1])
            elif k == "h3":
                self.h3(b[1])
            elif k == "p":
                self.para(b[1])
            elif k == "eq":
                self.para(b[1], "center", 11, italic=True, space_after=6)
            elif k == "b":
                self.bullets(b[1])
            elif k == "n":
                self.numbered(b[1])
            elif k == "t":
                self.table(b[1], b[2], b[3], b[4] if len(b) > 4 else None)
            elif k == "f":
                self.figure(b[1], b[2], b[3] if len(b) > 3 else 6.0)
            elif k == "code":
                self.code(b[1])
            elif k == "pb":
                self.pagebreak()
            else:
                raise ValueError(k)

    def save(self, path):
        self.d.save(str(path))


def _finalize(docx_path, pdf_path=None, update_fields=True):
    """Open in Word via COM: update TOC / caption fields, save, optionally export PDF, return page count."""
    import shutil, tempfile, uuid
    import win32com.client
    import pythoncom
    pythoncom.CoInitialize()
    # work on a uniquely named temp copy: avoids ~$ owner-file / lock conflicts with other Word sessions
    real = Path(docx_path).resolve()
    tmpdir = Path(tempfile.gettempdir()) / "mq_word"; tmpdir.mkdir(exist_ok=True)
    tmp = tmpdir / f"{uuid.uuid4().hex[:8]}.docx"
    shutil.copy2(real, tmp)
    docx_path = tmp
    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False; word.DisplayAlerts = 0
    try:
        doc = word.Documents.Open(str(Path(docx_path).resolve()))
        if update_fields:
            for _ in range(2):
                doc.Fields.Update()
                for toc in doc.TablesOfContents:
                    toc.Update()
                for tof in doc.TablesOfFigures:
                    tof.Update()
        doc.Repaginate()
        pages = doc.ComputeStatistics(2)
        if update_fields:
            doc.Save()
        if pdf_path:
            doc.ExportAsFixedFormat(str(Path(pdf_path).resolve()), 17)
        doc.Close(False)
        if update_fields:
            shutil.copy2(tmp, real)
        return pages
    finally:
        word.Quit()


def finalize_with_word(docx_path, pdf_path=None, update_fields=True, attempts=4):
    """Word COM is occasionally busy right after a previous run; retry a few times."""
    import time
    last = None
    for i in range(attempts):
        try:
            return _finalize(docx_path, pdf_path, update_fields)
        except Exception as e:  # noqa: BLE001
            last = e
            print("Word automation retry", i + 1, type(e).__name__)
            time.sleep(6)
    raise last
