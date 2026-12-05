# Running a FairTeam usability session
Use the [README](../README.md) to install Python dependencies and start `app.py`. Open http://127.0.0.1:5000/. Before the first session, open the demo and confirm that the gap is 35 percentage points. The working example uses four fictional team members. They are task owners in the demonstration.

## Starting each session
1. Create a separate study database before startup if desired. In PowerShell set `$env:FAIRTEAM_DB="$env:TEMP\fairteam-study.sqlite3"`. Use the same file for the sessions you intend to keep.
2. In **Data Mining Project**, choose **Reset Demo** and confirm. Verify Alex 45%, Emma 30%, David 15% and Mia 10%. The reset overwrites edits in this demo, including added members/tasks, and clears demo transfer history. Record the session observations outside the application before resetting.
3. For free exploration, use **Create Project** to make a separate practice project. Enter task and skill data using the UI. The demo reset leaves that project intact. To preserve a modified scenario, use a separate custom project.
4. If the server stops, reopen the same folder, select the same database path and repeat the startup command. Saved tasks and confirmed recommendations survive restarting. If the page is stale, refresh it before continuing.

## Three example participant tasks
Use neutral prompts and allow participants to decide how to navigate. Keep the prompts and starting conditions consistent across sessions.

| Use case | Participant goal | Observable outcome |
|---|---|---|
| Create/manage tasks | In a practice project, record a 2-hour Medium task due on a specified date, assign it, then change its status. | Correct task, estimate, difficulty, date, owner and status appear in Tasks. |
| View workload | Open the original demo. Identify the largest and smallest workload shares and explain what triggered the warning. | Participant identifies Alex, Mia and the 35-point difference. Record how they distinguish workload from task completion. |
| Review reassignment | Examine the proposed task move. Keep the current plan once, reopen it, then approve the transfer. | Only Debug and Test moves from Alex to Mia. The gap becomes 15 points. |

## Evaluation handoff
The final exam requires at least five actual participants and at least one task per implemented case. Use the team's Assignment 4 plan to settle goals, recruitment and measurement. In **pre-test**, collect the relevant background and explain the procedure. During the **test**, record success criteria, completion time, errors, help and observations. In **post-test**, collect satisfaction and participant comments. The colleague conducting the study writes the actual quantitative and qualitative analysis. Keep identifiable notes and recordings outside this repository.

## Adding the real materials
* Original design images are under `docs/assets/original/`. Running application captures are under `docs/screenshots/`.
* Edit the **Evaluation results** section of `docs/index.html` (id `evaluation`). Replace the placeholder with actual participant count, task completion, time, error observations, satisfaction and selected anonymized feedback. Place approved charts under `docs/assets/` and use relative paths.
* At `id="demo-video"`, replace the text with the team's recorded 2–3 minute video or its verified link. Reopen the static site and check the video and results on desktop and mobile.
* Confirm Liu's given name (“Alen” in the midterm report, “Alan” in the slides) and individual contributions before publishing. For source access, use the private [hnczzz/FairTeam](https://github.com/hnczzz/FairTeam) repository. Check that the intended reviewer has access before sharing the link.
* Merge the [implementation section](final_report_implementation.md) into the one team report. Finish evaluation-based conclusions, presentation and final submission with the team.
