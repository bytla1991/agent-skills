# Review standards

Save this file as REVIEW_STANDARDS.md in your repository root and edit it. The code-review skill reads it before every review.
Give each rule a short id (for example S1) so review findings can point to it. Delete rules you don't want and add your own.

## Code style
- **S1**: <e.g. Follow PEP 8 / the .editorconfig; formatter must pass>
- **S2**: <e.g. Async all the way: no blocking calls inside async functions>

## Architecture
- **A1**: <e.g. Controllers stay thin; business logic lives in services>
- **A2**: <e.g. No direct database access from API handlers>

## Testing
- **T1**: <e.g. Every bug fix comes with a test that fails without the fix>
- **T2**: <e.g. Minimum 80% coverage on changed files>

## Security
- **SEC1**: <e.g. Secrets only from Azure Key Vault or managed identity>
- **SEC2**: <e.g. All external input validated with pydantic models>

## Bots and agents
- **B1**: <e.g. Agent instructions live in /prompts and are reviewed like code>
- **B2**: <e.g. Tools that change data require human approval>

## Pull requests
- **PR1**: <e.g. Title references the work item; description explains why>
