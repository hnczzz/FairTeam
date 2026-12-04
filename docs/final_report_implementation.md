# FairTeam

## Working Prototype and Implementation

FairTeam helps students decide whether to move work before a project deadline. A team enters the hours and difficulty it expects for each task. The dashboard shows how much of the total effort each person owns. If the gap is large enough, the team can review a transfer and decide whether to make it. These three actions follow the midterm design.[^midterm]

### Description of the Implemented Key Use Cases

#### Use Case 1. Create and Manage Tasks

A team opens a local project or creates one with a deadline. It adds members and skills, then saves each task with an owner, estimated hours, difficulty and due date. For example, assigning two hours of medium-difficulty testing to Alex creates three effort points. The task list shows the saved record. Students can later edit their estimates, change the owner or status, and delete a task. Reopening the project retrieves the same records from SQLite.

#### Use Case 2. View Workload and Warnings

A student opens Analytics to see work that a task count could hide. Each member has a labeled bar, a percentage, estimated hours and effort points. The Data Mining Project initially gives Alex 45% and Mia 10%. Their 35-percentage-point gap triggers a warning. A separate completion count tells the team how much of its task list it has finished.

#### Use Case 3. Review and Apply Reassignment

The team reviews a proposed task, both owners and the predicted change in the gap. In the demo, Mia has the testing skill needed for Debug and Test. Keeping the current tasks or canceling leaves Alex as the owner. Confirming changes this task to Mia, records the decision and reduces the gap to 15 points. A balanced project ends the recommendation process.

### A Text Description of the User Interface

Projects lists saved projects and gives the team a way to start another. Inside a project, the navigation connects Tasks, Team and Analytics. Team shows names, roles and skills in one place. Tasks pairs each estimate with its difficulty, deadline, assignee and status. Filtering by owner or status narrows the task list without changing any records.

Analytics uses the colored workload bars from the original prototype. The labels let students read each share without relying on color. The warning describes the distribution for the whole team. The suggestion shows the move and its effect before the team decides. Applying a suggestion opens a confirmation dialog naming the task and both owners. The updated view shows the new status and project progress.

### Snapshots of the User Interface

Figures 1 through 8 follow the demonstration project from setup to the confirmed transfer. The accompanying screenshots directory contains the original captures at their full resolution.

![Project details with the project setup form and team member list](screenshots/01_project_setup.png)

*Figure 1. Project setup (Use Case 1). Project details shows the demo’s saved information and its current team. A student can edit the deadline or add a member from here.*

#### Team and task entry

![Working team management view](screenshots/02_team_management.png)

*Figure 2. Team management (Use Case 1). Roles and stored skills give the team a record of who can take on each kind of work.*

![Working task management view](screenshots/03_task_management.png)

*Figure 3. Task management (Use Case 1). The task form records the estimated hours, difficulty, owner and deadline that the dashboard needs.*

#### Workload and the proposed transfer

![Initial workload with a 35-point gap](screenshots/04_workload_before.png)

*Figure 4. Initial workload (Use Case 2). The four shares are 45%, 30%, 15% and 10%. The dashboard flags the 35-point gap.*

![Recommendation to transfer Debug and Test](screenshots/05_reassignment_suggestion.png)

*Figure 5. Reassignment proposal (Use Case 3). FairTeam shows the proposed move of Debug and Test from Alex to Mia and the resulting distribution.*

#### Confirmation and the updated workload

![Confirmation dialog identifying the task and owners](screenshots/06_confirmation_dialog.png)

*Figure 6. Transfer confirmation (Use Case 3). The team can cancel or approve the named change before the application saves it.*

![Updated workload with a 15-point gap](screenshots/07_workload_after.png)

*Figure 7. Updated workload (Use Cases 2 and 3). Alex and Emma each hold 30%, David holds 15%, and Mia holds 25%. The dashboard shows a balanced distribution.*

#### Project progress

