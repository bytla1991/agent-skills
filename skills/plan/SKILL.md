---
name: plan
description: Plan a piece of work by reviewing the current state of the workspace and interviewing the user, then write a plan file for approval. Use when the user wants to plan a feature, a fix, a migration or a sprint, or says "let's plan", "scope this" or "what should we build".
---

# Plan the work

## 1. Review the current state first (before asking anything)
- Follow references/review-checklist.md, using the list_files, read_file and git_log tools.
- Look at the project structure, the README, recent changes and any existing plan in plans/.
- Summarise what exists in 5 bullets or fewer. Note anything unclear.

## 2. Interview the user
Ask ONE question at a time, wait for the answer, and skip anything the review already answered. Cover, in order:
1. The goal: what problem does this solve, and for whom?
2. Done: what does finished look like, and how will we test it?
3. Scope: what is explicitly out of scope?
4. Constraints: deadlines, systems that must not change, dependencies.
5. Risks: what could go wrong, and what needs a human decision?

Stop interviewing when you can fill every section of the template.

## 3. Write the plan
- Read assets/plan-template.md with read_skill_resource and fill it in.
- Break the work into small tasks. Each task gets an id (T1, T2…), acceptance criteria and the test that proves it.
- Mark tasks that need a person (credentials, production, design decisions) as `needs-human`. Autobuild skips them.
- Set `status: draft` and save the file with write_file as plans/<topic>.md.
- Show the user the plan and ask them to approve it.
- Only when the user explicitly approves, change the line to `status: approved` and save again.
