# Browser verification
Windows 11, installed Google Chrome 158.0.8127.91 in headless mode. Playwright drove the real Flask server over loopback and compared selected results against its temporary, read-only-inspected SQLite file. The run captured ten real screenshots. Browser inspection on physical mobile hardware and other browser engines remains unverified.

~~~text
python tests/browser_workflows.py --capture --channel chrome
12 checks passed, 10 screenshots, zero unexpected browser diagnostics.
~~~

| Check groups | Observed result |
|---|---|
| 1. Homepage, keyboard skip link, project setup, Team, Tasks, Open Project | All views rendered. The project had four members and five stored tasks. |
| 2. Initial bars, preview, keep, reopen and cancel | Labels, pixel widths and API values agreed. Dismissal and cancel preserved all ownership and history. |
| 3. Confirm transfer | Exactly one task moved. The gap fell from 35 to 15 pp. One history event. Completion stayed 1/5. |
| 4. Create and edit project | Saved name/description checked in SQLite. |
| 5. Empty project, empty tasks, add/edit members | No-data message, no-owner guidance and edited role verified. |
| 6. Create task and use both filters | Task appeared with entered owner/estimate. Zero-task member appeared on Analytics. |
| 7. Edit difficulty, hours, status and owner | Six effort points and 100% task completion confirmed. No suitable move for completed work. |
| 8. Cancel and confirm task deletion | Cancel retained the task. Confirm removed it. |
| 9. Cancel and confirm reset | Original demo gap, ownership and empty history restored; second project's members preserved. |
| 10. Mobile viewport with touch | 390 × 844. Navigation, readable bars, confirmation cancellation, owner filter and member form submission worked without page-width overflow on checked views. |
| 11. Showcase | All 12 images loaded, in-page targets existed, relative assets and local links resolved. |
| 12. Showcase mobile width | Content fit 390 px. |

Desktop viewport was 1440 × 900. The script monitors browser JavaScript errors, console error messages, unexpected HTTP failures and failed requests. Navigation-aborted requests are ignored. Source: [browser_workflows.py](../tests/browser_workflows.py). [Captured files](screenshots/).
