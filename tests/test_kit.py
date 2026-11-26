"""Checks for the Foreman Kit: exact counts, the scorer verdicts, the dashboard and the wording rules."""
import csv
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
TOOL = KIT / "tools" / "reply_score.py"
DASHBOARD = KIT / "dashboard" / "index.html"

# Forbidden characters are written as escapes so this file never contains them.
FORBIDDEN_DASHES = ["\u2014", "\u2013", "\u2012", "\u2015"]
# Needles are built from pieces so this file does not contain the link or path text it scans for.
DRIVE_NEEDLE = "drive." + "google"
DOCS_NEEDLE = "docs." + "google"
NOTION_NEEDLE = "notion" + ".so"
USERS_NEEDLE = "/" + "Users/"
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")

VERDICT_GOOD = "Verdict: worth testing for paid use under the rule of thumb (not proven)."
VERDICT_KEEP = "Verdict: keep the draft rules and test again in two weeks."
VERDICT_OPEN = "Verdict: not decided yet, answer all 10 rows with yes or no first."

SHEET_HEADER = ["id", "customer_message_pasted", "your_real_reply", "ai_draft", "would_send_as_is", "reason", "score"]


def kit_text_files():
    skip_dirs = {"__pycache__", ".git"}
    for root, dirs, files in os.walk(KIT):
        dirs[:] = [d for d in dirs if d not in skip_dirs]
        for name in files:
            path = Path(root) / name
            if path.suffix in {".pyc"}:
                continue
            try:
                yield path, path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue


def run_tool(args):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    return subprocess.run([sys.executable, str(TOOL)] + args, capture_output=True, text=True, env=env)


def write_sheet(directory, yes_count, answered_count=10):
    path = Path(directory) / "sheet.csv"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(SHEET_HEADER)
        for i in range(1, 11):
            if i <= answered_count:
                decision = "yes" if i <= yes_count else "no"
            else:
                decision = ""
            writer.writerow(["TS-%02d" % i, "customer text %d" % i, "reply %d" % i, "draft %d" % i,
                             decision, "reason %d" % i, "3"])
    return path


class SearchPhrasesTest(unittest.TestCase):
    def setUp(self):
        with open(KIT / "search" / "search-phrases.csv", encoding="utf-8", newline="") as handle:
            self.rows = list(csv.DictReader(handle))

    def test_exactly_sixty_rows_with_the_right_columns(self):
        with open(KIT / "search" / "search-phrases.csv", encoding="utf-8", newline="") as handle:
            header = next(csv.reader(handle))
        self.assertEqual(header, ["id", "phrase", "what_it_finds", "example_reply_topic"])
        self.assertEqual(len(self.rows), 60)

    def test_ids_run_from_sp_01_to_sp_60_and_are_unique(self):
        ids = [row["id"] for row in self.rows]
        self.assertEqual(ids, ["SP-%02d" % i for i in range(1, 61)])
        self.assertEqual(len(set(ids)), 60)

    def test_phrases_are_unique_lowercase_and_two_to_six_words(self):
        phrases = [row["phrase"] for row in self.rows]
        self.assertEqual(len(set(phrases)), 60)
        for phrase in phrases:
            self.assertEqual(phrase, phrase.lower(), phrase)
            self.assertTrue(2 <= len(phrase.split()) <= 6, phrase)

    def test_no_near_duplicate_phrases_after_normalising(self):
        keys = set()
        for row in self.rows:
            key = " ".join(sorted(re.sub(r"[^a-z ]", "", row["phrase"]).split()))
            self.assertNotIn(key, keys, row["phrase"])
            keys.add(key)

    def test_topics_are_three_to_eight_words(self):
        for row in self.rows:
            self.assertTrue(3 <= len(row["example_reply_topic"].split()) <= 8, row["example_reply_topic"])


class TestSheetTest(unittest.TestCase):
    def test_sheet_has_exactly_ten_blank_slots(self):
        path = KIT / "test" / "reply-test-sheet.csv"
        with open(path, encoding="utf-8", newline="") as handle:
            rows = list(csv.reader(handle))
        self.assertEqual(rows[0], SHEET_HEADER)
        self.assertEqual(len(rows) - 1, 10)
        for i, row in enumerate(rows[1:], 1):
            self.assertEqual(row[0], "TS-%02d" % i)
            self.assertTrue(all(value == "" for value in row[1:]), row)


class DraftRulesTest(unittest.TestCase):
    def test_exactly_twelve_numbered_rules_in_order(self):
        text = (KIT / "test" / "draft-rules.md").read_text(encoding="utf-8")
        numbered = [line for line in text.splitlines() if re.match(r"^\d+\. ", line)]
        self.assertEqual(len(numbered), 12)
        self.assertEqual([int(line.split(".")[0]) for line in numbered], list(range(1, 13)))
        for line in numbered:
            self.assertIn("Reason:", line)


class EscalationTest(unittest.TestCase):
    def test_exactly_three_cases(self):
        text = (KIT / "test" / "escalation-list.md").read_text(encoding="utf-8")
        cases = [line for line in text.splitlines() if line.startswith("## Case ")]
        self.assertEqual(len(cases), 3)
        for line in cases:
            self.assertRegex(line, r"^## Case [123]: ")