![Completion progress after reassignment](screenshots/08_project_progress.png)

*Figure 8. Project progress (Use Cases 2 and 3). The team can check completion separately after transferring ownership. Moving a task preserves its status.*

### Implementation Method

#### Development Environment

The prototype ran on a 64-bit Windows workstation with an Intel Core i9-14900KF processor. The application uses Python 3.12.10, Flask 3.1.3, Jinja templates and the SQLite 3.49.1 library included with this Python build. HTML, CSS and vanilla JavaScript run in the browser. Git tracks the source, pytest verifies the backend, and Playwright drives Chrome for browser checks.

From the repository root on Windows, create an isolated environment and run the following commands. Startup creates the SQLite file and seeds the demo only if it is missing. Open http://127.0.0.1:5000/ and select Data Mining Project. The README includes the equivalent commands for macOS and Linux.

```text
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python app.py
```

#### Front-end Development

Flask renders the initial page with Jinja. The route reads the selected project, members and tasks before it builds the HTML. Templates share the navigation and stylesheet. The task and team forms send JSON to project-specific endpoints. A successful write reloads the current project view with the saved values. If validation fails, the form can show which field needs attention.

The length of each bar follows the member’s displayed share. Text states the percentage and effort, while a separate label describes the balance status. The suggestion panel uses the same server-side rules as the API. Hiding the proposal or canceling the dialog makes no ownership change.

![Flow between student, browser, Flask application, workload and reassignment engines, and SQLite](diagrams/architecture.png)

*Figure 9. Application architecture. The Flask layer reads SQLite and calls the calculation services. The browser receives the resulting page or JSON response.*

#### Back-end Development

The app.py application factory opens a connection for each data request. Routes validate the project and the record being edited. Task creation checks that the owner belongs to the same project, the date is valid, and hours are positive and finite. The API accepts known fields and binds their values to SQL placeholders. Browser writes send JSON and a custom same-origin header. Field errors return HTTP 422 so the browser can identify the invalid input.

Read requests use a transaction so all values on a page come from the same snapshot. Writes start with BEGIN IMMEDIATE. SQLite serializes writers, and a failed operation rolls back. This prevents a successful-looking transfer from leaving a changed owner without the matching history row.

#### Workload calculation and recommendation

The workload module multiplies estimated hours by 1 for Low difficulty, 1.5 for Medium, or 2 for High. It sums effort by owner and divides by total team effort to get each person’s share. A member with no tasks receives zero effort. All assigned tasks count, including completed tasks. The deadline and skill fields affect recommendations only.

The comparison uses rational numbers until the result is displayed. A highest-minus-lowest gap of exactly 20 percentage points triggers the warning. For display, the code allocates 1,000 tenths of a percent. It gives each member the whole tenths of their share and assigns the remaining tenths by largest fractional remainder, breaking ties by member ID. The labels total 100% for a project with work. Empty projects and one-member teams receive a message explaining what data is missing.

![Workload calculation, including insufficient-data and threshold decisions](diagrams/workload_flow.png)

*Figure 10. Workload calculation. Estimated effort determines member shares, and the exact gap determines the message.*

The reassignment module tries each unfinished task with each lighter-loaded member who has every required skill. It normalizes case and spacing in skill names. Tasks with no required skills are open to any otherwise eligible member. The function simulates one transfer at a time and keeps moves that strictly reduce the gap. It ranks by the smallest resulting gap, earliest deadline, task ID and recipient ID, in that order. If no move qualifies, the team sees that no suitable reassignment was found.

#### Approval and persistence

![Recommendation, rejection, confirmation, and atomic transfer](diagrams/reassignment_flow.png)

*Figure 11. Recommendation and approval. The service simulates transfers in memory. The route rechecks the selected proposal inside a write transaction after confirmation.*

