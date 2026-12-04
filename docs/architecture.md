# Architecture
A desktop or mobile browser requests a project view from Flask. Each request reads one SQLite snapshot. Jinja renders forms, lists, bars and the current recommendation from those rows. The static showcase also works as a standalone folder. [Architecture diagram](diagrams/architecture.svg) · [Editable source](diagrams/architecture.mmd).

| Layer | Modules | Responsibility |
|---|---|---|
| Presentation | `templates/`, `static/app.css`, `static/app.js` | Show the current project, validate required inputs, filter tasks already on screen and ask for confirmation. Native dialogs support Escape and Cancel. |
| Application | `app.py`, `validation.py` | Route HTML and JSON, scope every resource, validate fields and finish a whole request as one transaction. |
| Rules | `services/workload.py`, `services/reassignment.py` | Aggregate every assigned task, compare the exact gap, simulate eligible moves and rank them. |
| Storage | `database.py`, `schema.sql`, `demo.py` | Open SQLite with foreign keys, enforce ownership, initialize and reset the demo. |

A task save sends JSON to the project task endpoint. The server validates the owner against the same project and writes the task together with a revision change. The browser reloads the view with a success notice. Filters and suggestion dismissal work immediately in the browser. Session storage carries only the success message across the reload.

Analytics sends identical stored rows to the calculation and suggestion functions. A displayed prediction includes its revision. Approving it takes a SQLite write lock, reads current rows again and computes the current valid move. Only an exact match updates the task and inserts history. A stale tab receives HTTP 409, and an insert failure rolls back both writes.

The app binds to loopback by default. It has no authentication or public deployment configuration. Data remains available when the process stops because each successful write has been committed to the database file.
