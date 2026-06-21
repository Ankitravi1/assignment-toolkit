# -*- coding: utf-8 -*-
"""
docx_reader.py — extract plain text from .docx and .pdf for the review/humanize flows.

  read_docx(path) -> str
  read_pdf(path)  -> str
  read_any(path)  -> str   (dispatch by extension)

Requires: python-docx (for .docx), PyMuPDF / fitz (for .pdf).
Each dependency is imported lazily so you only need the one you use.
"""

import os


def read_docx(path):
    import docx
    d = docx.Document(path)
    parts = []
    for p in d.paragraphs:
        if p.text.strip():
            parts.append(p.text)
    for t in d.tables:
        for row in t.rows:
            cells = [c.text.strip() for c in row.cells]
            if any(cells):
                parts.append(" | ".join(cells))
    return "\n".join(parts)


def read_pdf(path):
    import fitz  # PyMuPDF
    text = []
    with fitz.open(path) as doc:
        for page in doc:
            text.append(page.get_text())
    return "\n".join(text)


def read_any(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".docx":
        return read_docx(path)
    if ext == ".pdf":
        return read_pdf(path)
    raise ValueError("Unsupported file type: " + ext + " (expected .docx or .pdf)")


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print("usage: python docx_reader.py <file.docx|file.pdf>")
        raise SystemExit(1)
    print(read_any(sys.argv[1]))
