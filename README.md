# agent-skills: plan, implement, autobuild and code-review for Microsoft Agent Framework

Four [Agent Skills](https://github.com/agentskills/agentskills) that cover a developer's whole loop, plus a small runner built on **Microsoft Agent Framework**:

| Skill | Who's present | What it does |
|-------|---------------|--------------|
| **plan** | You | Reviews the current state of the project, interviews you one question at a time, and writes a plan file for approval. |
| **implement** | You | Builds one task *with* you on a `feature/` branch: proposes the change, shows the diff, and commits only after you say yes. |
| **autobuild** | Nobody ("sleep mode") | Implements an **approved** plan task by task on an `autobuild/` branch, runs the tests after each task, and leaves a morning report. |
| **code-review** | Either | Reviews a GitHub pull request or a branch against **your team's standards file** and writes a report with findings by severity. Never approves or merges. |

```
plan ──► approved plan ──┬──► implement (with you)  ──┐
                         └──► autobuild (overnight) ──┴──► pull request ──► code-review ──► human merges
```

## Bring your own standards

The code-review skill reads `REVIEW_STANDARDS.md` from the root of the repository being reviewed (or a path you pass with `--standards`). Start from [`skills/code-review/assets/standards-template.md`](skills/code-review/assets/standards-template.md): give each rule a short id like `S1`, and every finding in the review points back to the rule it relates to. With no standards file, the skill falls back to [sensible defaults](skills/code-review/references/default-standards.md) and offers to help you write one.

Each review is saved as `reviews/<pr-or-branch>.md` with a verdict (`ready to merge`, `merge after fixes`, `needs rework`), findings rated `blocker`, `major`, `minor` or `nit`, concrete suggestions, and what was done well.

## Safety is enforced in code, not just in instructions

The tools in [`src/workspace_tools.py`](src/workspace_tools.py) give each skill only what it needs and refuse to:

- read or write outside the workspace folder, or touch `.env` files, keys, certificates or `.git`;
- write anywhere but `plans/` (plan) or `reviews/` (code-review);
- change files or commit except on the skill's own branch type: `feature/*` for implement, `autobuild/*` for autobuild;
- accept branch or commit names that could smuggle in git options;
- start a branch over uncommitted work.

There are no push, merge, approve or deploy tools at all. [`tests/test_workspace_tools.py`](tests/test_workspace_tools.py) checks each rule (13 tests).

| Tool | plan | implement | autobuild | code-review |
|------|:---:|:---:|:---:|:---:|
| list_files, read_file, git_log | ✓ | ✓ | ✓ | ✓ |
| write_file | plans/ | feature/* | autobuild/* | reviews/ |
| git_diff | | ✓ | ✓ | ✓ |
| pr_diff (GitHub CLI) | | | | ✓ |
| git_create_branch, git_commit, git_restore, run_tests | | ✓ | ✓ | |

## Repository layout

```
skills/
├── plan/          SKILL.md · references/review-checklist.md · assets/plan-template.md
├── implement/     SKILL.md · references/definition-of-done.md
├── autobuild/     SKILL.md · references/hard-rules.md · assets/morning-report.md
└── code-review/   SKILL.md · references/review-checklist.md · references/default-standards.md
                   assets/standards-template.md · assets/review-report.md
src/
├── run.py                 runner for all four skills
└── workspace_tools.py     the agents' tools, with the safety rules
tests/test_workspace_tools.py
examples/todo-app/         tiny project with an approved plan and a REVIEW_STANDARDS.md
```

## Try it

**You need:** Python 3.10+, the Azure CLI, a Microsoft Foundry project with a deployed model, and (for pull-request reviews) the GitHub CLI `gh`, signed in.

```bash
pip install -r requirements.txt
az login
cp .env.example .env          # fill in FOUNDRY_PROJECT_ENDPOINT and FOUNDRY_MODEL
python -m unittest discover -s tests
```

Copy the example project somewhere and make it its own git repository:

```bash
cp -r examples/todo-app /tmp/todo-app
(cd /tmp/todo-app && git init -b main && git add -A && git commit -m "start")
```

Then:

```bash
# plan something new (interactive)
python src/run.py plan --workspace /tmp/todo-app

# implement one task with you, on a feature branch
python src/run.py implement --workspace /tmp/todo-app --task "T2 from plans/add-due-dates.md"

# build the whole approved plan unattended
python src/run.py autobuild --workspace /tmp/todo-app --plan plans/add-due-dates.md

# review a branch against REVIEW_STANDARDS.md
python src/run.py review --workspace /tmp/todo-app --base main --head feature/overdue-tasks

# review a GitHub pull request in any repo you have cloned
python src/run.py review --workspace ~/code/my-service --pr 42
```

## Running autobuild overnight

Schedule the autobuild command with any job runner: cron, a scheduled GitHub Actions workflow, an Azure Container Apps job, or a hosted agent in Foundry Agent Service. Replace `az login` with a managed identity and set `TEST_COMMAND` for your project.

## How the skills are loaded

`run.py` points Agent Framework's `SkillsProvider` at `skills/` and passes it to the agent as a context provider. The agent sees each skill's name and description, loads the full `SKILL.md` only when a request matches, and reads references and templates on demand. Approval prompts for loading skills and reading their resources are off because these skills are trusted; no skill ships scripts.

The skills follow the open Agent Skills format, so the folders also work in other tools that support it, such as GitHub Copilot.

## Notes

- A learning sample, not a production system. Review every branch an agent creates before merging.
- Written against Agent Framework 1.x as documented on Microsoft Learn ("Agent Skills") in December 2026; check Learn if a parameter name has changed.

## Author

**Jashwanth** · [LinkedIn](https://www.linkedin.com/in/bhargava-jaswanth-ytla-2600b2b2/) · [GitHub](https://github.com/bytla1991)

MIT licensed.
