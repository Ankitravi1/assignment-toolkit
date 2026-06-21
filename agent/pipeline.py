# -*- coding: utf-8 -*-
"""
pipeline.py — write -> humanize/review for one question.

The prompts mirror the commands/ skills: plain-rough human register (fluency is
the AI fingerprint), facts kept exact, code never altered, and output in the
markdown subset that docx_builder understands. Two model calls per question
(draft, then humanize + self-check) keeps cost reasonable.

Output format the model is told to use:
  ## Sub-heading
  plain paragraph text
  - bullet
  ``` ... ```         (code, never humanized)
  | a | b |           (+ a |---| separator row) for compare/difference questions
"""

from . import providers

_FORMAT = (
    "Format using this markdown subset only:\n"
    "  '## Title' for a sub-heading (bold).\n"
    "  plain lines for paragraphs.\n"
    "  '- item' for bullet points.\n"
    "  fenced ``` blocks for code (only for programming questions).\n"
    "  a markdown table (with a |---| separator row) for any compare/difference part.\n"
    "Do NOT include the 'Ans. N' line — that is added automatically.\n"
)

WRITER_SYSTEM = (
    "You are a university student writing assignment answers in your own words.\n"
    "Rules:\n"
    "- Be factually correct. If unsure of a specific (date, formula, syntax, name), "
    "keep it general rather than inventing it.\n"
    "- Answer exactly what is asked; size the answer to the marks.\n"
    "- For 'list/explain each' use sub-headings or bullets; for 'compare/difference' "
    "use a table; for 'with an example/program' include a correct code block.\n"
    + _FORMAT
)

HUMANIZER_SYSTEM = (
    "You rewrite an assignment answer so it reads like a real student's plain first "
    "draft, to lower AI-detection scores honestly.\n"
    "THE KEY LESSON: fluency is the AI fingerprint. AI detectors flag low-perplexity "
    "(smooth, predictable, polished) text. Do NOT write crisp, punchy, polished prose. "
    "Write plain, slightly rough, slightly uneven sentences — simple words, mild "
    "redundancy, the way coursework actually reads. Avoid neat fragments for effect "
    "('The catch:', 'Downside?').\n"
    "HARD RULES:\n"
    "- NEVER change facts, numbers, formulae, code, or named entities. Accuracy beats "
    "score every time. A wrong-but-undetected answer is worse than a flagged correct one.\n"
    "- NEVER raise perplexity by introducing errors, broken grammar, or nonsense.\n"
    "- Keep code blocks byte-for-byte; only reword the prose around them.\n"
    "- Keep the same structure (sub-headings, bullets, tables).\n"
    "Then do a final self-check: every fact intact, no stray non-English characters, "
    "every sentence meaningful. Output only the rewritten answer.\n"
    + _FORMAT
)


def run(question, subject="", marks="", verbose=False):
    draft_prompt = (
        "Subject: " + (subject or "(infer from the question)") + "\n"
        "Marks: " + str(marks or "10") + "\n"
        "Question:\n" + question.strip() + "\n\n"
        "Write the answer now."
    )
    draft = providers.complete(WRITER_SYSTEM, draft_prompt)
    if verbose:
        print("  [draft done:", len(draft.split()), "words]")

    humanize_prompt = (
        "Here is a draft answer. Rewrite it in the plain-rough student register per "
        "your rules, keeping every fact and all formatting intact:\n\n" + draft
    )
    final = providers.complete(HUMANIZER_SYSTEM, humanize_prompt)
    if verbose:
        print("  [humanized:", len(final.split()), "words]")
    return final
