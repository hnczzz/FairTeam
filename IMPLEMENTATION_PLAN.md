# Implementation plan
The supplied workspace contained empty work and output folders. Git reported no repository and there were no application files, dependencies, or tests. The report and slides supply the original interface and worked example. The final exam sheet supplies grading criteria.
1. Start a new local repository, define SQLite constraints and write project, team, task and demo operations. Verify persistence, ownership isolation and rollback.
2. Compute effort, percentages and warnings from stored rows. Verify the exact 20-point threshold and all empty states.
3. Simulate one skill-compatible transfer at a time. Verify deterministic ranking, unchanged data on rejection, revision checks and atomic approval.
4. Build Flask/Jinja pages around project setup, task management, team and analytics. Confirm the worked example changes from a 35-point gap to 15.
5. Run isolated pytest cases, actual desktop/mobile browser workflows and screenshot capture. Fix failures and repeat.
6. Assemble the static showcase, diagrams, implementation report, traceability and grading evidence. Check a fresh checkout and hand off the demo for real participant sessions.

Runtime dependencies are Python, Flask and built-in SQLite. Tests use pytest, coverage and Playwright. Risks include misleading rounded threshold decisions, stale browser suggestions, a reset affecting other projects and screenshots diverging from stored data. Acceptance requires direct tests of those cases and real UI evidence. Human evaluation, presentation, video and public submission remain team work.
