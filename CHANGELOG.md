# Changelog

## v1.0.0 - 2026-11-26

- 60 search phrases with what each one finds (search/search-phrases.csv) and counting guide (search/how-to-search.md).
- 10 blank test slots (test/reply-test-sheet.csv) with instructions (test/README.md).
- 12 draft rules for AI replies (test/draft-rules.md).
- 3 escalation cases for money, anger and threats, and legal, safety or medical wording (test/escalation-list.md).
- tools/reply_score.py: reads the sheet, counts yes and no answers, prints the verdict. Python 3 standard library only.
- dashboard/index.html: offline browser view of the same verdict, with a text export.
- Fictional sample sheet and generated summary in sample/.
- Tests in tests/ for the counts, the verdicts, the wording rules and the dashboard.
- Claude Code skill, command and Codex instructions.
