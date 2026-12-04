# FairTeam
A smart assistant for group projects · University of Rochester · CSC 211 Human-Computer Interaction

FairTeam shows how much estimated work each member owns. Students create tasks, compare effort shares and approve or decline a skill-compatible transfer. The first launch creates the **Data Mining Project**, a repeatable four-person example.

## Launch on Windows
Open PowerShell in the folder containing `app.py`. Python 3.12 was used for acceptance.

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python app.py
~~~

Open **http://127.0.0.1:5000/** in a browser. Choose **Open Project** on the demo. For a new project, enter a name and deadline, choose **Create Project**, then add the members. All project data stays in `instance/fairteam.sqlite3`. Stop the server with Ctrl+C. Run the last command again to reopen the same database.

## Launch on macOS or Linux
Use an installed Python 3.12. These are the equivalent commands. The measured browser and restart checks ran on Windows.

~~~sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
~~~

The application initializes the schema and demo automatically. To run those steps separately, use the virtual environment's Python with `init_db.py` and then `init_demo.py`. Both are safe to run repeatedly. To use a different SQLite file set `FAIRTEAM_DB` before starting. To change the port set `FAIRTEAM_PORT`.

## Try the three use cases

1. **Manage tasks.** In Tasks, enter hours, difficulty, deadline and owner. Save, filter, edit or delete a task. In Team, set names, roles and comma-separated skills. Project settings holds the deadline and description.
2. **Read the workload.** Analytics shows hours, effort points, member shares, a gap and the completion count. The demo starts at 45%, 30%, 15% and 10%. The 35-point gap triggers a warning.
3. **Review a transfer.** Expand **Compare member percentages**. **Keep Current Tasks** dismisses the proposal. **Apply Suggestion** opens a confirmation dialog. Confirm “Debug and Test” from Alex to Mia to see a 15-point gap. **Reset Demo** in Analytics or Project settings restores the example after confirmation. Other projects are unaffected.

## Run the checks
Install `requirements-dev.txt` into the same environment. For Windows use

~~~powershell
.\.venv\Scripts\python -m pip install -r requirements-dev.txt
.\.venv\Scripts\python -m pytest -q --cov=services --cov-report=term-missing
.\.venv\Scripts\python tests/browser_workflows.py
~~~

The browser script starts a real temporary server, tries installed Chrome or Edge, then Playwright Chromium. If needed install a browser with `python -m playwright install chromium` using the environment's Python. The script uses a temporary database. Add `--capture` to replace the ten example PNGs with a fresh capture. On macOS or Linux substitute `.venv/bin/python`.

## Files
| Location | Contents |
|---|---|
| `app.py`, `validation.py` | HTML views, JSON routes, request transactions, input checks |
| `database.py`, `schema.sql`, `demo.py` | SQLite storage, constraints and repeatable demonstration |
| `services/` | Workload arithmetic and transfer ranking |
| `templates/`, `static/` | Jinja views, CSS, same-origin JavaScript |
| `tests/` | Database, arithmetic, API, integration and real browser checks |
| [Static showcase](docs/index.html) | Open directly, or visit http://127.0.0.1:5000/showcase/ while running |
| [Technical report](docs/final_report_implementation.md) | Implementation section, screenshots and test evidence |
| [Evaluation handoff](docs/evaluation_handoff.md) | Repeatable procedure and media insertion points |
| [Final delivery](FINAL_DELIVERY.md) | Full index, acceptance status and remaining work |

## Scope and troubleshooting
This is a single local classroom workspace. Opening an existing project implements the join/open flow. Anyone using this local instance can edit its projects. JavaScript must be enabled. Estimates depend on the team's input. The tool considers single-task moves. Completed tasks count toward assigned workload.

* **Module missing.** Use the same virtual environment for installation and startup.
* **Port in use.** In PowerShell run `$env:FAIRTEAM_PORT='5050'` before starting, then open port 5050.
* **No suitable reassignment.** Check task status, member skills and whether any single transfer strictly reduces the largest gap. Reset the demo to reproduce the original example.
* **Stale suggestion.** Close the dialog and reload Analytics. Review the new prediction before approving it.
* **Testing repeatedly.** Use the demo or a separately selected test database. Custom projects persist across restarts.

## GitHub handoff
If you work from the ZIP, extract it first. In the extracted folder, initialize history with `git init -b main`, `git add .` and `git commit -m "Import FairTeam technical delivery"`. The original local repository already has history and can skip this step.

The delivered project is a local Git repository on branch `main`. To publish after the team selects a destination and approves the included original design assets, create an empty GitHub repository and copy its clone URL. From this folder run `git remote add origin YOUR_COPIED_CLONE_URL`, `git remote -v` and `git push -u origin main`. Replace the placeholder with the real URL. In GitHub Pages choose the main branch and `/docs` for the static showcase if desired. Add the verified repository and website URLs to the showcase and grading checklist. Flask runs separately. Keep study records outside the repository.
