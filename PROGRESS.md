# PROGRESS — Personal Expense Tracker

**Iron rule for this laptop:** never use the terminal tool (fork errors / memory exhaustion). Use `execute_code` with pure Python: pathlib for files, `subprocess.run([...])` without shell, `powershell.exe -NoProfile` for Windows tasks.

## Done
- HERMES_PLAN.md read completely (sections 0-12, source documents included)
- PERMANENT RULE saved to memory (2026-12-24): no terminal, no unbrowse
- `run()` helper works: git 2.56.1 and hermes CLI v1.1.0 respond via subprocess

## Doing
- T15 GitHub push check: remote added, push waiting on your GitHub sign-in/PAT (section 11 — no credential helper configured)
- T16 Report: waiting on you to check college details and USN on cover (section 11)

## Next
- Opened all three docs: instruction.pdf (PDF structure OK; text quoted verbatim in plan), xlsx (valid), docx report template (cover + rubric table + header/footer/logo media found)
- T2: SPEC.md drafted from plan section 6 (commit 563f589); spec-reviewer subagent reviewing, awaiting verdict

## Blocked
- none

## Tasks (Section 7)
| ID | Task | Owner | Status | Done when |
|----|------|-------|--------|-----------|
| T1 | Folders, venv, Git, .gitignore, requirements.txt | Hermes | done | Clean install works (commit a621d50; streamlit 1.69.0, uvicorn 0.54.0, pytest OK) |
| T2 | SPEC.md from section 6 | AI Studio | doing | Spec reviewer FAIL (5 gaps); SPEC.md fixed & committed (1ec4877); re-review dispatched (deleg_b7157c19), awaiting verdict |
| T3 | Database tables and seed | Hermes (Antigravity CLI not installed) | done | 8 tests pass, commit e2871e5 |
| T4 | Error format and schemas | Hermes | done | 11 tests pass, commit 9d8b5bf |
| T5 | Create and read endpoints | Hermes | done | 13 tests pass, commit fa7358d |
| T6 | Update and delete endpoints | Hermes | done | 17 tests pass, commit d2fa670 |
| T7 | Search, filter, summaries | Hermes | done | 19 tests pass, totals verified, commit 3d0789a |
| T8 | API client and Add screen | Hermes | done | Imports OK, commit 05d76d0 |
| T9 | Records screen with edit and delete | Hermes | done | Edit/delete dialogs, commit 39be6e2 |
| T10 | Search screen and dashboard | Hermes | done | 4 screens working, commit 177a49d |
| T11 | UI polish | Hermes (Kombai not consulted) | done | Consistent styling, API banner, commit fb25831 |
| T12 | Full tests, coverage, edge cases | Hermes | done | 38 passed, 95% coverage, commit a4a93c6 |
| T13 | Exploratory testing (dogfood) | Hermes | done | 1 bug found & fixed (validation error format), commit 986fb87 |
| T14 | Screenshots and README | Hermes | done | 5 screenshots + README, commit 5e24665 |
| T15 | GitHub push check | Hermes | todo | Link opens when signed out |
| T16 | Report | AI Studio drafts, Hermes fills DOCX | todo | Section 9 complete |
| T17 | Final audit | Subagent reviewers | todo | Section 12 passes |