Each suggestion includes the project revision, task ID and both owner IDs. When a student confirms, the server recomputes the best eligible move while holding the write transaction. If any identifier or the revision differs, it returns HTTP 409 and asks the student to review the current assignment. Otherwise, it changes one owner, adds one history row, increments the project revision and returns the recalculated workload.

#### Database Design

The default database file is instance/fairteam.sqlite3. The projects table holds the project name, course, description, deadline and revision. Its unique demo flag identifies the only project a reset may restore. Members belong to one project and store a name, role and skills. Tasks belong to a project and store the owner, estimate, difficulty, required skills, deadline and status. A composite foreign key binds the task owner to a member of the same project.

Every connection enables foreign keys. Schema checks constrain effort inputs, difficulty and task status. The reassignment_history table records both owners, the old and new gaps, a timestamp and snapshots of the names. Deleting the task clears its optional task reference while keeping its history readable.

#### Database relationships

![Database ER diagram covering projects, members, tasks, and reassignment history](diagrams/database_er.png)

*Figure 12. Entity relationships. PK marks a primary key and FK marks a foreign key. Each task has one owner, while each saved transfer refers to a previous owner and a new owner.*

#### Extra Use Cases

The course asks teams of two to implement at least two key use cases. The third use case extends workload viewing into a decision the team can act on. It finds a qualified recipient, estimates how much the gap would change and records the transfer when the team agrees. The instructor determines whether this use case earns extra credit.[^rubric]

### Software Verification

The automated backend suite passed 50 tests with zero failures or skips. It covers task and project changes, project isolation, the exact warning threshold, empty states, rounding, candidate ranking, stale approval and rollback. Tests create separate SQLite files. All 76 measured statements in services/workload.py and services/reassignment.py ran, giving 100% statement coverage for these two modules.

Playwright ran 12 groups of checks in Chrome 158.0.8127.91 at 1440 × 900 and at a 390 × 844 mobile viewport. The browser workflows covered task entry, team management, the before and after workload, rejection, confirmation, demo reset and the project showcase. The run captured ten screenshots and logged zero unexpected browser errors. The team still needs the course’s separate study with real participants.

| Demo measure | Before approval | After approval |
| --- | --- | --- |
| Alex | 9 points (45%) | 6 points (30%) |
| Emma | 6 points (30%) | 6 points (30%) |
| David | 3 points (15%) | 3 points (15%) |
| Mia | 2 points (10%) | 5 points (25%) |
| Total effort | 20 points | 20 points |
| Workload gap | 35 percentage points | 15 percentage points |
| Task progress | 1 of 5 complete | 1 of 5 complete |

To repeat the result, open Analytics for the reset demo. Review Debug and Test, select Apply Suggestion and confirm the proposed transfer. To repeat the automated checks, install requirements-dev.txt and run the commands below from the repository root. The browser script uses its own database and a locally available Chromium browser.

```text
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest --cov=services --cov-report=term-missing
.venv\Scripts\python tests/browser_workflows.py
```

#### Known limitations

The local workspace has no accounts or role-based access. A person with access to the running application can edit its projects. Suggestions depend on the team’s estimates and exact skill names. The engine considers one task per move, so a larger reorganization may improve a project even when no single transfer qualifies.

#### Showcase and mobile snapshots

![Desktop view of the separate FairTeam project showcase](screenshots/09_project_showcase.png)

*Figure 13. Project showcase. The separate site introduces FairTeam, provides the original design materials and presents the working prototype for the three use cases.*

![FairTeam workload overview in a narrow mobile viewport](screenshots/10_mobile_layout.png)

*Figure 14. Mobile Analytics (Use Case 2). The 390-pixel viewport stacks the workload card above the proposed transfer so the team can read them in order.*

[^midterm]: FairTeam, “A Smart Assistant for Group Projects,” CSC 211 midterm report, 3, 6–10, and midterm presentation, slides 5, 12–13.
[^rubric]: University of Rochester, CSC 211, “Final Exam Requirements,” 1–2.
