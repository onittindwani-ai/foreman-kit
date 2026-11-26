---
description: Run the Foreman Kit reply test with the owner
---

Run the Foreman Kit reply test with the owner. Follow `.claude/skills/foreman-kit/SKILL.md`.

1. Use `search/search-phrases.csv` (60 phrases) to help the owner count repeat email replies by hand, using `search/how-to-search.md`. Do not send, delete, archive, label or mark any mail.
2. Ask the owner for 10 real past messages, one from each of 10 different phrases. Remove names and order numbers. Fill a private copy of `test/reply-test-sheet.csv`, never the kit's blank copy.
3. Draft each reply with the rules in `test/draft-rules.md`. The owner decides yes or no, with a reason and a score.
4. Run `python3 tools/reply_score.py --sheet "<path to the private copy>"` and quote the verdict line exactly.
5. If the verdict is worth testing, draft replies for the owner to press send. Route money, anger, and legal, safety or medical messages to the owner under `test/escalation-list.md`.

Say that 8 out of 10 is a rule of thumb, not a proven number. Never invent a policy.
