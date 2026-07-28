
## Feature 1: Due dates + overdue filter

## Weak Prompt:  Add due dates to my task tracker.
### Prompt used:

I'm working on a FastAPI + Pydantic task tracker with local JSON file storage
(no database). I need ONLY the backend for a "due dates + overdue filter"
feature in this step. Do not touch the frontend or write tests yet.

Context:
- Task fields currently: id, title, description, status, priority, assignee,
  created_at, updated_at.
- Models live in app/models/ (TaskCreate, TaskUpdate, TaskResponse,
  TaskStatus, TaskPriority).
- Storage is a single JSON file, read/written via functions in
  app/storage.py (add_task, get_all_tasks, get_task_by_id, update_task,
  delete_task) — no database.
- Task routes are in app/main.py.

What to add:
1. An optional due_date field (date, not datetime) on TaskCreate,
   TaskUpdate, and TaskResponse. Defaults to null if not provided.
2. Validation: an invalid date format should return 422 via Pydantic's
   own date parsing — don't write custom validation if Pydantic already
   handles it.
3. "Overdue" logic: a task is overdue if due_date is before today AND its
   status is not the terminal/done status. Compute this ON READ as a
   derived value — do NOT persist an is_overdue flag to the JSON file.
   No background jobs or schedulers.
4. Add an optional overdue: bool query parameter to GET /tasks. When
   true, return only overdue tasks. It must combine with the existing
   status/priority filters, not replace them. No overdue tasks should
   still return 200 with [], never 404.

Constraints:
- Don't change the on-disk schema for any existing field — only add
  due_date as new and optional.
- Keep the same code style as the files I've described.
- Show me the diff / exact changed functions, not a full-file rewrite,
  so I can review each change individually.
- Don't touch the frontend or test files in this step.
- If anything about "terminal/done status" or exact behavior is unclear,
  ask me rather than guessing silently.

**What AI returned:** Implemented exactly as specified  the prompt's constraints were specific enough to avoid ambiguity.

**Accepted / edited / rejected:** Accepted as-is, after manually testing the behavior to confirm it matched our goal.

---

## Feature 2: Task comments

## Weak Prompt:  Add comments feature to my task tracker.
## Prompt used:

I'm working on a FastAPI + Pydantic task tracker with local JSON file storage
(no database). I need ONLY the backend for a "task comments" feature in this
step. Do not touch the frontend or write tests yet.

Context:
- Task fields currently: id, title, description, status, priority, assignee,
  created_at, updated_at (and possibly due_date, if that feature is already
  merged).
- Models live in app/models/ (TaskCreate, TaskUpdate, TaskResponse,
  TaskStatus, TaskPriority).
- Storage is a single JSON file, read/written via functions in
  app/storage.py (add_task, get_all_tasks, get_task_by_id, update_task,
  delete_task) — no database, no separate files per resource.
- Task routes are in app/main.py.

Design decision — follow this, don't deviate:
- Comments are NOT a separate resource with their own JSON file. Nest them
  inside each task's own record as a comments: list[Comment] field, so
  they persist through the existing tasks.json / load-save cycle. Do not
  invent a second storage file or a second set of load/save functions.

What to add:
1. A Comment model (id: str, text: str, created_at: datetime).
2. A comments: list[Comment] field on TaskResponse, defaulting to an
   empty list. Existing tasks already saved in tasks.json (without a
   comments field) must still load correctly, defaulting to [].
3. POST /tasks/{task_id}/comments — adds a comment.
   - Reject blank or whitespace-only text with 422; nothing is added.
   - Return 404 if the task doesn't exist.
   - Generate a unique comment id (same style as task ids).
   - Return 201 with the created comment.
4. GET /tasks/{task_id}/comments — lists all comments for a task, oldest
   first. Return 200 with [] if there are none. Return 404 if the task
   itself doesn't exist.
5. DELETE /tasks/{task_id}/comments/{comment_id} — deletes one comment.
   - Return 404 if the task doesn't exist.
   - Return a separate 404 if the task exists but that comment_id doesn't
     belong to it.
   - Return 204 on success. Deleting one comment must not affect any
     others on the same task.
6. Do NOT add an edit/update endpoint for comments — add/list/delete only,
   nothing else.

Constraints:
- Reuse the existing storage.py load/save pattern (load the task, mutate
  its comments list, save) rather than writing new file-handling code.
- Keep the same code style as the files described above.
- Show me the diff / exact changed functions, not a full-file rewrite.
- Don't touch the frontend or test files in this step.
- One thing I haven't decided: should adding or deleting a comment bump
  the task's own updated_at timestamp? Ask me instead of guessing.

**What AI returned:** Implemented exactly as specified;  Comment model matched the design decision to nest comments rather than use a separate file.

**Accepted / edited / rejected:** Accepted as-is, after manually testing add/list/delete and the
blank-comment rejection to confirm it matched.