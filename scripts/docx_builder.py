# -*- coding: utf-8 -*-
"""
docx_builder.py — reusable, subject-agnostic DOCX builder.

Turns a small markdown subset into a cleanly formatted .docx:
  # Heading            -> section heading  (bold, 13pt)
  ## Heading           -> heading          (bold, 12pt)
  ### Heading          -> sub-heading      (bold, 12pt)
  - item  /  • item    -> bullet           (justified)
  ```                  -> code block       (monospace, Consolas 10pt)  [fence]
  | a | b |            -> table            (first row bold; needs a |---| separator row)
  plain text           -> body paragraph   (justified)

Cover page is driven by a profile dict so NO personal data lives in this file.
Also cleans document metadata on save and exposes a stray-character scan.

Requires: python-docx  (pip install python-docx)
"""

from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

BODY_FONT = "Times New Roman"
CODE_FONT = "Consolas"
BODY_SIZE = 12
CODE_SIZE = 10

# Characters allowed beyond ASCII (math/typography); anything else is flagged.
_ALLOWED_NON_ASCII = set("←→—–…•“”‘’−×÷≤≥≠°∩∪∈≈√±·")


def _set_run(run, name=BODY_FONT, size=BODY_SIZE, bold=False):
    run.bold = bold
    run.font.name = name
    run.font.size = Pt(size)
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = rpr.makeelement(qn("w:rFonts"), {})
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), name)
    rfonts.set(qn("w:hAnsi"), name)


class DocxBuilder:
    def __init__(self, base_font=BODY_FONT, base_size=BODY_SIZE):
        self.doc = Document()
        normal = self.doc.styles["Normal"]
        normal.font.name = base_font
        normal.font.size = Pt(base_size)

    # --- primitives -------------------------------------------------------
    def heading(self, text, size=BODY_SIZE, center=False, space_before=8, space_after=2):
        p = self.doc.add_paragraph()
        if center:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        _set_run(p.add_run(text), bold=True, size=size)
        return p

    def body(self, text, justify=True, space_after=6):
        p = self.doc.add_paragraph()
        if justify:
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(space_after)
        _set_run(p.add_run(text))
        return p

    def bullet(self, text):
        p = self.doc.add_paragraph(style="List Paragraph")
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Pt(18)
        p.paragraph_format.space_after = Pt(2)
        _set_run(p.add_run("•  " + text))
        return p

    def code_block(self, lines):
        for ln in lines:
            p = self.doc.add_paragraph()
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.left_indent = Pt(18)
            _set_run(p.add_run(ln if ln else ""), name=CODE_FONT, size=CODE_SIZE)

    def comp_table(self, rows):
        if not rows:
            return
        t = self.doc.add_table(rows=0, cols=len(rows[0]))
        t.style = "Table Grid"
        for ri, row in enumerate(rows):
            cells = t.add_row().cells
            for ci, val in enumerate(row):
                cells[ci].text = ""
                _set_run(cells[ci].paragraphs[0].add_run(str(val)), bold=(ri == 0), size=11)
        return t

    def blank(self):
        self.doc.add_paragraph()

    # --- cover ------------------------------------------------------------
    def cover(self, profile):
        """profile: dict with title + a 'fields' list of (label, value) pairs."""
        self.heading(profile.get("title", "Assignment"), size=14, center=True, space_before=0)
        self.blank()
        fields = profile.get("fields", [])
        if fields:
            t = self.doc.add_table(rows=0, cols=2)
            t.style = "Table Grid"
            for label, value in fields:
                c = t.add_row().cells
                c[0].text = ""
                _set_run(c[0].paragraphs[0].add_run(str(label)), bold=True)
                c[1].text = ""
                _set_run(c[1].paragraphs[0].add_run(str(value)))
        self.blank()

    # --- markdown-subset renderer ----------------------------------------
    def render_markdown(self, md):
        """Render the supported markdown subset into the document."""
        lines = md.replace("\r\n", "\n").split("\n")
        i = 0
        while i < len(lines):
            line = lines[i]
            stripped = line.strip()

            # fenced code block
            if stripped.startswith("```"):
                code, i = [], i + 1
                while i < len(lines) and not lines[i].strip().startswith("```"):
                    code.append(lines[i])
                    i += 1
                self.code_block(code)
                i += 1  # skip closing fence
                continue

            # table: a |...| row followed by a |---| separator row
            if stripped.startswith("|") and i + 1 < len(lines) and set(lines[i + 1].strip()) <= set("|-: "):
                rows = []
                while i < len(lines) and lines[i].strip().startswith("|"):
                    cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                    if set("".join(cells)) <= set("-: "):  # separator row -> skip
                        i += 1
                        continue
                    rows.append(cells)
                    i += 1
                self.comp_table(rows)
                self.blank()
                continue

            if not stripped:
                i += 1
                continue

            if stripped.startswith("### "):
                self.heading(stripped[4:].strip(), size=12, space_before=4)
            elif stripped.startswith("## "):
                self.heading(stripped[3:].strip(), size=12, space_before=6)
            elif stripped.startswith("# "):
                self.heading(stripped[2:].strip(), size=13, space_before=8)
            elif stripped[:2] in ("- ", "• ") or stripped.startswith("* "):
                self.bullet(stripped[2:].strip())
            else:
                self.body(stripped)
            i += 1

    # --- save + verify ----------------------------------------------------
    def save(self, path, author="", title="", subject=""):
        cp = self.doc.core_properties
        cp.author = author
        cp.last_modified_by = author
        cp.title = title
        cp.subject = subject
        cp.comments = ""
        cp.keywords = ""
        cp.category = ""
        self.doc.save(path)

    def scan_stray_chars(self):
        """Return {char: [paragraph_indexes]} for unexpected non-ASCII chars."""
        import unicodedata
        flagged = {}
        for idx, p in enumerate(self.doc.paragraphs):
            for ch in p.text:
                if ord(ch) > 127 and ch not in _ALLOWED_NON_ASCII:
                    flagged.setdefault(ch + " (" + unicodedata.name(ch, "?") + ")", []).append(idx)
        return flagged
