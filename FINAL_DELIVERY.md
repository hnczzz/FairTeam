# FairTeam technical delivery

## 1. Project Summary
The local Flask and SQLite application implements the three workflows from the midterm design. The package includes a separate static showcase, ten real screenshots, editable diagrams, an editable implementation report, repeatable demonstration data and independent test evidence.

## 2. Completed Features
Create and edit projects and team members. Create, filter, edit, manually reassign, complete and delete tasks. Compare weighted effort across all members. Review a ranked, skill-compatible transfer, keep the current plan or explicitly confirm the change. Read the updated progress and history. Reset the demo without altering other projects.

## 3. File Structure
| Path | Contents |
|---|---|
| `app.py`, `validation.py` | Flask request lifecycle, JSON and HTML routes, validation |
| `schema.sql`, `database.py`, `demo.py`, `init_db.py`, `init_demo.py` | Persistent storage and repeatable demo |
| `services/`, `templates/`, `static/` | Rules, views and browser interactions |
| `tests/` | Unit, integration, restart and browser acceptance |
| `docs/` | Showcase, screenshots, technical report, source notes and diagrams |
| `IMPLEMENTATION_PLAN.md`, `TASK_CHECKLIST.md`, `GRADING_CHECKLIST.md` | Baseline, task status and grading evidence |

## 4. Installation and Launch Commands
Extract the delivery ZIP and open PowerShell in the FairTeam directory.

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python app.py
~~~

On macOS or Linux use `python3.12 -m venv .venv`, `.venv/bin/python -m pip install -r requirements.txt` and `.venv/bin/python app.py`. See [README](README.md) for initialization, tests, changing the port and recovery.

## 5. Application Access
Local application: http://127.0.0.1:5000/. Local showcase: http://127.0.0.1:5000/showcase/. To open the showcase independently, open [docs/index.html](docs/index.html). Select **Open Project** in **Data Mining Project**, then **Apply Suggestion** to preview confirmation or **Keep Current Tasks** to dismiss the suggestion. Use **Reset Demo** before a new demonstration.

## 6. Automated Test Results
**50 passed, 0 failed, 0 skipped** on the clean checkout. `python -m pytest -q --cov=services --cov-report=term-missing` measured 76/76 statements across workload and reassignment. `python tests/restart_smoke.py` separately verified the persisted owner, gap and history across actual server processes. [Results and limitations](docs/test_results.md).

## 7. Browser Test Results
**12 groups passed** in Chrome 158.0.8127.91, at 1440 × 900 and a 390 × 844 touch viewport. Real UI interactions covered CRUD, filters, empty states, workload bars, keep, cancellation, confirmation, safe reset and the static site. Ten screenshots were saved under [docs/screenshots](docs/screenshots/). Zero unexpected console errors, script exceptions, request failures or HTTP errors. Firefox, Safari and physical phones remain unverified. Reproduce with `python tests/browser_workflows.py --channel chrome`. [Browser evidence](docs/browser_results.md).

## 8. Demo Scenario Verification
| Member | Original effort and share | After confirmed transfer |
|---|---:|---:|
| Alex | 9 pts / 45% | 6 pts / 30% |
| Emma | 6 pts / 30% | 6 pts / 30% |
| David | 3 pts / 15% | 3 pts / 15% |
| Mia | 2 pts / 10% | 5 pts / 25% |

“Debug and Test” is 2 hours at Medium difficulty, or 3 points. The original 35-point gap triggers the warning. After confirmation the gap is 15 points and the dashboard displays “Workload is balanced.” Total effort remains 20 points. The database records one transfer. [Before](docs/screenshots/04_workload_before.png) · [After](docs/screenshots/07_workload_after.png).

## 9. Technical Report Location
[Editable Word implementation report](docs/FairTeam_Final_Report_Implementation.docx) and [Markdown implementation report](docs/final_report_implementation.md). Both include the implemented use cases, UI snapshots, development environment, front end, back end, database design, possible bonus case and software verification.

## 10. Documentation Location
[Architecture](docs/architecture.md) · [Database design](docs/database_design.md) · [JSON API](docs/api_documentation.md) · [Workload algorithm](docs/workload_algorithm.md) · [Reassignment algorithm](docs/reassignment_algorithm.md) · [Diagrams](docs/diagrams/) · [Test results](docs/test_results.md) · [Traceability matrix](docs/requirements_traceability.md) · [Grading checklist](GRADING_CHECKLIST.md) · [Design decisions](docs/design_decisions.md).

## 11. GitHub Status
A local Git repository on branch main has commits. No remote is configured for the delivered repository. No project GitHub publication or Pages deployment was performed. The source ZIP contains the tracked project files; Git history is in the accompanying local project folder. [Repository publication instructions](README.md) describe how to connect the chosen destination. The repository bonus depends on the actual GitHub repository.

## 12. Other Team Member Handoff
Launch using section 4, open the demo and confirm **Reset Demo** before a new session. [Evaluation handoff](docs/evaluation_handoff.md) supplies neutral task goals, observation criteria, restart instructions and the exact locations for inserting real evaluation highlights and the actual video. [Original materials](docs/assets/original/) and [real screenshots](docs/screenshots/) are available separately. The team must confirm Liu's given-name spelling and the final individual contribution statements.

## 13. Remaining Work
* **Technical issues.** No open critical failure in the accepted paths. This local single-instance prototype has no user accounts, remote collaboration, multi-task swaps or measurement of actual labor.
* **Environment and verification limits.** The measured platform was Windows and Chrome. Cross-engine, physical-device and screen-reader evaluations remain open.
* **Team work.** Recruit at least five real participants, run the study, analyze results and complete the evaluation-based conclusion. Record the demonstration and prepare/deliver the presentation. Insert the real media and results into the showcase.
* **Submission.** Confirm names and contributions, create the actual GitHub repository if pursuing the bonus, finish the single team report and submit the required materials. No external submission or publication has been made.

## 14. Final Acceptance Status
| Mandatory feature group | Status | Evidence |
|---|---|---|
| Startup, initialization, clean install, relaunch and file persistence | VERIFIED | [Acceptance](docs/test_results.md), two-process restart check |
| Project and team create/open/edit, assigned task CRUD, manual reassignment, status and filters | VERIFIED | API integration plus real-browser CRUD |
| Field validation, same-project ownership, parameterized writes, constraints and transactions | VERIFIED | Database, validation, rollback and isolation checks |
| Weights, rounding, empty/single cases, zero-task members and exact warning threshold | VERIFIED | 43/43 workload statements covered, threshold cases and rendered bars |
| Eligible transfers, skill subsets, ranking, preview, keep, cancel, confirmation and stale rejection | VERIFIED | 33/33 reassignment statements covered, API and browser evidence |
| Original before/after values, stored history, progress, safe repeated demo reset | VERIFIED | Exact-value test, desktop browser, restart and custom-project isolation |
| Required views, functional navigation, forms, focus, success/error feedback, desktop/mobile layout | VERIFIED | Source inspection, browser interactions, keyboard skip link and dialog focus, field/API validation, 10 screenshots |
| Local showcase, original prototypes, real application images, responsive navigation, launch directions and future insertion points | VERIFIED | 12 images and local asset/link checks in browser |
| Implementation report, API/database/rules docs, four editable diagrams, test report, traceability, grading and evaluation handoff | VERIFIED | Document/asset audit and rendered Word report |
| Local Git repository preparation | VERIFIED | Local commits and clean-clone acceptance |
| Actual human study, real results, demo video, presentation and public GitHub/Pages | NOT IMPLEMENTED | Team-owned or publication-dependent work listed above |
