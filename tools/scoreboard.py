"""Run packcheck over a folder of broken tests and say what it caught and what it missed.

    python tools/scoreboard.py                 # samples/broken and samples/heldout
    python tools/scoreboard.py --write docs/catch-report.md

A case is a folder with test.txt, key.txt and one of:
  expected.json  {"defect", "code" (null = known limit), "question"}
  truth.json     {"defect", "category", "question"}, written without knowing the codes
A folder without either is a clean test, where every error or warning is a false alarm.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from packcheck import check  # noqa: E402

FAMILIES = {"options": "OQ", "ambiguous": "O", "key": "KP", "distribution": "B",
            "vocabulary": "V", "translation": "T", "layout": "PKOQ"}


def run(folder, **options):
    key = folder / "key.txt"  # absent when the key is at the end of the test
    report = check((folder / "test.txt").read_text(encoding="utf-8-sig"),
                   key.read_text(encoding="utf-8-sig") if key.exists() else None, **options)
    loud = [f for f in report.findings if f.severity != "info"]
    quiet = [f for f in report.findings if f.severity == "info"]
    return loud, quiet


def _at(finding, question):
    return question is None or finding.question is None or finding.question == question


def judge(folder, **options):
    """One result row for one case."""
    loud, quiet = run(folder, **options)
    for name in ("expected.json", "truth.json"):
        if (folder / name).exists():
            truth = json.loads((folder / name).read_text(encoding="utf-8"))
            break
    else:
        return {"case": folder.name, "kind": "clean", "defect": "",
                "extra": [f"{f.code} Q{f.question}" for f in loud]}

    question = truth.get("question")
    if "code" in truth:
        code = truth["code"]
        kind = "claimed" if code else "limit"

        def matches(f):
            return (f.code == code if code else f.question == question) and _at(f, question)
    else:
        kind = truth["category"]

        def matches(f):
            return f.code[0] in FAMILIES[truth["category"]] and _at(f, question)

    hits = [f for f in loud if matches(f)]
    notes = [f for f in quiet if matches(f)]
    return {"case": folder.name, "kind": kind, "defect": truth["defect"],
            "result": "caught" if hits else "note only" if notes else "MISSED",
            "by": sorted({f.code for f in hits or notes}),
            "extra": [f"{f.code} Q{f.question}" for f in loud if f not in hits]}


def cases(folder, **options):
    return [judge(p.parent, **options) for p in sorted(folder.glob("**/test.txt"))]


def table(rows):
    lines = ["| Case | What is broken | Result | Codes | Other alarms |", "|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['case']} | {r['defect'].replace('|', '/')} | {r['result']} | "
                     f"{', '.join(r['by']) or '-'} | {', '.join(r['extra']) or '-'} |")
    return lines


def tally(rows):
    caught = sum(r["result"] == "caught" for r in rows)
    notes = sum(r["result"] == "note only" for r in rows)
    return f"{caught} of {len(rows)} caught, {notes} only noted, " \
           f"{len(rows) - caught - notes} missed"


def own_set():
    rows = cases(ROOT / "samples" / "broken")
    claimed = [r for r in rows if r["kind"] == "claimed"]
    limits = [r for r in rows if r["kind"] == "limit"]
    return ["## Broken tests written with the checks", "",
            "Written by the same author as the checks, so a high catch rate here only shows "
            "that each rule does what it was built for.", "",
            f"### Defects the tool claims to find: {tally(claimed)}", "",
            *table(claimed), "",
            f"### Defects it was not built to find: {tally(limits)}", "",
            *table(limits), ""]


def blind_set():
    folder = ROOT / "samples" / "heldout"
    rows = cases(folder / "cases")
    clean = cases(folder / "clean")
    alarms = sum(bool(r["extra"]) for r in clean)
    loose = cases(folder / "cases", word_margin=1)
    loose_clean = cases(folder / "clean", word_margin=1)
    loose_alarms = sum(bool(r["extra"]) for r in loose_clean)
    lines = ["## Broken tests written without seeing the tool", "",
             "Written by a separate agent that was given only the file format and a one "
             "sentence description of the tool.", "",
             "**These numbers are no longer blind.** The checker was changed after its first "
             "run on this set, so they are higher than what to expect on a new test. The "
             "first run, on unchanged code, is kept in [blind-run-1.md](blind-run-1.md).", "",
             f"### All broken cases: {tally(rows)}", "",
             f"With `--word-margin 1` (words one level above the grade become notes): "
             f"{tally(loose)}; {loose_alarms} of {len(loose_clean)} clean tests raise an error "
             "or warning.", "", "| Category | Result |", "|---|---|"]
    for category in FAMILIES:
        of_kind = [r for r in rows if r["kind"] == category]
        if of_kind:
            lines.append(f"| {category} | {tally(of_kind)} |")
    lines += ["", *table(rows), "",
              f"### Clean tests: {alarms} of {len(clean)} raised an error or warning", "",
              "| Case | Alarms |", "|---|---|"]
    lines += [f"| {r['case']} | {', '.join(r['extra']) or '-'} |" for r in clean]
    return lines + [""]


def review_set():
    folder = ROOT / "samples" / "review"
    rows = cases(folder / "cases")
    clean = cases(folder / "clean")
    alarms = sum(bool(r["extra"]) for r in clean)
    loose = sum(bool(r["extra"]) for r in cases(folder / "clean", word_margin=1))
    return ["## Broken tests written by the reviewer", "",
            "Written by a second separate agent, which was told to write them before reading "
            "the code. It was stopped before it could report. These are not blind either once "
            "the checker has been changed in response; the first run is in "
            "[blind-run-2.md](blind-run-2.md).", "",
            f"### All broken cases: {tally(rows)}", "", *table(rows), "",
            f"### Clean tests: {alarms} of {len(clean)} raised an error or warning "
            f"({loose} with `--word-margin 1`)", "", "| Case | Alarms |", "|---|---|",
            *[f"| {r['case']} | {', '.join(r['extra']) or '-'} |" for r in clean], ""]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--write", type=Path, help="write the Markdown report here")
    args = parser.parse_args()
    lines = ["# What the checker catches and misses", "",
             "Made by `python tools/scoreboard.py --write docs/catch-report.md`.", "",
             *own_set()]
    if (ROOT / "samples" / "heldout").is_dir():
        lines += blind_set()
    if (ROOT / "samples" / "review").is_dir():
        lines += review_set()
    text = "\n".join(lines)
    if args.write:
        args.write.write_text(text, encoding="utf-8", newline="\n")
    print("\n".join(line for line in lines if line.startswith(("##", "| 0", "| 1", "| 2",
                                                             "| 3", "| 4"))))


if __name__ == "__main__":
    main()
