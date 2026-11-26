# Foreman Kit

Find the email replies you keep writing by hand, test whether an AI draft is good enough to send as it is, and then let an AI draft replies while you press send for two weeks.

This kit contains exactly:

- 60 search phrases (search/search-phrases.csv) for finding repeat customer emails
- 10 test slots (test/reply-test-sheet.csv) for checking AI drafts against real past mail
- 12 draft rules (test/draft-rules.md) to give the AI before it drafts
- 3 escalation cases (test/escalation-list.md) that a person must answer

## 5 minute start

1. Open search/search-phrases.csv. Pick the phrases your inbox uses most. Count the matches with search/how-to-search.md.
2. Pick 10 real past messages, each from a different phrase. Copy test/reply-test-sheet.csv to a private place and fill the copy. Do not put real customer data into this folder.
3. Score your copy:

   ```
   python3 tools/reply_score.py --sheet "/path/to/your/copy.csv"
   ```

   Or open dashboard/index.html in a browser and choose the same file. Nothing is uploaded.
4. Read the verdict. It is one line, with the rule of thumb written next to it.

Try the demo first with sample/sample-test-sheet.csv. Its messages are fictional and its summary is in sample/sample-summary.txt.

## The verdict

- 8 or more yes out of 10: worth testing for paid use under the rule of thumb (not proven).
- Fewer than 8 yes: keep the draft rules and test again in two weeks.
- Fewer than 10 rows answered: not decided yet.

The 8 out of 10 line is a rule of thumb written by the kit owner. It is not a proven number.

## Use with an AI agent

Claude Code: the skill is in .claude/skills/foreman-kit/SKILL.md, and the command is commands/foreman-test.md. Codex: read AGENTS.md. Either agent can find the 60 phrases, help you pick the 10 messages, run the scorer and draft replies under the escalation rules.

The agent must not send, delete, archive or label email for you, must not paste real customer data into a file, and must not invent a policy.

## Files

- search/search-phrases.csv: 60 phrases with what each one finds
- search/how-to-search.md: how to run and count the phrases, generic steps
- test/README.md: how to fill the 10 slots
- test/reply-test-sheet.csv: the blank sheet, TS-01 to TS-10
- test/draft-rules.md: 12 draft rules
- test/escalation-list.md: 3 escalation cases
- tools/reply_score.py: reads the sheet and prints the verdict (Python 3 standard library only)
- dashboard/index.html: the same verdict in a browser, with a text export
- sample/: a fictional demo sheet and its summary
- tests/: the checks for the counts and the wording rules

## Tests

From the kit folder:

```
python3 -m unittest tests
```

## Honest limits

- The 8 out of 10 rule is a rule of thumb. Your business may need a different number. Judge it with your own results.
- The draft rules are a starting point, not a guarantee. An AI can be wrong, even with good rules.
- The 10 test messages are a small sample. Ten messages cannot show how a draft behaves on the rest of your mail.
- The escalation list is not legal, medical or financial advice.
- You decide, and you press send. Read every draft before it goes out.

## Licence

MIT. See LICENSE.
