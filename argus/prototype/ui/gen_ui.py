#!/usr/bin/env python3
#  ___
# (o o)   VESPER · the evening watch
# (   )   Vesper, for Corey Spangler — Cabot, Arkansas
#  ^^^
# Generate argus-ui.html from template.html, embedding the advisor's
# own constants (system prompt, refusal triggers + text, rendered
# fixture context, fixture text for the post-check) straight out of
# argus_advisor.py — so the web UI mirrors the CLI and cannot drift.
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ADV_DIR = os.path.join(HERE, "..", "advisor")
sys.path.insert(0, ADV_DIR)

import argus_advisor as adv  # noqa: E402


def demo_questions():
    path = os.path.join(ADV_DIR, "demo_questions.txt")
    questions = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = [part.strip() for part in line.split("::", 2)]
            if len(parts) == 3:
                questions.append(parts[2])
    return questions


def main():
    segment_text, segment_lines, snapshot, snapshot_text = adv.load_fixture(
        adv.DEFAULT_FIXTURE)
    context = adv.render_context(segment_lines, snapshot)
    fixture_text = segment_text + "\n" + snapshot_text

    tpl = open(os.path.join(HERE, "template.html")).read()
    out = (tpl
           .replace("%%SYSTEM_JSON%%", json.dumps(adv.SYSTEM_PROMPT))
           .replace("%%CONTEXT_JSON%%", json.dumps(context))
           .replace("%%TRIGGERS_JSON%%", json.dumps(adv.REFUSE_TRIGGERS))
           .replace("%%REFUSAL_JSON%%", json.dumps(adv.REFUSAL))
           .replace("%%SEGMENT_LINES_JSON%%", json.dumps(segment_lines))
           .replace("%%SNAPSHOT_TEXT_JSON%%", json.dumps(snapshot_text))
           .replace("%%FIXTURE_TEXT_JSON%%", json.dumps(fixture_text))
           .replace("%%DEMO_QUESTIONS_JSON%%", json.dumps(demo_questions())))
    assert "%%" not in out, "unreplaced placeholder remains"
    dest = os.path.join(HERE, "argus-ui.html")
    with open(dest, "w") as f:
        f.write(out)
    print(f"wrote {dest} ({len(out)} bytes)")


if __name__ == "__main__":
    main()
