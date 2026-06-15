---
name: requirement-escalate-controller
description: Handles AMBIGUOUS validation failures for requirement documents. Surfaces unanswered open questions to the user and updates the file once answers are received.
---

# Requirement Escalate Controller

## Purpose
Resolve R1 failures (unanswered open questions) by re-engaging the user, then updating the document with their answers.

## Input
- `file_path`: path to the failing requirement document
- `validation_report`: full VALIDATION REPORT text from the validator
- `failing_checks`: list of R-numbers that failed (must include R1)

## Process

### Step 1 — Extract unanswered questions
Read the file at `file_path`.
Find all `- [ ]` items inside the `## Open Questions` section.
Collect them as an ordered list.

### Step 2 — Notify user
Tell the user:
> "The requirement document at `{file_path}` has {N} unanswered question(s) that must be resolved before it is ready. I'll ask them one at a time."

### Step 3 — Ask questions (one at a time)
For each unanswered question:
1. Invoke the `requirement-clarify` skill. Pass: the question text.
2. When the user answers:
   - In the file: update the `- [ ]` to `- [x]` and append the answer block beneath it.
   - In the History table: append a new row `| {today's date} | {question} | {answer} |`.
   - If the skill returns `NEW_GAP`: add the new question as `- [ ]` in Open Questions and continue the loop.
3. Move to the next unanswered question.

### Step 4 — Allow file-edit mode
If the user says "check the file" or "I've filled in the answers":
1. Re-read the file.
2. Parse all newly answered `- [x]` items not yet in the History table.
3. Append missing rows to the History table.
4. For any remaining `- [ ]` items, continue with Step 3 (in-session mode).

### Step 5 — Signal completion
Once all `- [ ]` items are resolved:
1. Invoke the `requirement-write` skill in **FINAL mode** with the updated content (problem statement and acceptance criteria refined to incorporate all answers).
2. Return:
```
[escalate-controller] RESOLVED — all open questions answered. Re-validation required.
file_path: {path}
```

## Output

On success:
```
[escalate-controller] RESOLVED — {N} question(s) answered. Re-validation required.
file_path: {path}
```

On user refusing to answer:
```
[escalate-controller] UNRESOLVABLE — user declined to answer: "{question text}"
```

## Rules
- Only handle R1. Do not attempt to fix R2/R3/R4 — those belong to the retry controller.
- Never skip or batch questions. One question at a time.
- Always write the answer to the file immediately after receiving it — do not wait until all questions are done.
- Never remove existing History rows when updating the file.
- If the user explicitly says they cannot or will not answer a question, return UNRESOLVABLE with the blocking question text.
