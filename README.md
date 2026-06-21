# study-doc-toolkit

*An academic writing toolkit that drafts study answers, points out where your prose
reads like it was written by a language model, rewrites it into something plainer and
more human, and builds a tidy, properly-formatted DOCX — cover page and all.*

Purely, of course, so you can **understand how AI-detectors work** and make your own
genuine writing read less like a press release. What you do with that understanding is,
as ever, between you and your conscience (and your institution's academic-integrity
policy — see the bottom of this file, which we are legally and morally obligated to be
sincere about).

It comes in three flavours so nobody feels left out:

1. **Claude Code skills** — `/write-answer`, `/review-doc`, `/humanize-doc`.
2. **Python scripts + a fill-in form** — write a YAML, get a DOCX. No agent required.
3. **A standalone CLI agent** — clone, drop in *one* API key (Anthropic, OpenAI,
   Gemini, or OpenRouter), run. For people who want the whole pipeline without an agent host.

---

## The one genuinely useful idea

AI detectors don't keep a list of "AI phrases." They measure a statistical fingerprint —
mainly **perplexity** (how predictable each next word is). A language model writes the
most probable word every time, so **polished, fluent prose *is* the fingerprint.**

The counterintuitive consequence, learned the hard way: rewriting a paragraph into
crisp, clean, *casual* prose can make the score go **up**. "Casual and clean" is still
clean, and clean is predictable, and predictable is flagged.

What actually lowers the score *honestly* is **plain, slightly rough, uneven writing** —
simpler words, mild redundancy, sentences that don't all glide. The texture of a real
first draft. The toolkit is built around this, and around one non-negotiable rule:

> **Never trade accuracy for a lower score.** Tools that "beat" detectors by injecting
> broken grammar and wrong facts (mislabelling things, turning `mod` into `divide`,
> inventing nonsense) hand you a wrong answer that *also* happens to be undetectable.
> That is a worse outcome than a correct answer that trips the meter. This toolkit
> refuses to do that, and so should you.

And the honest ceiling: clean + correct + undetectable cannot all be maximised at once.
Aim for correct and plain. Accept some residual signal. Anyone promising you 0% is
selling something.

---

## Install

```bash
git clone <this-repo> study-doc-toolkit
cd study-doc-toolkit
pip install -r requirements.txt        # python-docx + PyYAML are the only hard deps
```

PDF reading needs `PyMuPDF`; the standalone agent needs the SDK for your chosen
provider (`anthropic`, `openai`, or `google-generativeai`) — all listed in
`requirements.txt`, most commented out so you install only what you use.

---

## Mode 1 — Claude Code skills

Either install as a plugin, or just copy the commands:

```bash
cp commands/*.md ~/.claude/commands/
```

Then, in Claude Code:

- `/write-answer "<question>" [marks] [subject]` — draft → review → humanize → review.
- `/review-doc <file.docx|file.pdf>` — a prioritised list of what reads as machine-written.
- `/humanize-doc <file.docx|file.pdf>` — rewrite into a plainer human register.

The skills call the scripts in `scripts/` so the agent doesn't re-derive the same
python every time.

## Mode 2 — Scripts + form (no agent)

1. Copy the templates and fill them in:
   ```bash
   cp templates/profile.example.yaml profile.local.yaml      # your name/roll/etc. (gitignored)
   cp templates/assignment.example.yaml my-assignment.yaml   # course + answers
   ```
2. Put your answers straight into `my-assignment.yaml` (the `body:` field, in the
   markdown subset described in the template).
3. Build the DOCX:
   ```bash
   python scripts/build_from_form.py my-assignment.yaml --profile profile.local.yaml --out out.docx
   ```

You can also read an existing document for review/humanizing:
```bash
python scripts/docx_reader.py some_file.pdf
```

## Mode 3 — Standalone CLI agent (bring your own key)

1. `cp .env.example .env` and set `LLM_PROVIDER` + the matching key
   (`anthropic` | `openai` | `gemini` | `openrouter`).
2. In `my-assignment.yaml`, give each answer a `question:` instead of a `body:`.
3. Run:
   ```bash
   python -m agent.cli --form my-assignment.yaml --profile profile.local.yaml --out out.docx
   ```

The agent writes each answer, humanizes it (plain-rough register, facts kept exact),
renders the DOCX, runs a stray-character scan, and reminds you — sincerely — to
**check every fact yourself before submitting.**

---

## What's in the box

```
commands/      three Claude Code skills (write-answer, review-doc, humanize-doc)
scripts/       docx_builder.py (the formatting engine) · docx_reader.py · build_from_form.py
agent/         providers.py (4 providers) · pipeline.py (write→humanize) · cli.py
templates/     profile.example.yaml · assignment.example.yaml  (the fill-in form)
.env.example   provider + API-key config for the standalone agent
```

`docx_builder.py` renders a small markdown subset — `##` sub-heading, `-` bullet,
fenced ``` code (monospace, never humanized), `|` tables — into a justified,
Times-New-Roman, bold-headings document, and scrubs tool metadata on save.

---

## Privacy

No personal data ships in this repo. Your real details go in `profile.local.yaml`
and `.env`, both gitignored, along with any generated `*.docx` / `*.pdf`. The example
files contain only placeholders.

---

## Academic-integrity note (the sincere part)

This is a writing and formatting aid, and a way to understand what AI-detectors
actually measure. It is **not** a license to misrepresent who wrote your work.

- Use it on **your own genuine work**, and only where your institution permits it.
- **Disclose AI assistance** as your course or institution requires.
- Submitting work you didn't actually produce, or passing AI-generated text off as
  your own where that's prohibited, is academic misconduct — the toolkit can't and
  won't fix that for you.

The honesty guards are built in on purpose: the tools refuse to introduce factual
errors to game a detector, and they keep telling you to verify your facts. Please
keep them on.
