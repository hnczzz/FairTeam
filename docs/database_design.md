# Database design
[ER diagram](diagrams/database_er.svg) · [Editable diagram](diagrams/database_er.mmd) · [Authoritative schema](../schema.sql)

| Table | Columns | Purpose and constraints |
|---|---|---|
| projects | id, name, course, description, due_date, is_demo, revision, created_at, updated_at | Integer primary key. Nonblank name. Unique partial index permits one marked demo. Revision advances on edits to the project or its records. |
| members | id, project_id, name, role, skills, created_at | Integer PK. Project FK. Nonblank name. The unique (project_id,id) pair is used as a parent key for project-scoped ownership. |
| tasks | id, project_id, assigned_member_id, name, description, estimated_hours, difficulty, required_skills, due_date, status, created_at, updated_at | Integer PK, project FK and composite owner FK. Hours are positive and ≤10,000,000. Difficulty and status use checked enumerations. Project and owner are indexed. |
| reassignment_history | id, project_id, task_id, task_name, previous_owner_id, new_owner_id, previous_owner_name, new_owner_name, previous_workload_gap, new_workload_gap, created_at | One row per confirmed recommendation. Project FK and two project-scoped member FKs. Nullable task FK becomes NULL if the task is deleted. Name snapshots keep the event readable. |

IDs autoincrement. Each project can have many members, tasks and transfer events. Each saved task has exactly one member of the same project. Project foreign keys specify cascading deletion at schema level. The interface exposes no project/member delete action. A manual owner edit changes the task directly. The history view records approvals of generated suggestions.

The API checks real ISO dates, canonicalizes comma-separated skills, accepts up to six fractional digits for hours and checks project membership. Date validity is an application check. Timestamps use SQLite CURRENT_TIMESTAMP (UTC). `database.connect` enables foreign keys on every connection. Values are parameterized. SQL identifiers in shared functions come from fixed application field and table names.

The default path is `instance/fairteam.sqlite3` beside the source. `init_db.py` creates missing tables, and `init_demo.py` populates the flagged demo if absent. A confirmed reset clears only that project's history, tasks and members, restores its metadata and advances its revision. Tests use independent temporary files. A failed write rolls back the complete request.
