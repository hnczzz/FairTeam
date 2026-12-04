# JSON API

The UI reads project views through Flask/Jinja and sends changes through these JSON endpoints. All paths below are relative to the local server. GET has no body. Every write, including DELETE, requires a JSON object, Content-Type: application/json and X-FairTeam-Request: 1. A supplied Origin must match the server. PUT replaces editable fields. Server-managed IDs, timestamps, demo flags and revision cannot be set through a form.

In the URL signatures, p is a project ID, m is its member ID and t is its task ID. The concrete requests and successful responses below were captured against one temporary demo database. IDs and dates can differ after reset. JSON arrays are abbreviated to one actual item where indicated.

**Error contract.** Errors have the shape `{"error":"Check the highlighted fields.","fields":{"name":"This field is required."}}`. GET can return 404 for a missing or foreign resource. Write routes also return 400 for malformed JSON or missing confirmation, 403 for a missing header or foreign origin, 413 for an oversized request, 415 for the wrong content type, 422 for invalid input and 503 if the database operation fails. A stale or mismatched suggested transfer returns 409 and commits no changes. Unsupported methods return 405. A DELETE success has no response body.

**Field rules.** Projects require name and due_date. Course and description are optional. Members require name, with optional role and skills. Tasks require name, assigned_member_id, estimated_hours, difficulty and due_date. Description and required_skills are optional. Status defaults to Not Started. Valid statuses are Not Started, In Progress and Completed. Difficulties are Low, Medium and High. Skills are comma-separated strings. Dates use YYYY-MM-DD. Estimated hours must be positive, no larger than 10,000,000 and have at most six fractional digits.

**Calling an endpoint from the browser console.** While the local app is open, run `await (await fetch('/api/projects')).json()`. For a write, pass the method, both headers and `body: JSON.stringify(theObject)` in the second argument to fetch.

## GET /api/projects

List all projects.

Example request `GET /api/projects`

Response 200.

~~~json
[
  {
    "course": "CSC 240",
    "created_at": "2026-12-04 17:26:53",
    "description": "Analyze a dataset and present the team's findings.",
    "due_date": "2026-12-14",
    "id": 1,
    "is_demo": 1,
    "name": "Data Mining Project",
    "revision": 1,
    "updated_at": "2026-12-04 17:26:53"
  }
]
~~~

## POST /api/projects

Create a project.

Example request `POST /api/projects`

~~~json
{
  "name": "Field study",
  "due_date": "2027-03-01"
}
~~~

Response 201.

~~~json
{
  "course": "",
  "created_at": "2026-12-04 17:26:53",
  "description": "",
  "due_date": "2027-03-01",
  "id": 2,
  "is_demo": 0,
  "name": "Field study",
  "revision": 0,
  "updated_at": "2026-12-04 17:26:53"
}
~~~

## GET /api/projects/{p}

Read a project's metadata.

Example request `GET /api/projects/2`

Response 200.

~~~json
{
  "course": "",
  "created_at": "2026-12-04 17:26:53",
  "description": "",
  "due_date": "2027-03-01",
  "id": 2,
  "is_demo": 0,
  "name": "Field study",
  "revision": 0,
  "updated_at": "2026-12-04 17:26:53"
}
~~~

## PUT /api/projects/{p}

Replace project details.

Example request `PUT /api/projects/2`

~~~json
{
  "name": "Field study",
  "due_date": "2027-03-01",
  "course": "CSC 211"
}
~~~

Response 200.

~~~json
{
  "course": "CSC 211",
  "created_at": "2026-12-04 17:26:53",
  "description": "",
  "due_date": "2027-03-01",
  "id": 2,
  "is_demo": 0,
  "name": "Field study",
  "revision": 1,
  "updated_at": "2026-12-04 17:26:53"
}
~~~

## POST /api/projects/{p}/members

Add a team member.

Example request `POST /api/projects/2/members`

~~~json
{
  "name": "Riley",
  "skills": "research"
}
~~~

Response 201.

~~~json
{
  "created_at": "2026-12-04 17:26:53",
  "id": 5,
  "name": "Riley",
  "project_id": 2,
  "role": "",
  "skills": "research"
}
~~~

## GET /api/projects/{p}/members

List members of the project.

Example request `GET /api/projects/2/members`

Response 200.

~~~json
[
  {
    "created_at": "2026-12-04 17:26:53",
    "id": 5,
    "name": "Riley",
    "project_id": 2,
    "role": "",
    "skills": "research"
  }
]
~~~

## GET /api/projects/{p}/members/{m}

