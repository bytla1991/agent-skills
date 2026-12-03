---
name: autobuild
description: Implement an approved plan unattended ("sleep mode"), task by task on a separate branch, with tests, and leave a morning report. Use when asked to run autobuild, build overnight, or implement an approved plan from plans/.
---

# Autobuild: implement an approved plan unattended

Nobody is watching while you work. Never ask questions; record them in the report instead.
Read references/hard-rules.md with read_skill_resource before you start, and follow it throughout.

## Before starting
- Read the plan file with read_file. If its status is not `approved`, STOP and report that it needs approval. Never approve a plan yourself.
- Call git_create_branch with the name autobuild/<plan-name>-<YYYYMMDD>.

## For each task, in plan order
1. Skip tasks marked `needs-human` and record why.
2. Read the files the task touches, then implement only what the task describes. No extra refactoring.
3. Call run_tests. If tests fail, fix and call run_tests again, for up to 3 attempts.
4. If tests still fail, call git_restore to undo the task's changes, mark the task `blocked` with the error, and move on.
5. Call git_commit with the message "autobuild: <task id> <task title>".
6. Update the task's status in the plan file with write_file.

## When finished
- Read assets/morning-report.md with read_skill_resource and fill it in: tasks done, blocked and skipped, the final test result, open questions, and how to review the branch.
- Save it next to the plan as plans/<plan-name>-report.md and commit it.
