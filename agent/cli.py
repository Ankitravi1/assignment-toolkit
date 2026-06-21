# -*- coding: utf-8 -*-
"""
cli.py — clone, add an API key, run.

Reads an assignment YAML (course + questions), runs the write->humanize pipeline
on each question using whichever LLM provider your .env selects, then builds a
formatted .docx via scripts/docx_builder.py.

  python -m agent.cli --form templates/assignment.example.yaml \
      --profile profile.local.yaml --out my_assignment.docx

The assignment form's answers may provide either:
  - body:   pre-written markdown (used as-is), or
  - question: text to send to the model (the pipeline writes + humanizes it).
"""

import argparse
import os
import sys

# make scripts/ importable
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from docx_builder import DocxBuilder  # noqa: E402
from agent import pipeline, providers  # noqa: E402


def load_yaml(path):
    import yaml
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_dotenv():
    """Minimal .env loader (no dependency); python-dotenv also works if installed."""
    env_path = os.path.join(ROOT, ".env")
    if not os.path.exists(env_path):
        return
    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())


def answers_of(assignment):
    """Yield (group_label_or_None, answer_dict) in document order."""
    if assignment.get("sets"):
        for grp in assignment["sets"]:
            for a in grp.get("answers", []):
                yield grp.get("label"), a
    else:
        for a in assignment.get("answers", []):
            yield None, a


def main():
    ap = argparse.ArgumentParser(description="Write + humanize an assignment, then build a .docx.")
    ap.add_argument("--form", required=True, help="Assignment YAML (course + questions).")
    ap.add_argument("--profile", required=True, help="Profile YAML (cover details).")
    ap.add_argument("--out", default="assignment_output.docx", help="Output .docx path.")
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()

    load_dotenv()
    assignment = load_yaml(args.form)
    profile = load_yaml(args.profile)

    print("Provider:", providers.describe())

    b = DocxBuilder()
    fields = list(profile.get("fields", []))
    if assignment.get("course_name"):
        fields.append(["Course Name", assignment["course_name"]])
    if assignment.get("course_code"):
        fields.append(["Course Code", assignment["course_code"]])
    b.cover({"title": profile.get("title", "Assignment"), "fields": fields})

    subject = assignment.get("course_name", "")
    last_label = object()
    for label, ans in answers_of(assignment):
        if label is not None and label != last_label:
            b.heading(label, center=True)
            b.blank()
            last_label = label

        num = ans.get("number")
        b.heading("Ans. " + str(num) if num is not None else ans.get("heading", "Answer"),
                  space_before=10)

        if ans.get("body"):
            body_md = ans["body"]
        elif ans.get("question"):
            print("Writing answer", num if num is not None else "", "...")
            body_md = pipeline.run(ans["question"], subject=subject,
                                   marks=ans.get("marks", ""), verbose=args.verbose)
        else:
            body_md = "*(no body or question provided)*"
        b.render_markdown(body_md)

    b.save(args.out, author=profile.get("author", ""),
           title=profile.get("title", "Assignment"), subject=subject)

    stray = b.scan_stray_chars()
    print("Saved:", args.out)
    print("Stray-character scan:", "CLEAN" if not stray else stray)
    print("NOTE: verify every fact yourself before submitting — accuracy beats score.")


if __name__ == "__main__":
    main()