Read a member from this project.

Example request `GET /api/projects/2/members/5`

Response 200.

~~~json
{
  "created_at": "2026-12-04 17:26:53",
  "id": 5,
  "name": "Riley",
  "project_id": 2,
  "role": "",
  "skills": "research"
}
~~~

## PUT /api/projects/{p}/members/{m}

Replace the member's editable fields.

Example request `PUT /api/projects/2/members/5`

~~~json
{
  "name": "Riley",
  "role": "Analyst",
  "skills": "research, testing"
}
~~~

Response 200.

~~~json
{
  "created_at": "2026-12-04 17:26:53",
  "id": 5,
  "name": "Riley",
  "project_id": 2,
  "role": "Analyst",
  "skills": "research, testing"
}
~~~

## POST /api/projects/{p}/tasks

Create and assign a task.

Example request `POST /api/projects/2/tasks`

~~~json
{
  "name": "Inspect data",
  "assigned_member_id": 5,
  "estimated_hours": 2,
  "difficulty": "Medium",
  "due_date": "2027-02-20"
}
~~~

Response 201.

~~~json
{
  "assigned_member_id": 5,
  "created_at": "2026-12-04 17:26:53",
  "description": "",
  "difficulty": "Medium",
  "due_date": "2027-02-20",
  "estimated_hours": 2.0,
  "id": 6,
  "name": "Inspect data",
  "project_id": 2,
  "required_skills": "",
  "status": "Not Started",
  "updated_at": "2026-12-04 17:26:53"
}
~~~

## GET /api/projects/{p}/tasks

List all project tasks. UI filters operate on the rendered list.

Example request `GET /api/projects/2/tasks`

Response 200.

~~~json
[
  {
    "assigned_member_id": 5,
    "created_at": "2026-12-04 17:26:53",
    "description": "",
    "difficulty": "Medium",
    "due_date": "2027-02-20",
    "estimated_hours": 2.0,
    "id": 6,
    "name": "Inspect data",
    "project_id": 2,
    "required_skills": "",
    "status": "Not Started",
    "updated_at": "2026-12-04 17:26:53"
  }
]
~~~

## GET /api/projects/{p}/tasks/{t}

Read one task.

Example request `GET /api/projects/2/tasks/6`

Response 200.

~~~json
{
  "assigned_member_id": 5,
  "created_at": "2026-12-04 17:26:53",
  "description": "",
  "difficulty": "Medium",
  "due_date": "2027-02-20",
  "estimated_hours": 2.0,
  "id": 6,
  "name": "Inspect data",
  "project_id": 2,
  "required_skills": "",
  "status": "Not Started",
  "updated_at": "2026-12-04 17:26:53"
}
~~~

## PUT /api/projects/{p}/tasks/{t}

Replace task fields, including owner, estimates and status.

Example request `PUT /api/projects/2/tasks/6`

~~~json
{
  "name": "Inspect data",
  "assigned_member_id": 5,
  "estimated_hours": 2,
  "difficulty": "Medium",
  "due_date": "2027-02-20",
  "status": "Completed"
}
~~~

Response 200.

~~~json
{
  "assigned_member_id": 5,
  "created_at": "2026-12-04 17:26:53",
  "description": "",
  "difficulty": "Medium",
  "due_date": "2027-02-20",
  "estimated_hours": 2.0,
  "id": 6,
  "name": "Inspect data",
  "project_id": 2,
  "required_skills": "",
  "status": "Completed",
  "updated_at": "2026-12-04 17:26:53"
}
~~~

## DELETE /api/projects/{p}/tasks/{t}

Delete the task. Any saved transfer keeps its name snapshots.

Example request `DELETE /api/projects/2/tasks/6`

~~~json
{}
~~~

Response 204.

## GET /api/projects/{p}/workload

Read member effort, workload shares, gap, balance message and completion.

Example request `GET /api/projects/1/workload`

Response 200.

