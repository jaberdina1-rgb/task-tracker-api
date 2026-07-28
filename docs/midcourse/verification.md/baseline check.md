## Baseline Check (before any feature changes)
Note: captured after initial feature implementation had already begun 
- App ran successfully on `http://127.0.0.1:8000`.
- `pytest -v` result:collected 32 items: 31 passed, 1 failed.
- Known pre-existing failure: `test_patch_reopen_done_to_inprogress_returns_422`.

## Baseline Check (after feature changes)
I looked at `app/business_rules.py` and found the exact cause:
`VALID_TRANSITIONS` included `(TaskStatus.DONE, TaskStatus.IN_PROGRESS)` as an allowed
transition, which is why Done → InProgress was incorrectly accepted instead of rejected.
--> Solution: removed that tuple from `VALID_TRANSITIONS`.
--> Result: collected 32 passed items.

## Backend test results 
Run: `pytest -v`

I ran all the checks after finishing both features. 
Result: all 41 passed, none failed.

- 20 checks on the original task features (creating, viewing, updating, deleting tasks, and moving
  them between statuses like To Do → In Progress → Done). This includes the test that used to fail

- 13 checks on the comments feature: adding a comment, blank comments getting rejected, viewing all comments on a task, deleting a commen
- 9 checks on the due dates feature: adding a valid due date, rejecting a wrong formatted date, updating a due date, and the overdue filtershowing only late tasks, including when there are none.

## Manual browser checks
- I tried the esc.; cancel button - all working properly 
- Applied the overdue filter — only overdue tasks shown; cleared filter — all tasks return.
- Added a comment via the UI, it appears in the task's comment section.
- Tried submitting a blank comment, —it got rejected, no comment added.
- I Deleted a comment, it disappears, i tried to edit it, it didnt work.
- I tried the transition from one status to an invalid one; the server rejected the move.

## Break Test evidence (at least 2)

**Break Test 1 — sending a wrong due date directly to the server**
- I sent a request to create/update a task with a due date written in the wrong format. The app rejected it and did not create or change the task. The app itself still catches it and refuses to save it.

**Break Test 2 — submitting a blank comment**
- I tried to add a comment with empty spaces. The app rejected it, and no comment was added. This proves that comment section can't get filled up with empty entries.