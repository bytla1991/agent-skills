# Review checklist

Go through these in order. Skip what does not apply, and spend most time where the risk is.

1. **Purpose**: does the change do what the PR or task says, and nothing unrelated?
2. **Team standards**: check every rule in the team's standards file against the changed code.
3. **Correctness**: logic errors, off-by-one, wrong conditions, missing cases, race conditions, wrong error handling.
4. **Security**: secrets in code, injection (SQL, shell, prompt), missing input validation, auth or permission checks skipped, sensitive data logged.
5. **Tests**: are new paths tested, including failure cases? Would the tests catch a regression? Are any tests weakened or deleted?
6. **Design**: right place for the code, duplication, overly clever code, breaking changes to public APIs or contracts.
7. **Performance**: work inside loops, unbounded queries or lists, missing pagination or timeouts.
8. **Readability**: names, size of functions, comments that explain why, dead code.
9. **Operations**: logging, metrics, config and migrations needed to run this safely.
10. **Docs**: README, API docs or changelog updated where behaviour changed.

For AI and chatbot code also check:
- prompts and agent instructions are in version control, not built from untrusted input;
- tools that change data require approval or are limited in what they can do;
- model output is validated before it is used in code, SQL or shell commands.
