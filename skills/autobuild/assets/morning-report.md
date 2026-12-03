# Autobuild report: <plan title>

**Branch:** autobuild/<plan-name>-<date>
**Finished:** <date and time>
**Final tests:** <passed / failed, with the summary line>

## Done
| id | task | commit |
|----|------|--------|
| T1 | <…> | <commit message> |

## Blocked
| id | task | why |
|----|------|-----|

## Skipped (needs a person)
| id | task | what is needed |
|----|------|----------------|

## Open questions
- <Decisions you could not make, and what each one blocks.>

## How to review
1. Check out the branch: `git checkout autobuild/<plan-name>-<date>`
2. Run the tests: `<test command>`
3. Read the commits one by one, then open a pull request if you are happy.