class ReplyScoreTest(unittest.TestCase):
    def test_sample_gives_eight_yes_and_the_worth_testing_verdict(self):
        result = run_tool(["--sheet", str(KIT / "sample" / "sample-test-sheet.csv")])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Would send as is: 8 of 10 answered", result.stdout)
        self.assertIn(VERDICT_GOOD, result.stdout)
        self.assertNotIn(VERDICT_KEEP, result.stdout)

    def test_seven_yes_gives_the_keep_verdict(self):
        with tempfile.TemporaryDirectory() as tmp:
            sheet = write_sheet(tmp, yes_count=7)
            result = run_tool(["--sheet", str(sheet)])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Would send as is: 7 of 10 answered", result.stdout)
        self.assertIn(VERDICT_KEEP, result.stdout)
        self.assertNotIn(VERDICT_GOOD, result.stdout)

    def test_eight_yes_gives_the_worth_testing_verdict(self):
        with tempfile.TemporaryDirectory() as tmp:
            sheet = write_sheet(tmp, yes_count=8)
            result = run_tool(["--sheet", str(sheet)])
        self.assertIn(VERDICT_GOOD, result.stdout)

    def test_header_only_sheet_exits_with_code_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "empty.csv"
            with open(path, "w", encoding="utf-8", newline="") as handle:
                csv.writer(handle).writerow(SHEET_HEADER)
            result = run_tool(["--sheet", str(path)])
        self.assertEqual(result.returncode, 2)

    def test_blank_owner_sheet_is_not_decided_and_exits_zero(self):
        result = run_tool([])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Answered (yes or no): 0", result.stdout)
        self.assertIn(VERDICT_OPEN, result.stdout)

    def test_sample_summary_matches_a_fresh_run_of_the_tool(self):
        result = run_tool(["--sheet", str(KIT / "sample" / "sample-test-sheet.csv")])
        saved = (KIT / "sample" / "sample-summary.txt").read_text(encoding="utf-8")
        self.assertEqual(saved, result.stdout)

    def test_help_works(self):
        result = run_tool(["--help"])
        self.assertEqual(result.returncode, 0)
        self.assertIn("--sheet", result.stdout)

    def test_tool_stays_under_150_lines(self):
        self.assertLess(len(TOOL.read_text(encoding="utf-8").splitlines()), 150)


class DashboardTest(unittest.TestCase):
    def setUp(self):
        self.html = DASHBOARD.read_text(encoding="utf-8")

    def test_no_external_urls_in_src_or_href(self):
        self.assertIsNone(re.search(r"""\b(src|href)\s*=\s*["']?\s*(https?:|//)""", self.html, re.I))
        self.assertIsNone(re.search(r"@import\s+url\(\s*['\"]?https?:", self.html, re.I))
        self.assertNotIn("<script src", self.html.lower())
        self.assertNotIn("<link", self.html.lower())

    def test_verdict_strings_match_the_tool_verbatim(self):
        tool_text = TOOL.read_text(encoding="utf-8")
        for line in (VERDICT_GOOD, VERDICT_KEEP, VERDICT_OPEN):
            self.assertIn(line, self.html)
            self.assertIn(line, tool_text)

    def test_rule_of_thumb_wording_is_present(self):
        self.assertIn("rule of thumb", self.html)
        self.assertIn("not a proven number", self.html)

    def test_loads_a_file_and_has_export_without_storage(self):
        self.assertIn('type="file"', self.html)
        self.assertIn("Blob", self.html)
        self.assertNotIn("localStorage", self.html)

    def test_script_has_valid_syntax_when_node_is_installed(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("node is not installed")
        script = re.search(r"<script>(.*?)</script>", self.html, re.S).group(1)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "dashboard-check.js"
            path.write_text(script, encoding="utf-8")
            result = subprocess.run([node, "--check", str(path)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)


class SampleLabelTest(unittest.TestCase):
    def test_every_sample_file_is_labelled_sample_on_its_first_line(self):
        for path in sorted((KIT / "sample").iterdir()):
            if path.is_file():
                first = path.read_text(encoding="utf-8").splitlines()[0]
                self.assertIn("SAMPLE", first, path.name)


class WordingAndLinkRulesTest(unittest.TestCase):
    def test_no_em_or_en_dashes_in_any_kit_file(self):
        for path, text in kit_text_files():
            for dash in FORBIDDEN_DASHES:
                self.assertNotIn(dash, text, str(path))

    def test_no_email_addresses_in_any_kit_file(self):
        for path, text in kit_text_files():
            self.assertIsNone(EMAIL_RE.search(text), str(path))

    def test_no_personal_drive_notion_or_absolute_user_paths(self):
        for path, text in kit_text_files():
            self.assertNotIn(DRIVE_NEEDLE, text, str(path))
            self.assertNotIn(DOCS_NEEDLE, text, str(path))
            self.assertNotIn(NOTION_NEEDLE, text, str(path))
            self.assertNotIn(USERS_NEEDLE, text, str(path))


class ReadmeCountsTest(unittest.TestCase):
    def test_readme_states_the_exact_counts(self):
        text = (KIT / "README.md").read_text(encoding="utf-8")
        for phrase in ["60 search phrases", "10 test slots", "12 draft rules", "3 escalation cases"]:
            self.assertIn(phrase, text)


if __name__ == "__main__":
    unittest.main()
