# Definition of done

A task is done only when every line below is true. Check each one before asking to commit.

- **Acceptance criteria met**: each criterion from the task or plan is satisfied, and you can say how.
- **Tests**: new behaviour has at least one test; existing tests still pass (run_tests says PASSED).
- **Small and focused**: the diff only touches what the task needs. No drive-by refactoring or renames.
- **Readable**: clear names, no commented-out code, no debugging prints left behind.
- **Errors handled**: bad input and failure paths behave sensibly and are tested where it matters.
- **No secrets**: no keys, passwords, tokens or connection strings in code, tests or comments.
- **Docs**: if behaviour visible to users or other developers changed, the README or docs say so.
- **Team standards**: if the workspace has REVIEW_STANDARDS.md, the change follows it, because the code-review skill will check against it.
