"""Seed and reset only the project with the database's unique demo flag."""
from datetime import date, timedelta
from database import bump

MEMBERS = [
    ("Alex", "Developer", "programming, testing"),
    ("Emma", "Writer", "writing, presentation"),
    ("David", "Analyst", "data analysis, research"),
    ("Mia", "Designer", "design, testing"),
]
# Owner index, name, hours, difficulty, skills, offset from today, progress.
TASKS = [
    (0, "Build Algorithm", 3, "High", "programming", 7, "In Progress"),
    (0, "Debug and Test", 2, "Medium", "testing", 5, "Not Started"),
    (1, "Write Introduction", 4, "Medium", "writing", 6, "In Progress"),
    (2, "Analyze Dataset", 2, "Medium", "data analysis", 4, "In Progress"),
    (3, "Design Figures", 2, "Low", "design", 3, "Completed"),
]


def seed(db, reset=False):
    old = db.execute("SELECT id FROM projects WHERE is_demo=1").fetchone()
    if old and not reset:
        return old["id"]
    today = date.today()
    details = ("Data Mining Project", "CSC 240", "Analyze a dataset and present the team's findings.", (today + timedelta(days=10)).isoformat())
    if old:
        pid = old["id"]
        for table in ("reassignment_history", "tasks", "members"):
            db.execute(f"DELETE FROM {table} WHERE project_id=?", (pid,))
        db.execute("UPDATE projects SET name=?,course=?,description=?,due_date=? WHERE id=?", (*details, pid))
    else:
        pid = db.execute("INSERT INTO projects(name,course,description,due_date,is_demo) VALUES(?,?,?,?,1)", details).lastrowid
    owners = [db.execute("INSERT INTO members(project_id,name,role,skills) VALUES(?,?,?,?)", (pid, *person)).lastrowid for person in MEMBERS]
    for index, name, hours, difficulty, skills, days, status in TASKS:
        db.execute("""INSERT INTO tasks(project_id,assigned_member_id,name,estimated_hours,difficulty,required_skills,due_date,status)
                      VALUES(?,?,?,?,?,?,?,?)""", (pid, owners[index], name, hours, difficulty, skills, (today + timedelta(days=days)).isoformat(), status))
    bump(db, pid)
    return pid
