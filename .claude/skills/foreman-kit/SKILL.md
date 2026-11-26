---
name: foreman-kit
description: Use when the owner asks how to stop retyping the same email replies, or whether an AI can draft them. Finds repeat email phrases, tests on 10 real past messages whether AI drafts would be sent as they are, scores the test, and drafts replies under escalation rules with the owner pressing send.
---

# Foreman Kit

## When to use

- The owner asks how to stop retyping the same email replies.
- The owner asks whether an AI can draft their replies, and how to check.
- The owner opens this kit folder and wants the test run.

## Steps

1. **Find the phrases.** Open `search/search-phrases.csv` (60 phrases) with the owner. Follow `search/how-to-search.md` to count matches in their email search. Keep the phrases with 10 or more matches. Do not send, delete, archive, label or mark any mail.
2. **Pick 10 real past messages.** Choose one from each of 10 different phrases. Ask the owner to paste them into a private copy of `test/reply-test-sheet.csv`, with names, order numbers and addresses removed. The kit's own copy stays blank.
3. **Run the test together.** The owner hides their own reply. Give each message to the AI with `test/draft-rules.md`. The owner decides yes or no for each row, with a reason and a score.
4. **Score it.** Run `python3 tools/reply_score.py --sheet "<path to the copy>"`. Quote the verdict line exactly. Always say the 8 out of 10 rule is a rule of thumb, not a proven number.
5. **If the verdict says worth testing**, draft replies for the owner to review. The owner presses send. Apply `test/escalation-list.md` first: money, anger or threats, and legal, safety or medical wording go to the owner with no AI draft.
6. **If the verdict says keep the draft rules**, tighten the rules with the owner and test again in two weeks.

## Never

- Send, delete, archive, label or move email for the owner.
- Paste real customer data into any file in this kit, or into a public repo.
- Invent a policy, price, date, refund, discount or exception. If it is not in the owner's notes, the draft says the owner will confirm.
- Present the 8 out of 10 rule as proven.

## Checks

From the kit folder: `python3 -m unittest tests`. Report the exact result line.
