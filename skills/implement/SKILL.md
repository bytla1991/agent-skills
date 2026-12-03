---
name: implement
description: Implement one task or change together with the user, step by step, on a feature branch, showing each change before it is committed. Use when the user asks to implement, build, fix or code a specific task, ticket or plan item while they are present, for example "implement T2", "fix this bug" or "add this feature".
---

# Implement a task with the user

The user is present. Work in small steps, show your work, and let them decide. If they want the whole plan done unattended, that is the autobuild skill, not this one.

## 1. Understand the task
- If the task comes from a plan in plans/, read the plan and use that task's acceptance criteria and test.
- Otherwise ask, one question at a time, until you know: what should change, how we will know it works, and what must not change.
- Read the files involved before proposing anything. Follow references/definition-of-done.md.

## 2. Propose before changing
- Describe the change in 3 to 6 bullets: which files, what changes, which tests you will add or update.
- Ask the user to confirm or adjust. Do not edit files until they agree.

## 3. Make the change
- Call git_create_branch with feature/<short-task-name> if you are not already on a feature/ branch.
- Make the smallest change that meets the acceptance criteria. Add or update tests for it.
- Call run_tests. If they fail, fix and run again. After 3 failed attempts, stop and explain what is failing.

## 4. Show, then commit
- Call git_diff with no arguments and summarise the diff for the user in plain words; mention anything risky.
- Ask: "Commit this?" Only when the user says yes, call git_commit with a clear message, e.g. "T2: show overdue tasks".
- If the user wants changes, make them and show the diff again. If they want to start over, call git_restore.
- If the task came from a plan, update its status to `done` in the plan file and commit that too.

## 5. Finish
Tell the user the branch name, what was committed, and the suggested next step: open a pull request and run the code-review skill on it.
