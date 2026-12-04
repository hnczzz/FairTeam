"""Local Flask application. All database requests use a consistent snapshot."""
import os
import sqlite3
from contextlib import closing

from flask import Flask, g, jsonify, render_template, request, send_from_directory
from werkzeug.exceptions import HTTPException

from database import ROOT, bump, connect, initialize, project_data, rows, transaction
from demo import seed
from init_db import database_path
from services.reassignment import recommend
from services.workload import summarize
from validation import Problem, validate


def lookup(table, key, pid=None):
    # Table names are internal constants, and user values are bound parameters.
    predicate = "id=?" if pid is None else "id=? AND project_id=?"
    params = (key,) if pid is None else (key, pid)
    if any(value > 2**63 - 1 for value in params):
        raise Problem("Record not found.", 404)
    row = g.db.execute(f"SELECT * FROM {table} WHERE {predicate}", params).fetchone()
    if row is None:
        raise Problem("Record not found in this project.", 404)
    return dict(row)


def save_record(table, clean, key=None):
    columns = list(clean)
    values = list(clean.values())
    if key is None:
        placeholders = ",".join("?" for _ in columns)
        return g.db.execute(f"INSERT INTO {table} ({','.join(columns)}) VALUES ({placeholders})", values).lastrowid
    assignments = ",".join(f"{name}=?" for name in columns)
    if table in ("tasks", "projects"):
        assignments += ",updated_at=CURRENT_TIMESTAMP"
    g.db.execute(f"UPDATE {table} SET {assignments} WHERE id=?", (*values, key))
    return key