~~~json
{
  "completed": 1,
  "gap": 35.0,
  "member_count": 4,
  "members": [
    {
      "created_at": "2026-12-04 17:26:53",
      "effort": 9.0,
      "hours": 5.0,
      "id": 1,
      "name": "Alex",
      "percentage": 45.0,
      "project_id": 1,
      "role": "Developer",
      "skills": "programming, testing"
    },
    {
      "created_at": "2026-12-04 17:26:53",
      "effort": 6.0,
      "hours": 4.0,
      "id": 2,
      "name": "Emma",
      "percentage": 30.0,
      "project_id": 1,
      "role": "Writer",
      "skills": "writing, presentation"
    },
    {
      "created_at": "2026-12-04 17:26:53",
      "effort": 3.0,
      "hours": 2.0,
      "id": 3,
      "name": "David",
      "percentage": 15.0,
      "project_id": 1,
      "role": "Analyst",
      "skills": "data analysis, research"
    },
    {
      "created_at": "2026-12-04 17:26:53",
      "effort": 2.0,
      "hours": 2.0,
      "id": 4,
      "name": "Mia",
      "percentage": 10.0,
      "project_id": 1,
      "role": "Designer",
      "skills": "design, testing"
    }
  ],
  "message": "Workload may be unbalanced.",
  "progress": 20.0,
  "state": "unbalanced",
  "task_count": 5,
  "total_effort": 20.0,
  "total_hours": 13.0
}
~~~

## GET /api/projects/{p}/suggestion

Read the best eligible suggestion or a null suggestion and explanatory message.

Example request `GET /api/projects/1/suggestion`

Response 200.

~~~json
{
  "message": "Review the proposed transfer.",
  "suggestion": {
    "after": {
      "1": 30.0,
      "2": 30.0,
      "3": 15.0,
      "4": 25.0
    },
    "after_gap": 15.0,
    "before": {
      "1": 45.0,
      "2": 30.0,
      "3": 15.0,
      "4": 10.0
    },
    "before_gap": 35.0,
    "difficulty": "Medium",
    "due_date": "2026-12-09",
    "effort": 3.0,
    "from_id": 1,
    "from_name": "Alex",
    "hours": 2.0,
    "reduction": 20.0,
    "required_skills": "testing",
    "revision": 1,
    "task_id": 2,
    "task_name": "Debug and Test",
    "to_id": 4,
    "to_name": "Mia"
  }
}
~~~

## POST /api/projects/{p}/suggestion/apply

Approve a displayed suggestion. Send confirmed=true and all four integer identifiers from the returned suggestion.

Example request `POST /api/projects/1/suggestion/apply`

~~~json
{
  "revision": 1,
  "from_id": 1,
  "to_id": 4,
  "task_id": 2,
  "confirmed": true
}
~~~

Response 200.

~~~json
{
  "message": "Reassignment saved.",
  "workload": {
    "completed": 1,
    "gap": 15.0,
    "member_count": 4,
    "members": [
      {
        "created_at": "2026-12-04 17:26:53",
        "effort": 6.0,
        "hours": 3.0,
        "id": 1,
        "name": "Alex",
        "percentage": 30.0,
        "project_id": 1,
        "role": "Developer",
        "skills": "programming, testing"
      },
      {
        "created_at": "2026-12-04 17:26:53",
        "effort": 6.0,
        "hours": 4.0,
        "id": 2,
        "name": "Emma",
        "percentage": 30.0,
        "project_id": 1,
        "role": "Writer",
        "skills": "writing, presentation"
      },
      {
        "created_at": "2026-12-04 17:26:53",
        "effort": 3.0,
        "hours": 2.0,
        "id": 3,
        "name": "David",
        "percentage": 15.0,
        "project_id": 1,
        "role": "Analyst",
        "skills": "data analysis, research"
      },
      {
        "created_at": "2026-12-04 17:26:53",
        "effort": 5.0,
        "hours": 4.0,
        "id": 4,
        "name": "Mia",
        "percentage": 25.0,
        "project_id": 1,
        "role": "Designer",
        "skills": "design, testing"
      }
    ],
    "message": "Workload is balanced.",
    "progress": 20.0,
    "state": "balanced",
    "task_count": 5,
    "total_effort": 20.0,
    "total_hours": 13.0
  }
}
~~~

## GET /api/projects/{p}/reassignment-history

Read approved recommendation events, newest first.

Example request `GET /api/projects/1/reassignment-history`

Response 200.

~~~json
[
  {
    "created_at": "2026-12-04 17:26:53",
    "id": 1,
    "new_owner_id": 4,
    "new_owner_name": "Mia",
    "new_workload_gap": 15.0,
    "previous_owner_id": 1,
    "previous_owner_name": "Alex",
    "previous_workload_gap": 35.0,
    "project_id": 1,
    "task_id": 2,
    "task_name": "Debug and Test"
  }
]
~~~

## POST /api/demo/reset

Restore only the uniquely flagged demo project and clear its transfer history.

Example request `POST /api/demo/reset`

~~~json
{
  "confirmed": true
}
~~~

Response 200.

~~~json
{
  "message": "Demo reset.",
  "project_id": 1
}
~~~
