#!/usr/bin/env python3
"""Score the reply test sheet: how many AI drafts would be sent as they are.

Usage:
  python3 tools/reply_score.py                  reads test/reply-test-sheet.csv
  python3 tools/reply_score.py --sheet PATH     reads another sheet

Lines that start with # before the header are comments (the sample uses one for its SAMPLE label).
The rule of thumb (8 or more yes out of 10) was written by the kit owner. It is not a proven number.

Exit codes: 0 when the sheet reads, 2 when it cannot be read, has no would_send_as_is column or has no rows.
"""
import argparse
import csv
import io
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
DEFAULT_SHEET = KIT / "test" / "reply-test-sheet.csv"
SLOTS = 10
THRESHOLD = 8
RULE_LINE = ("Rule of thumb: 8 or more yes out of 10 (a starting rule written by the kit owner, "
             "not a proven number).")
VERDICT_GOOD = "Verdict: worth testing for paid use under the rule of thumb (not proven)."
VERDICT_KEEP = "Verdict: keep the draft rules and test again in two weeks."
VERDICT_OPEN = "Verdict: not decided yet, answer all 10 rows with yes or no first."


def read_sheet(path):
    """Return (comment lines, fieldnames, rows). Multi-line quoted cells are kept intact."""
    with open(path, encoding="utf-8-sig", newline="") as handle:
        lines = handle.read().splitlines(keepends=True)
    comments = []
    start = 0
    while start < len(lines) and lines[start].startswith("#"):
        comments.append(lines[start][1:].strip())
        start += 1
    reader = csv.DictReader(io.StringIO("".join(lines[start:]), newline=""))
    rows = [row for row in reader if any((value or "").strip() for value in row.values())]
    return comments, reader.fieldnames or [], rows


def score(rows):
    """Count yes and no answers. Anything else (blank or unknown) is not answered."""
    yes = no = 0
    for row in rows:
        value = (row.get("would_send_as_is") or "").strip().lower()
        if value == "yes":
            yes += 1
        elif value == "no":
            no += 1
    return yes, no, yes + no


def verdict(yes, answered):
    if answered < SLOTS:
        return VERDICT_OPEN
    return VERDICT_GOOD if yes >= THRESHOLD else VERDICT_KEEP


def build_report(comments, rows, yes, answered):
    lines = list(comments)
    lines.append("Rows in sheet: %d" % len(rows))
    lines.append("Answered (yes or no): %d" % answered)
    lines.append("Would send as is: %d of %d answered" % (yes, answered))
    lines.append(RULE_LINE)
    lines.append(verdict(yes, answered))
    return lines


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Count how many AI reply drafts the owner would send as they are, and print a verdict.")
    parser.add_argument("--sheet", default=str(DEFAULT_SHEET),
                        help="path to the test sheet CSV (default: test/reply-test-sheet.csv)")
    args = parser.parse_args(argv)
    try:
        comments, fields, rows = read_sheet(Path(args.sheet))
    except OSError as error:
        print("Cannot read the sheet: %s" % error, file=sys.stderr)
        return 2
    if "would_send_as_is" not in fields:
        print("The sheet has no would_send_as_is column.", file=sys.stderr)
        return 2
    if not rows:
        print("The sheet has no rows.", file=sys.stderr)
        return 2
    yes, _no, answered = score(rows)
    for line in build_report(comments, rows, yes, answered):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
