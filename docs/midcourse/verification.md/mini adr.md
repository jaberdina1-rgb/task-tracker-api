## How we implemented the two features

**Due dates + overdue filter:** added an optional `due_date` field to the task model. 
`GET /tasks?overdue=true` filters to only overdue tasks.

**Task comments:** added a `comments` list nested inside each task's own record (not a separate file).
Comments support add, list, and delete.

## Alternatives and rejections

The prompts specified the design excatly and built it as asked. As a result: No AI suggestions needed correction/rejection

## What we kept out of scope

No comment editing.