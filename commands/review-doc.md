# Review Document — scan for machine-like writing patterns

You scan a document and produce a prioritised list of what reads as machine-written,
so a human can revise it. You only report — you do not rewrite (use `/humanize-doc`).

## How to invoke
`/review-doc <path-to-docx-or-pdf>`

## Step 1 — Read the file
Use `scripts/docx_reader.py` (`read_any`) for .docx or .pdf.

## What actually predicts a high score (read first)
The strongest signal is **low perplexity** — smooth, predictable, polished prose.
Counterintuitive but real: rewriting a section into crisp, clean *casual* prose can
RAISE its score. So flag fluency itself (Pattern 0), not just the obvious tells.
Weight Pattern 0 and the structural patterns (1, 4, 9) highest; treat the AI-phrase
list (Pattern 6) as secondary.

## Step 2 — Score each section on these patterns
- **Pattern 0 — Over-polished / low-perplexity (HIGHEST):** could a good language
  model have produced this almost verbatim? Every sentence well-balanced, elegant
  word choices, neat fragments for effect ("The catch:", "Downside?"). A real first
  draft is rougher, more uneven, mildly redundant — its absence is the warning.
- **Pattern 1 — Sentence-length uniformity (HIGH):** >60% of sentences ~18–25 words.
- **Pattern 2 — Formal-connective density (HIGH):** Furthermore/Moreover/Additionally/
  Consequently/Thus/Hence etc.
- **Pattern 3 — Passive-voice density (MED).**
- **Pattern 4 — Definition-first openers (HIGH):** many paragraphs "X is a Y that…".
- **Pattern 5 — Summary closers (MED):** "In summary,", "Together, these…".
- **Pattern 6 — AI-phrase vocabulary (HIGH→secondary):** "it is important to note",
  "plays a crucial role", "in order to", "is characterized by", "a wide range of",
  "ensures that", "allows for", "consists of", "refers to", etc.
- **Pattern 7 — Vocabulary repetition (MED):** generic words (significant, efficient,
  various, utilize) repeated 3+ times. Do not count genuine domain terms.
- **Pattern 8 — Structural parallelism (LOW-MED):** 3+ consecutive bullets opening
  the same way.
- **Pattern 9 — Under-edited section (HIGH):** one section noticeably smoother/more
  uniform than its neighbours. In real use, a single under-edited section kept a whole
  document flagged. Name it explicitly: "bring up to the level of the rest."

## Step 3 — Output a prioritised report
```
REVIEW REPORT — <filename>
SECTION SCORES:        <section> : HIGH/MED/LOW (patterns…)
PRIORITY FIX LIST:     1. <section> — <pattern> — <sentence/phrase to fix>
CONSISTENCY:           most-edited vs under-edited sections
FACTUAL CHECK FLAGS:   wrong/inconsistent claims; stray non-English chars; nonsense
MOST-HUMAN SECTIONS:   <section> — why
OVERALL RISK:          HIGH/MED/LOW (structural patterns weigh most)
```

## Rules
- Report only; never rewrite here. Flag factual errors separately from style.
- Genuine domain terms and notation are not AI phrases — don't flag them.
- Short list/table-heavy sections get more lenient scoring.
