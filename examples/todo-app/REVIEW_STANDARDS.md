# Review standards (example)

The code-review skill reads this file before every review. Replace these with your team's rules.

## Code
- **S1**: Standard library only; no new dependencies without discussion.
- **S2**: Public methods have type hints and a one-line docstring.
- **S3**: Raise specific exceptions (ValueError, KeyError) with a clear message; never return None to signal an error.

## Tests
- **T1**: Every new method has at least one test, plus one for its failure case.
- **T2**: Tests use plain unittest and don't depend on today's date; pass dates in explicitly.

## Design
- **A1**: Keep `Task` a simple data class; behaviour goes in `TodoList`.
- **A2**: Existing calls such as `add(title)` must keep working (no breaking changes).
