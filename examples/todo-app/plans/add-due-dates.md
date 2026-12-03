---
title: Add due dates to tasks
status: approved
owner: Jashwanth
created: 2026-12-03
---

# Add due dates to tasks

## Goal
Let people give a task an optional due date and see which open tasks are overdue.

## Current state
- `todo.py` has `Task(title, done)` and `TodoList` with `add`, `complete`, `open_tasks`.
- Tests live in `tests/test_todo.py` and run with `python -m unittest discover -s tests`.

## Done means
All tests pass, including new tests for due dates and overdue tasks.

## Out of scope
- Reminders or notifications.
- Saving tasks to a file or database.

## Constraints
- Python standard library only.
- Existing calls to `add(title)` must keep working.

## Tasks
| id | task | acceptance criteria | test | status |
|----|------|---------------------|------|--------|
| T1 | Add an optional optional `due` date (default `None`) field to `Task` and an optional `due` argument to `TodoList.add` | `add("x")` still works; `add("x", due=date(2026, 12, 5))` stores the date | `test_add_with_due_date` | todo |
| T2 | Add `TodoList.overdue(today)` returning open tasks whose due date is before `today` | Completed tasks and tasks without a due date are never overdue | `test_overdue` | todo |
| T3 | Decide whether overdue tasks should be shown in red in a future UI | A person decides | none | needs-human |

## Risks and decisions
- Time zones are ignored: due dates are plain dates. Owner to confirm.