def create_app(config=None):
    app = Flask(__name__)
    app.config.update(DATABASE=database_path(), MAX_CONTENT_LENGTH=65536)
    app.config.update(config or {})
    @app.template_filter("num")
    def display_number(value):
        return f"{value:,.6f}".rstrip("0").rstrip(".")

    with closing(connect(app.config["DATABASE"])) as db:
        initialize(db)
        with transaction(db, write=True):
            seed(db)

    @app.before_request
    def begin_request():
        if request.endpoint in ("static", "showcase", "icon") or request.endpoint is None:
            return
        write = request.method not in ("GET","HEAD","OPTIONS")
        if write:
            if request.headers.get("X-FairTeam-Request") != "1":
                raise Problem("Missing same-origin request header.", 403)
            origin = request.headers.get("Origin")
            if origin and origin != request.host_url.rstrip("/"):
                raise Problem("Cross-origin writes are disabled.", 403)
            if not request.is_json:
                raise Problem("Send an application/json body.", 415)
            g.body = request.get_json(silent=True)
            if not isinstance(g.body, dict):
                raise Problem("Send a JSON object.", 400)
        g.db = connect(app.config["DATABASE"])
        g.db.execute("BEGIN IMMEDIATE" if write else "BEGIN")

    @app.after_request
    def finish(response):
        db = g.get("db")
        if db is not None:
            if response.status_code < 400:
                db.commit()
            else:
                db.rollback()
        response.headers["X-Content-Type-Options"] = "nosniff"
        if request.endpoint not in ("static","showcase","icon"):
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.teardown_request
    def close_request(error):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    @app.errorhandler(Problem)
    def expected(error):
        if request.path.startswith("/api/"):
            return jsonify(error=str(error), fields=error.fields), error.status
        return render_template("error.html", message=str(error)), error.status

    @app.errorhandler(HTTPException)
    def http_error(error):
        return expected(Problem(error.name, error.code))

    @app.errorhandler(sqlite3.Error)
    def database_error(error):
        app.logger.exception("Database operation failed")
        return expected(Problem("The change could not be saved. Reload and try again.", 503))

    @app.get("/favicon.ico")
    def icon():
        return send_from_directory(ROOT / "static", "mark.svg", mimetype="image/svg+xml")

    @app.get("/showcase/", defaults={"asset":"index.html"})
    @app.get("/showcase/<path:asset>")
    def showcase(asset):
        # Only serve public presentation assets from the report directory.
        if asset != "index.html" and not asset.startswith(("assets/","screenshots/")):
            raise Problem("Page not found.", 404)
        return send_from_directory(ROOT / "docs", asset)

    @app.get("/")
    def projects_view():
        projects = rows(g.db, """SELECT p.*, (SELECT COUNT(*) FROM members m WHERE m.project_id=p.id) AS member_count,
                                 (SELECT COUNT(*) FROM tasks t WHERE t.project_id=p.id) AS task_count
                                 FROM projects p ORDER BY p.is_demo DESC,p.id DESC""")
        return render_template("projects.html", projects=projects, page="projects", project=None)

    @app.get("/projects/<int:pid>/<view>")
    def workspace(pid, view):
        if view not in ("tasks","team","analytics","settings"):
            raise Problem("Page not found.",404)
        project = lookup("projects", pid)
        members, tasks = project_data(g.db, pid)
        owners = {m["id"]:m for m in members}
        workload = summarize(members, tasks)
        suggestion = recommend(members,tasks,project["revision"]) if view == "analytics" else None
        return render_template(view + ".html", page=view, project=project, members=members, tasks=tasks, owners=owners,
                               workload=workload, suggestion=suggestion,
                               history=rows(g.db,"SELECT * FROM reassignment_history WHERE project_id=? ORDER BY id DESC",(pid,)) if view == "analytics" else [])

    @app.route("/api/projects", methods=["GET","POST"])
    def projects_api():
        if request.method == "GET":
            return jsonify(rows(g.db,"SELECT * FROM projects ORDER BY id"))
        clean = validate("project",g.body,g.db,None)
        return jsonify(lookup("projects",save_record("projects",clean))), 201

    @app.route("/api/projects/<int:pid>", methods=["GET","PUT"])
    def project_api(pid):
        project = lookup("projects",pid)
        if request.method == "PUT":
            save_record("projects",validate("project",g.body,g.db,pid),pid)
            bump(g.db,pid)
            project = lookup("projects",pid)
        return jsonify(project)

    @app.route("/api/projects/<int:pid>/members", methods=["GET","POST"], defaults={"key":None,"kind":"member"})
    @app.route("/api/projects/<int:pid>/members/<int:key>", methods=["GET","PUT"], defaults={"kind":"member"})
    @app.route("/api/projects/<int:pid>/tasks", methods=["GET","POST"], defaults={"key":None,"kind":"task"})
    @app.route("/api/projects/<int:pid>/tasks/<int:key>", methods=["GET","PUT","DELETE"], defaults={"kind":"task"})
    def records(pid, kind, key):
        lookup("projects",pid)
        table = {"task":"tasks","member":"members"}[kind]
        existing = lookup(table,key,pid) if key is not None else None
        if request.method == "GET":
            return jsonify(existing if existing else rows(g.db,f"SELECT * FROM {table} WHERE project_id=? ORDER BY id",(pid,)))
        if request.method == "DELETE":
            g.db.execute("DELETE FROM tasks WHERE project_id=? AND id=?", (pid,key))
            bump(g.db,pid)
            return "",204
        clean = validate(kind,g.body,g.db,pid)
        if key is None:
            clean["project_id"] = pid
        saved = save_record(table,clean,key)
        bump(g.db,pid)
        return jsonify(lookup(table,saved,pid)), (201 if key is None else 200)

    @app.get("/api/projects/<int:pid>/workload")
    def workload_api(pid):
        lookup("projects",pid)
        return jsonify(summarize(*project_data(g.db,pid)))

    @app.get("/api/projects/<int:pid>/suggestion")
    def suggestion_api(pid):
        project = lookup("projects",pid)
        move = recommend(*project_data(g.db,pid),project["revision"])
        return jsonify(suggestion=move, message="Review the proposed transfer." if move else "No suitable reassignment found.")

    @app.post("/api/projects/<int:pid>/suggestion/apply")
    def apply(pid):
        project = lookup("projects",pid)
        if g.body.get("confirmed") is not True:
            raise Problem("Confirm the transfer first.",400)
        move = recommend(*project_data(g.db,pid),project["revision"])
        keys = ("revision","task_id","from_id","to_id")
        if not move or any(type(g.body.get(k)) is not int or g.body[k] != move[k] for k in keys):
            raise Problem("The suggestion has changed. Reload Analytics to review current assignments.",409)
        g.db.execute("UPDATE tasks SET assigned_member_id=?,updated_at=CURRENT_TIMESTAMP WHERE project_id=? AND id=? AND assigned_member_id=?",
                     (move["to_id"],pid,move["task_id"],move["from_id"]))
        g.db.execute("""INSERT INTO reassignment_history(project_id,task_id,task_name,previous_owner_id,new_owner_id,
                        previous_owner_name,new_owner_name,previous_workload_gap,new_workload_gap) VALUES(?,?,?,?,?,?,?,?,?)""",
                     (pid,move["task_id"],move["task_name"],move["from_id"],move["to_id"],move["from_name"],move["to_name"],move["before_gap"],move["after_gap"]))
        bump(g.db,pid)
        return jsonify(message="Reassignment saved.", workload=summarize(*project_data(g.db,pid)))

    @app.get("/api/projects/<int:pid>/reassignment-history")
    def history_api(pid):
        lookup("projects",pid)
        return jsonify(rows(g.db,"SELECT * FROM reassignment_history WHERE project_id=? ORDER BY id DESC",(pid,)))

    @app.post("/api/demo/reset")
    def reset():
        if g.body.get("confirmed") is not True:
            raise Problem("Confirm the demo reset first.",400)
        return jsonify(project_id=seed(g.db,reset=True), message="Demo reset.")

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=int(os.environ.get("FAIRTEAM_PORT","5000")), debug=False)
