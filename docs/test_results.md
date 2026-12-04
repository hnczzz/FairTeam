# Software verification results
Acceptance was performed on Windows 11 x64, Python 3.12.10, Flask 3.1.3, SQLite 3.49.1, pytest 9.2.0, pytest-cov 7.1.0 and Playwright 1.65.3. Git was 2.56.0.windows.4. The full desktop run used installed Google Chrome 158.0.8127.91. The mobile run used a touch-enabled Chrome viewport.

| Check | Observed result |
|---|---|
| Isolated pytest suite | 50 collected, 50 passed, 0 failed, 0 skipped |
| Workload statement coverage | 43/43 |
| Reassignment statement coverage | 33/33 |
| Combined rule statement coverage | 76/76 (100%). Coverage was scoped to `services/`. |
| Real browser | 12 grouped checks passed; ten captured views; zero unexpected console, JavaScript, HTTP or request failures |
| Two real server processes | Created the demo, wrote a confirmed transfer, terminated process 1, launched process 2 using the same temporary database, verified the owner, 15-point gap and one history row |
| Fresh environment | New Python venv installed only requirements-dev.txt, which includes the runtime requirements. `pip check` reported no broken requirements. A clean local Git clone ran all 50 tests, the Chrome checks and the two-process restart check. |

## Reproduction
From the repository root, use the virtual environment described in the README.

~~~sh
python -m pip check
python -m pytest -q --cov=services --cov-report=term-missing
python tests/browser_workflows.py --channel chrome
python tests/restart_smoke.py
~~~

Software acceptance checkout: `38896a1`. Later delivery-only documentation is indexed in FINAL_DELIVERY.md. The clean-clone pytest run took 2.08 s, excluding browser work. Tests allocate temporary database files. Normal project records were left intact.

## What was exercised
* [Database tests](../tests/test_database.py) cover idempotent initialization, real file persistence, positive effort/valid enum constraints, same-project ownership, rollback and demo reset isolation.
* [Rule tests](../tests/test_rules.py) cover difficulty weights, fractional effort, empty and single-member states, zero-task members, completed tasks, rounding, exact threshold decisions, skill subsets, missing skills, orphan input, no improving move, deadline/ID ties and pure simulation.
* [API and integration tests](../tests/test_api.py) check validation, HTTP statuses, project/member/task CRUD, project separation, stale/cross-project/canceled approval, real worked-example values, saved history, task deletion with retained audit labels, write rollback and concurrent duplicate approval. A new custom project goes through all three use cases and survives resetting the demo.
* [Browser evidence](browser_results.md) includes setup, task management, status changes, mathematical bars, cancellation and approval. Screen captures appear in [screenshots/](screenshots/). [Restart check](../tests/restart_smoke.py) uses actual subprocesses, a temporary database and an unused loopback port.

## Issues found and limits
A review of detached recommendation inputs identified an unhandled owner ID. The recommendation engine now ignores orphan tasks, with a regression assertion. The live database separately rejects that relationship. The initial restricted-shell browser launch did not return useful diagnostics, and the restricted-shell restart check could not reach its loopback server. Both checks completed using local process/network permissions. A fresh clone reproduced the final passing results.

No unresolved critical failure was observed in the tested paths. Safari, Firefox, physical phones, assistive-technology user testing, macOS and Linux remain unverified. Usability findings, timings and satisfaction scores require actual study participants.
