# Assignment Toolkit

Write assignment answers, check them for AI-detector red flags, rewrite them to read
like a real human draft, and export a clean, properly formatted DOCX — cover page,
headings, bullets, tables, and code all done for you.

Three ways to use it:

1. **Claude Code skills** — `/write-answer`, `/review-doc`, `/humanize-doc`.
2. **Scripts + a fill-in form** — write a short YAML, get a DOCX. No AI needed.
3. **Standalone CLI** — add one API key (Anthropic, OpenAI, Gemini, or OpenRouter) and run.

---

## The core idea

AI detectors don't match phrases. They measure **perplexity** — how predictable your
words are. A language model always picks the most likely next word, so *polished,
fluent writing is exactly what looks AI-generated.*

The catch most people miss: making text cleaner and more "casual" often makes the
score **worse**. What actually lowers it honestly is **plainer, rougher, more uneven
writing** — simpler words, some repetition, sentences that don't all flow perfectly.
The way a real first draft reads.

One rule the toolkit never breaks: **it will not change your facts to lower a score.**
Tools that beat detectors by injecting broken grammar and wrong facts give you an
answer that's undetectable *and* wrong — worse than a correct answer that gets flagged.
Keep your content correct; make the *style* human.

And the honest limit: you can't get clean + correct + 0% all at once. Aim for correct
and plain. Anyone promising 0% is selling something.

---

## Install

```bash
git clone https://github.com/Ankitravi1/assignment-toolkit
cd assignment-toolkit
pip install -r requirements.txt
```

PDF reading needs `PyMuPDF`; the standalone CLI needs the SDK for your provider
(`anthropic`, `openai`, or `google-generativeai`). All are listed in
`requirements.txt` — install only what you use.

---

## 1. Claude Code skills

```bash
cp commands/*.md ~/.claude/commands/
```

- `/write-answer "<question>" [marks] [subject]` — draft → review → humanize → review.
- `/review-doc <file.docx|file.pdf>` — a ranked list of what reads as machine-written.
- `/humanize-doc <file.docx|file.pdf>` — rewrite into a plainer human voice.

## 2. Scripts + form (no AI)

```bash
cp templates/profile.example.yaml profile.local.yaml      # your name/roll (gitignored)
cp templates/assignment.example.yaml my-assignment.yaml   # course + your answers
python scripts/build_from_form.py my-assignment.yaml --profile profile.local.yaml --out out.docx
```

Put your answers in the `body:` field using the simple markdown the builder reads
(`##` heading, `-` bullet, fenced ``` code, `|` table).

## 3. Standalone CLI (bring your own key)

```bash
cp .env.example .env        # set LLM_PROVIDER + one API key
# give each answer a `question:` instead of a `body:` in my-assignment.yaml
python -m agent.cli --form my-assignment.yaml --profile profile.local.yaml --out out.docx
```

The CLI writes each answer, humanizes it (plain voice, facts kept exact), builds the
DOCX, scans for stray characters, and reminds you to **check every fact before you
submit.**

---

## What's inside

```
commands/   three Claude Code skills
scripts/    docx_builder.py (markdown->DOCX engine) · docx_reader.py · build_from_form.py
agent/      providers.py (4 providers) · pipeline.py · cli.py
templates/  profile + assignment example forms (placeholders only)
```

`docx_builder.py` renders `##` headings, `-` bullets, `|` tables, and fenced code
(monospace, never altered) into a justified, Times-New-Roman document, and strips tool
metadata on save.

## Privacy

No personal data ships here. Your details go in `profile.local.yaml` and `.env` — both
gitignored, along with any generated `*.docx`/`*.pdf`. The examples are placeholders.

## Use it honestly

This is a writing and formatting aid, and a way to learn what AI detectors actually
measure — not a license to pass off work as your own where that's not allowed. Use it
on your own work, only where your course permits, and disclose AI help when required.
The "don't break the facts" guard is on by purpose; keep it on.

## License

MIT.
