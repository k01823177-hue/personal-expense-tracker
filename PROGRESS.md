# PROGRESS — Personal Expense Tracker

**Iron rule for this laptop:** never use the terminal tool (fork errors / memory exhaustion). Use `execute_code` with pure Python: pathlib for files, `subprocess.run([...])` without shell, `powershell.exe -NoProfile` for Windows tasks.

## Done
- HERMES_PLAN.md read completely (sections 0-12, source documents included)
- PERMANENT RULE saved to memory (2026-12-24): no terminal, no unbrowse
- `run()` helper works: git 2.56.1 and hermes CLI v1.1.0 respond via subprocess

## Doing
- Section 0 setup: PROGRESS.md, AGENTS.md, run.bat, kanban settings, skills/team check

## Next
- Verify the three docs open (instruction.pdf, New_List_Problem_Statements (1).xlsx, AI Skill Lab Report format.docx)
- T1: folders, venv, Git, .gitignore, requirements.txt

## Blocked
- none

## Tasks (Section 7)
| ID | Task | Owner | Status | Done when |
|----|------|-------|--------|-----------|
| T1 | Folders, venv, Git, .gitignore, requirements.txt | Hermes | todo | Clean install works |
| T2 | SPEC.md from section 6 | AI Studio | todo | Spec reviewer says PASS |
| T3 | Database tables and seed | Antigravity | todo | Tests prove constraints reject bad data |
| T4 | Error format and schemas | Antigravity | todo | Validation tests pass |
| T5 | Create and read endpoints | Antigravity | todo | Tests pass, /docs shows them |
| T6 | Update and delete endpoints | Antigravity | todo | 200, 204, 404, 422 tested |
| T7 | Search, filter, summaries | Antigravity | todo | Totals checked by hand on sample data |
| T8 | API client and Add screen | OpenCode | todo | Adds through API only |
| T9 | Records screen with edit and delete | OpenCode | todo | Changes show at once |
| T10 | Search screen and dashboard | OpenCode | todo | Numbers match the API |
| T11 | UI polish | Kombai advice, OpenCode | todo | Consistent layout |
| T12 | Full tests, coverage, edge cases | Kilo | todo | All pass, coverage recorded |
| T13 | Exploratory testing (dogfood) | Goose or Hermes | todo | Bugs fixed or listed |
| T14 | Screenshots and README | Goose, Freebuff | todo | Every screen, /docs, database rows |
| T15 | GitHub push check | Hermes | todo | Link opens when signed out |
| T16 | Report | AI Studio drafts, Hermes fills DOCX | todo | Section 9 complete |
| T17 | Final audit | Subagent reviewers | todo | Section 12 passes |
