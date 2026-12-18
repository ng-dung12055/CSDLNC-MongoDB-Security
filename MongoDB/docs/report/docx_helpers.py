"""Helpers to edit the SecureHR Word report in place while keeping its formatting.

New tables/code blocks are cloned from existing ones so borders, shading, fonts and
cell margins match the original document exactly.
"""
import copy
import re
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Cm
from docx.text.paragraph import Paragraph
from docx.table import Table

FONT = "Times New Roman"


def vn(value, digits=2):
    """Vietnamese number format: thousands '.', decimal ','."""
    if value is None:
        return "—"
    text = f"{value:,.{digits}f}"
    return text.replace(",", "§").replace(".", ",").replace("§", ".")


def pct(value, digits=2, sign=False):
    s = vn(value, digits)
    if sign and value is not None and value > 0:
        s = "+" + s
    return s + "%"


SUPERSCRIPT = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")


def p_value(p):
    if p < 0.001:
        mantissa, exponent = f"{p:.2e}".split("e")
        return f"{mantissa.replace('.', ',')}·10{str(int(exponent)).translate(SUPERSCRIPT)}"
    return vn(p, 3)


def _ppr(p):
    ppr = p.find(qn("w:pPr"))
    if ppr is None:
        ppr = OxmlElement("w:pPr")
        p.insert(0, ppr)
    return ppr


def _keep_next(p):
    ppr = _ppr(p)
    if ppr.find(qn("w:keepNext")) is None:
        el = OxmlElement("w:keepNext")
        style = ppr.find(qn("w:pStyle"))
        (style.addnext(el) if style is not None else ppr.insert(0, el))


def _set_spacing(p, before=None, after=None):
    ppr = _ppr(p)
    spacing = ppr.find(qn("w:spacing"))
    if spacing is None:
        spacing = OxmlElement("w:spacing")
        anchor = ppr.find(qn("w:keepNext")) if ppr.find(qn("w:keepNext")) is not None else ppr.find(qn("w:pStyle"))
        (anchor.addnext(spacing) if anchor is not None else ppr.insert(0, spacing))
    if before is not None:
        spacing.set(qn("w:before"), str(before))
    if after is not None:
        spacing.set(qn("w:after"), str(after))


