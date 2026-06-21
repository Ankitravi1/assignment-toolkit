# -*- coding: utf-8 -*-
"""
build_from_form.py — turn a YAML "form" + a profile into a formatted .docx.

Usage:
  python scripts/build_from_form.py templates/assignment.example.yaml \
      --profile templates/profile.example.yaml --out output.docx

The assignment YAML holds the course + the answers (each answer's `body` is the
markdown subset understood by docx_builder). The profile YAML holds the cover
details (name, roll, etc.) — keep your real one as profile.local.yaml (gitignored).

Requires: pyyaml, python-docx
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx_builder import DocxBuilder  # noqa: E402


def load_yaml(path):
    import yaml
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def build(assignment, profile, out_path):
    b = DocxBuilder()

    # Cover: profile fields + course identity from the assignment
    fields = list(profile.get("fields", []))
    if assignment.get("course_name"):
        fields.append(["Course Name", assignment["course_name"]])
    if assignment.get("course_code"):
        fields.append(["Course Code", assignment["course_code"]])
    b.cover({"title": profile.get("title", "Assignment"), "fields": fields})

    sets = assignment.get("sets")
    if sets:
        # grouped form: [{label: "SET – I", answers: [...]}, ...]
        for grp in sets:
            if grp.get("label"):
                b.heading(grp["label"], center=True)
                b.blank()
            _render_answers(b, grp.get("answers", []))
    else:
        _render_answers(b, assignment.get("answers", []))

    b.save(
        out_path,
        author=profile.get("author", ""),
        title=profile.get("title", "Assignment"),
        subject=assignment.get("course_name", ""),
    )
    stray = b.scan_stray_chars()
    return stray


def _render_answers(b, answers):
    for ans in answers:
        num = ans.get("number")
        if num is not None:
            b.heading("Ans. " + str(num), space_before=10)
        elif ans.get("heading"):
            b.heading(ans["heading"], space_before=10)
        body = ans.get("body", "")
        if body:
            b.render_markdown(body)


def main():
    ap = argparse.ArgumentParser(description="Build a formatted .docx from a YAML form.")
    ap.add_argument("assignment", help="Path to the assignment YAML form.")
    ap.add_argument("--profile", required=True, help="Path to the profile YAML (cover details).")
    ap.add_argument("--out", default="assignment_output.docx", help="Output .docx path.")
    args = ap.parse_args()

    assignment = load_yaml(args.assignment)
    profile = load_yaml(args.profile)
    stray = build(assignment, profile, args.out)

    print("Saved:", args.out)
    if stray:
        print("WARNING — stray non-English characters found:", stray)
    else:
        print("Stray-character scan: CLEAN")


if __name__ == "__main__":
    main()
