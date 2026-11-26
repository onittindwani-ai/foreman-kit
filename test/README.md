<!--
The 10 slots in reply-test-sheet.csv, explained in plain words:
1. Choose 10 real past customer messages, each from a different search phrase in search/search-phrases.csv.
2. Copy the blank sheet to a private place on your own computer first. Never fill the copy inside a public repo.
3. Paste the customer message into customer_message_pasted. Remove names, order numbers and addresses first.
4. Paste the reply you actually sent into your_real_reply. Hide it from yourself until the AI draft is written, if you can.
5. Give the same message to your AI tool with the draft rules from draft-rules.md, and paste its answer into ai_draft.
6. Decide honestly: would you send the AI draft as it is? Write yes or no in would_send_as_is.
7. Write one short reason and a score from 1 to 5. Leave it blank if you have not decided.
8. Any message that matches escalation-list.md is answered by you, so mark it no and write "escalation" as the reason.
9. Run tools/reply_score.py on your copy. The rule of thumb is 8 or more yes out of 10. It is a starting rule, not a proven number.
-->

# Reply test sheet

This folder holds the test that decides whether an AI draft is good enough to test for paid use.

## Files

- reply-test-sheet.csv: the blank sheet with 10 slots, TS-01 to TS-10. Keep it blank in this kit.
- draft-rules.md: 12 rules to give the AI tool before it drafts.
- escalation-list.md: 3 kinds of message a person must answer.

## How to run the test

1. Pick 10 real past messages, each from a different phrase in the search list.
2. Copy reply-test-sheet.csv to a private place and fill the copy there.
3. Hide your own reply, give the message to the AI tool with draft-rules.md, and save its draft.
4. Decide yes or no for each row, honestly, and add a reason and a score.
5. Run the scorer on your copy:

```
python3 tools/reply_score.py --sheet "/path/to/your/copy.csv"
```

## What the verdict means

- 8 or more yes out of 10: worth testing for paid use under the rule of thumb (not proven).
- Fewer than 8 yes: keep the draft rules and test again in two weeks.
- Fewer than 10 rows answered: not decided yet.

The 8 out of 10 line is a rule of thumb written by the kit owner. Nothing here proves that number is right for your business.
