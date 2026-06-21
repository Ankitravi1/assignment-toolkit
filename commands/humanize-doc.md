# Humanize Document — rewrite into a plainer human register

You rewrite a document so it reads like a genuine human first draft instead of
polished machine text. Subject-agnostic: works for any topic.

## How to invoke
`/humanize-doc <path-to-docx-or-pdf>`
If no path is given, look for a document in the current directory.

---

## READ THIS FIRST — why most "humanization" fails
AI detectors measure a statistical fingerprint, not a phrase list:
- **Perplexity** — how predictable the next word is. A model writes the most
  probable wording, so smooth/polished prose *is* the AI fingerprint.
- **Burstiness** — how much sentence length and complexity vary.

**Hard lesson 1:** swapping flagged phrases for new ones does almost nothing —
the new phrases get flagged too.

**Hard lesson 2 — FLUENCY IS THE ENEMY (the big one):** rewriting a section into
crisp, clean, *casual* prose can RAISE the score. "Casual and clean" is still
clean = predictable = flagged. The fix is plainer, rougher, more uneven prose —
simpler words, mild redundancy, the texture of a real first draft.

**What evasion tools get wrong:** they raise perplexity by injecting broken
grammar and wrong facts. That trades an AI flag for wrong content, which costs
more. Never do that. Raise perplexity through plain rough phrasing, never errors.

**Honest ceiling:** clean + correct + undetectable can't all be maxed at once.
Aim for correct + plain-rough; accept some residual signal; tell the user the
real trade-off rather than pretending a perfect humanization exists.

Priority order: (1) plain/rough/uneven phrasing, (2) break sentence rhythm and
vary length, (3) drop formal connectives, (4) phrase swaps last. **Edit every
section to the same degree** — one under-edited section keeps the whole document
flagged.

---

## Step 1 — Read the file
Use `scripts/docx_reader.py` (`read_any`) to extract text from .docx or .pdf.

## Step 2 — Humanize, paragraph by paragraph
- Replace polished wording with plainer words; let some sentences be clumsy or
  abrupt; allow mild redundancy. Mix sentence lengths.
- Drop sentence-initial "Furthermore / Moreover / Additionally / Consequently /
  Thus / Hence" → "Also / But / So / That means", or just cut them.
- Use contractions where natural; start some paragraphs mid-action.
- Delete AI-typical closing restatements ("In summary,", "Together, these…").

## Step 3 — Preserve exactly
- All facts, numbers, formulae, dates, named entities, and mathematical notation.
- Section headings and the structure (sub-headings, bullets, tables).
- **Code blocks — NEVER humanize code.** Keep it byte-for-byte, in a monospace
  font; only reword the prose around it.

## Step 3.5 — Fix the FORMATTING by requirement
Headings/sub-headings bold, body never bold; lists → real bullets; any
"compare/difference" → a comparison table; code monospace; consistent fonts.
Pull a key term buried mid-paragraph out into its own bold sub-heading.

## Step 4 — Write back to the DOCX
Use `scripts/docx_builder.py` (its markdown-subset renderer) to rebuild the file.
Cover details come from a profile YAML — no personal data hard-coded.

## Step 5 — MANDATORY factual-integrity check (do not skip)
Re-read your output and verify: numbers/counts unchanged; no stray non-English
characters (no CJK, no mojibake); no nonsense sentences; notation byte-for-byte;
technical terms spelled right and used in the right sense. `scan_stray_chars()`
in docx_builder helps. Fix anything broken and re-save.

## Step 6 — Report
Summarise what changed, which sections still read most polished, and confirm the
Step 5 check passed.

---

## Rules
- NEVER introduce factual errors; when unsure, keep the original.
- Technical accuracy > humanization, always.
- Use on your own genuine work, where permitted; disclose AI assistance per your
  institution's policy.
