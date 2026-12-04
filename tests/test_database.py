import sqlite3
from contextlib import closing

import pytest

from database import connect, initialize, project_data, transaction
from demo import seed


def test_initialization_persists_and_reset_is_isolated(tmp_path):
    path = tmp_path / "records.db"
    with closing(connect(path)) as db:
        initialize(db)
        with transaction(db, write=True):
            pid = seed(db)
            other = db.execute("INSERT INTO projects(name,due_date) VALUES('Separate','2027-01-01')").lastrowid
            db.execute("INSERT INTO members(project_id,name) VALUES(?, 'Student')", (other,))
        before = project_data(db, pid)
    with closing(connect(path)) as db:
        initialize(db)
        with transaction(db, write=True):
            assert seed(db) == pid
            assert before == project_data(db, pid)
            seed(db, reset=True)
        assert len(project_data(db, pid)[1]) == 5
        assert project_data(db, other)[0][0]["name"] == "Student"


def test_schema_constraints_rollback(tmp_path):
    with closing(connect(tmp_path / "records.db")) as db:
        initialize(db)
        with transaction(db, write=True):
            pid = seed(db)
        original = project_data(db, pid)
        task = original[1][0]
        with pytest.raises(sqlite3.IntegrityError), transaction(db, write=True):
            db.execute("UPDATE tasks SET name='Unsaved' WHERE id=?", (task["id"],))
            db.execute("UPDATE tasks SET assigned_member_id=-1 WHERE id=?", (task["id"],))
        assert project_data(db, pid) == original
        for field, value in [("difficulty","Unknown"), ("estimated_hours",0), ("estimated_hours",float("inf"))]:
            with pytest.raises(sqlite3.IntegrityError), transaction(db, write=True):
                db.execute(f"UPDATE tasks SET {field}=? WHERE id=?", (value, task["id"]))
        with transaction(db, write=True):
            other = db.execute("INSERT INTO projects(name,due_date) VALUES('Other','2027-01-01')").lastrowid
            outsider = db.execute("INSERT INTO members(project_id,name) VALUES(?, 'Other')", (other,)).lastrowid
        with pytest.raises(sqlite3.IntegrityError), transaction(db, write=True):
            db.execute("UPDATE tasks SET assigned_member_id=? WHERE id=?", (outsider, task["id"]))
