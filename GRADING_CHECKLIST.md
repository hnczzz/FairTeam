# Grading checklist
The final exam assigns 70% to the team report, 20% to media and 10% to the presentation. Bonus decisions belong to the instructor. Evidence below does not predict a grade.

| Instructor requirement | Weight | Implementation or evidence | Status and remaining work |
|---|---:|---|---|
| Working prototype: at least two key cases for a two-person team | Within 35% | All three original cases in [traceability](docs/requirements_traceability.md), [running screenshots](docs/screenshots/04_workload_before.png), [integration checks](tests/test_api.py) | VERIFIED locally |
| Description of key cases and user interface | 5% for UI text | [Implementation section](docs/final_report_implementation.md), Projects, Team, Tasks, Analytics and confirmation | Prepared for team report |
| UI snapshots | 5% | [Actual screenshots](docs/screenshots/), numbered captions in [Word report](docs/FairTeam_Final_Report_Implementation.docx) | Captured from Chrome |
| Development environment | 5% | [README](README.md), tested versions in [test results](docs/test_results.md), environment section of technical report | Verified on Windows |
| Front-end development | 10% | [Templates](templates/), [JavaScript](static/app.js), [real browser workflow](tests/browser_workflows.py) | VERIFIED desktop and mobile viewport |
| Back-end development including database design | 10% | [Routes](app.py), [schema](schema.sql), [ER diagram](docs/diagrams/database_er.svg), [API evidence](docs/api_documentation.md), database and rollback tests | VERIFIED |
| Extra key use cases | 5% each, max 10% | Third original UC moves an eligible task after human approval. See [algorithm](docs/reassignment_algorithm.md) and [confirmation capture](docs/screenshots/06_confirmation_dialog.png). | Implemented; instructor decides eligibility |
| Report title, member contributions, introduction, requirements, original low-fidelity work | Within team report | [Source guide](docs/midterm_sources.md), [original images](docs/assets/original/), delivered software credited as AI-assisted | Team to assemble and verify names and actual individual work |
| Human evaluation | 30% | [Repeatable session handoff](docs/evaluation_handoff.md) and safe reset | PENDING TEAM: goals (2%), at least five participants/selection (2%), tasks (3%), procedure (3%), data collection (10%), quantitative and qualitative results (10%) |
| Conclusion and future work based on findings | 5% | Technical limitations recorded; evaluation findings require actual study | PENDING TEAM |
| Showcase website | 10% | [Static website](docs/index.html), [site screenshot](docs/screenshots/09_project_showcase.png), original designs, working app screenshots and instructions | Local site VERIFIED. Real video and evaluation highlights still required for full website credit |
| Demo video | 10% | Insertion point in showcase and handoff | PENDING TEAM: record/edit actual 2–3 minute demonstration |
| GitHub project repository | 5% bonus | Private project repository [hnczzz/FairTeam](https://github.com/hnczzz/FairTeam), source and documentation on `main` | VERIFIED repository created and uploaded. Team to check instructor access; bonus is instructor-assessed |
| Final presentation | 10% | Working prototype available for demonstration | PENDING TEAM: slides, 8-minute talk, 2-minute Q&A, participation, upload and peer feedback |
| Final team submission | Course requirement | Editable implementation portion and technical evidence delivered | PENDING TEAM: merge one team report, verify contributions, submit team materials |