class Writer:
    """Inserts content sequentially after a cursor element."""

    def __init__(self, doc):
        self.doc = doc
        self.cursor = None
        tables = doc.tables
        self.tpl_table = next(t for t in tables if t.rows[0].cells[0].text.startswith("So sánh"))._tbl
        self.tpl_code = next(t for t in tables if "requireTLS" in t.rows[0].cells[0].text)._tbl
        paragraphs = doc.paragraphs
        self.tpl_caption = next(p for p in paragraphs if p.text.startswith("Bảng 5.9"))._p
        self.tpl_example = next(p for p in paragraphs if p.text.startswith("Ví dụ 3.1"))._p
        self.tpl_body = next(p for p in paragraphs if p.text.startswith("Trên 16 tổ hợp"))._p
        self.tpl_bullet = next(p for p in paragraphs if p.text.startswith("Benchmark chỉ chạy"))._p
        self.tpl_h1 = next(p for p in paragraphs if p.text.startswith("CHƯƠNG 5."))._p
        self.tpl_h2 = next(p for p in paragraphs if p.text.startswith("5.9. "))._p
        self.tpl_h3 = next(p for p in paragraphs if p.text.startswith("1.3.1."))._p
        self.tpl_image = next(p for p in paragraphs if p._p.xpath(".//pic:pic"))._p
        self.tpl_number = next(p for p in paragraphs if p.style.name == "List Number")._p

    # ---------- positioning ----------
    def after(self, element):
        self.cursor = element._p if isinstance(element, Paragraph) else (element._tbl if isinstance(element, Table) else element)
        return self

    def before(self, element):
        el = element._p if isinstance(element, Paragraph) else element
        prev = el.getprevious()
        self.cursor = prev
        return self

    def _insert(self, el):
        if el.tag == qn("w:p") and self.cursor is not None and self.cursor.tag == qn("w:tbl"):
            _set_spacing(el, before=160)
        self.cursor.addnext(el)
        self.cursor = el
        return el

    # ---------- paragraphs ----------
    def _clone_para(self, template, text, *, bold=None, italic=None):
        p = copy.deepcopy(template)
        for child in list(p):
            if child.tag != qn("w:pPr"):
                p.remove(child)
        for attr in ("{http://schemas.microsoft.com/office/word/2010/wordml}paraId", "{http://schemas.microsoft.com/office/word/2010/wordml}textId"):
            if attr in p.attrib:
                del p.attrib[attr]
        template_run = template.find(qn("w:r"))
        self._add_runs(p, template_run, text, bold=bold, italic=italic)
        return p

    @staticmethod
    def _add_runs(p, template_run, text, *, bold=None, italic=None):
        """Supports **bold** and *italic* inline markup."""
        tokens = re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", text)
        for token in tokens:
            if not token:
                continue
            run_bold, run_italic, value = bold, italic, token
            if token.startswith("**") and token.endswith("**"):
                run_bold, value = True, token[2:-2]
            elif token.startswith("*") and token.endswith("*") and len(token) > 1:
                run_italic, value = True, token[1:-1]
            r = OxmlElement("w:r")
            rpr = copy.deepcopy(template_run.find(qn("w:rPr"))) if template_run is not None and template_run.find(qn("w:rPr")) is not None else OxmlElement("w:rPr")
            if rpr.find(qn("w:rFonts")) is None:
                fonts = OxmlElement("w:rFonts")
                for key in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
                    fonts.set(qn(key), FONT)
                rpr.insert(0, fonts)
            for tag, flag in (("w:b", run_bold), ("w:i", run_italic)):
                existing = rpr.find(qn(tag))
                if flag is True and existing is None:
                    el = OxmlElement(tag)
                    fonts = rpr.find(qn("w:rFonts"))
                    (fonts.addnext(el) if fonts is not None else rpr.insert(0, el))
                elif flag is False and existing is not None:
                    rpr.remove(existing)
            r.append(rpr)
            t = OxmlElement("w:t")
            t.set(qn("xml:space"), "preserve")
            t.text = value
            r.append(t)
            p.append(r)

    def h1(self, text):
        return self._insert(self._clone_para(self.tpl_h1, text))

    def h2(self, text):
        return self._insert(self._clone_para(self.tpl_h2, text))

    def h3(self, text):
        return self._insert(self._clone_para(self.tpl_h3, text))

    def para(self, text):
        return self._insert(self._clone_para(self.tpl_body, text))

    def bullet(self, text):
        return self._insert(self._clone_para(self.tpl_bullet, text))

    def bullets(self, items):
        for item in items:
            self.bullet(item)

    def caption(self, text, keep_next=True):
        p = self._clone_para(self.tpl_caption, text)
        if keep_next and text.startswith("Bảng"):
            _keep_next(p)
        return self._insert(p)

    def example(self, text):
        p = self._clone_para(self.tpl_example, text)
        _keep_next(p)
        _set_spacing(p, before=120)
        return self._insert(p)

    # ---------- figures ----------
    def image(self, path, width_cm=16.0):
        p = copy.deepcopy(self.tpl_image)
        for child in list(p):
            if child.tag != qn("w:pPr"):
                p.remove(child)
        _keep_next(p)
        self._insert(p)
        paragraph = Paragraph(p, self.doc._body)
        paragraph.add_run().add_picture(str(path), width=Cm(width_cm))
        return p

    def figure(self, path, caption, width_cm=16.0):
        self.image(path, width_cm)
        return self.caption(caption)

    # ---------- tables ----------
    def table(self, headers, rows, widths=None, align=None):
        """widths: column widths in dxa (sum ~ 9071). align: list of 'left'/'center'."""
        n = len(headers)
        widths = widths or [9071 // n] * n
        tpl = self.tpl_table
        tbl = OxmlElement("w:tbl")
        tbl.append(copy.deepcopy(tpl.find(qn("w:tblPr"))))
        grid = OxmlElement("w:tblGrid")
        for w in widths:
            col = OxmlElement("w:gridCol")
            col.set(qn("w:w"), str(w))
            grid.append(col)
        tbl.append(grid)
        tpl_rows = tpl.findall(qn("w:tr"))
        header_tpl, body_tpl = tpl_rows[0], tpl_rows[1]

        def build_row(template_row, values, header):
            tr = OxmlElement("w:tr")
            for child in template_row:
                if child.tag in (qn("w:tblPrEx"), qn("w:trPr")):
                    tr.append(copy.deepcopy(child))
            cells = template_row.findall(qn("w:tc"))
            for index, value in enumerate(values):
                tc_tpl = cells[0] if index == 0 else cells[min(1, len(cells) - 1)]
                tc = copy.deepcopy(tc_tpl)
                tc.find(qn("w:tcPr")).find(qn("w:tcW")).set(qn("w:w"), str(widths[index]))
                for p in tc.findall(qn("w:p"))[1:]:
                    tc.remove(p)
                p = tc.find(qn("w:p"))
                run_tpl = copy.deepcopy(p.find(qn("w:r")))
                for child in list(p):
                    if child.tag != qn("w:pPr"):
                        p.remove(child)
                ppr = p.find(qn("w:pPr"))
                if align and not header and ppr is not None:
                    jc = ppr.find(qn("w:jc"))
                    if jc is None:
                        jc = OxmlElement("w:jc")
                        ppr.append(jc)
                    jc.set(qn("w:val"), align[index])
                self._add_runs(p, run_tpl, str(value), bold=True if header else None)
                tr.append(tc)
            return tr

        tbl.append(build_row(header_tpl, headers, True))
        for row in rows:
            tbl.append(build_row(body_tpl, row, False))
        return self._insert(tbl)

    def code(self, lines):
        tbl = copy.deepcopy(self.tpl_code)
        p = tbl.find(".//" + qn("w:p"))
        run_tpl = copy.deepcopy(p.find(qn("w:r")))
        for child in list(p):
            if child.tag != qn("w:pPr"):
                p.remove(child)
        for index, line in enumerate(lines):
            r = copy.deepcopy(run_tpl)
            for child in list(r):
                if child.tag != qn("w:rPr"):
                    r.remove(child)
            if index:
                r.append(OxmlElement("w:br"))
            t = OxmlElement("w:t")
            t.set(qn("xml:space"), "preserve")
            t.text = line
            r.append(t)
            p.append(r)
        return self._insert(tbl)


# ---------- editing existing content ----------
def find_para(doc, prefix, style=None):
    for p in doc.paragraphs:
        if p.text.startswith(prefix) and (style is None or p.style.name == style):
            return p
    raise KeyError(prefix)


def set_text(paragraph, text):
    """Replace paragraph text keeping the first run's formatting."""
    runs = paragraph._p.findall(qn("w:r"))
    template = copy.deepcopy(runs[0]) if runs else None
    for r in runs:
        paragraph._p.remove(r)
    Writer._add_runs(paragraph._p, template, text)


def replace_in_para(paragraph, old, new):
    if old not in paragraph.text:
        raise KeyError(old[:60])
    set_text(paragraph, paragraph.text.replace(old, new))


def find_table(doc, first_cell_text, contains=None):
    for t in doc.tables:
        if t.rows[0].cells[0].text.strip() == first_cell_text and (contains is None or contains in "".join(c.text for c in t._cells)):
            return t
    raise KeyError(first_cell_text)


def append_rows(table, rows):
    """Clone the last row for each new row and fill its cells."""
    template = table.rows[-1]._tr
    for values in rows:
        tr = copy.deepcopy(template)
        for tc, value in zip(tr.findall(qn("w:tc")), values):
            p = tc.find(qn("w:p"))
            for extra in tc.findall(qn("w:p"))[1:]:
                tc.remove(extra)
            runs = p.findall(qn("w:r"))
            run_tpl = copy.deepcopy(runs[0]) if runs else None
            for r in runs:
                p.remove(r)
            Writer._add_runs(p, run_tpl, str(value))
        table._tbl.append(tr)
        template = tr


def set_cell(table, row, col, text):
    cell = table.rows[row].cells[col]
    set_text(cell.paragraphs[0], text)


def insert_toc(paragraph):
    """Turn a paragraph into a Word TOC field (levels 1-3); Word fills it on open/update."""
    p = paragraph._p
    template = p.find(qn("w:r"))
    for r in p.findall(qn("w:r")):
        p.remove(r)

    def run(child):
        r = OxmlElement("w:r")
        if template is not None and template.find(qn("w:rPr")) is not None:
            r.append(copy.deepcopy(template.find(qn("w:rPr"))))
        r.append(child)
        p.append(r)

    begin = OxmlElement("w:fldChar"); begin.set(qn("w:fldCharType"), "begin"); run(begin)
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve"); instr.text = ' TOC \\o "1-3" \\h \\z \\u '; run(instr)
    sep = OxmlElement("w:fldChar"); sep.set(qn("w:fldCharType"), "separate"); run(sep)
    t = OxmlElement("w:t"); t.text = "Nhấn chuột phải → Update Field để cập nhật mục lục."; run(t)
    end = OxmlElement("w:fldChar"); end.set(qn("w:fldCharType"), "end"); run(end)
