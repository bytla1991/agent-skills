# Default standards

Used only when the team has no REVIEW_STANDARDS.md. Each rule has an id so findings can point to it.

- **D1 Naming**: names say what things are or do; no unexplained abbreviations.
- **D2 Small units**: functions do one thing; prefer under ~40 lines.
- **D3 Errors**: no silently swallowed exceptions; errors carry enough context to debug.
- **D4 Tests**: every behaviour change has a test, including a failure case.
- **D5 Secrets**: no secrets, keys or connection strings in code or config committed to git.
- **D6 Input**: validate input at boundaries (APIs, user input, files, model output).
- **D7 Logging**: log useful events without personal or sensitive data.
- **D8 Dependencies**: new dependencies are justified and pinned to a version.
- **D9 Docs**: public functions and anything surprising have a short comment explaining why.
- **D10 Scope**: one pull request does one thing.
