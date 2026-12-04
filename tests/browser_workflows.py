"""Drive the running Flask app from Chromium using a new database for each run.

Run from the repository root: python tests/browser_workflows.py
Use --capture to replace the example screenshots with a fresh capture.
"""

import argparse
import os
import re
import sqlite3
import sys
from contextlib import closing, contextmanager
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import expect, sync_playwright
from werkzeug.serving import WSGIRequestHandler, make_server


ROOT = Path(__file__).resolve().parents[1]
DESKTOP = {"width": 1440, "height": 900}
MOBILE = {"width": 390, "height": 844}
sys.path.insert(0, str(ROOT))


class QuietRequestHandler(WSGIRequestHandler):
    def log_request(self, code="-", size="-"):
        # The browser records HTTP errors and failed requests with their URLs.
        pass


@contextmanager
def isolated_server(directory):
    database_path = directory / "browser-check.sqlite3"
    os.environ["FAIRTEAM_DB"] = str(database_path)
    from app import create_app

    app = create_app({"DATABASE": str(database_path)})
    server = make_server("127.0.0.1", 0, app, threaded=True, request_handler=QuietRequestHandler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        thread.join()
        server.server_close()


def launch_browser(playwright, channel):
    if channel:
        return playwright.chromium.launch(channel=channel, headless=True)
    errors = []
    for options in ({"channel": "chrome"}, {"channel": "msedge"}, {}):
        try:
            return playwright.chromium.launch(headless=True, **options)
        except PlaywrightError as error:
            errors.append(str(error).splitlines()[0])
    raise RuntimeError("Cannot start a Chromium browser. " + " / ".join(errors))


class BrowserAudit:
    def __init__(self, directory, database):
        self.directory = directory
        self.database = database
        self.errors = []
        self.checks = []
        self.images = []

    def observe(self, page):
        page.on("console", lambda msg: self.errors.append(f"Console: {msg.text}")
                if msg.type == "error" else None)
        page.on("pageerror", lambda err: self.errors.append(f"JavaScript: {err}"))
        page.on("requestfailed", lambda req: self.errors.append(f"Request: {req.url} {req.failure}")
                if req.failure != "net::ERR_ABORTED" else None)
        page.on("response", lambda res: self.errors.append(f"HTTP {res.status}: {res.url}")
                if res.status >= 400 else None)
        page.set_default_timeout(7000)

    def passed(self, description):
        self.checks.append(description)
        print(f"PASS  {description}", flush=True)

    def snapshot(self, view, name):
        target = self.directory / (name + ".png")
        view.screenshot(path=str(target), animations="disabled")
        self.images.append(target.name)
        print(f"PNG   {target.name}", flush=True)

    def rows(self, query, parameters=()):
        uri = self.database.as_uri() + "?mode=ro"
        with closing(sqlite3.connect(uri, uri=True)) as db:
            return db.execute(query, parameters).fetchall()

    def demo_owners(self):
        return dict(self.rows("""
            SELECT t.name, m.name FROM tasks t
            JOIN members m ON m.id=t.assigned_member_id
            JOIN projects p ON p.id=t.project_id WHERE p.is_demo=1
            ORDER BY t.id
        """))

    def demo_history(self):
        return self.rows("""
            SELECT h.* FROM reassignment_history h
            JOIN projects p ON p.id=h.project_id WHERE p.is_demo=1 ORDER BY h.id
        """)


def check_layout(page):
    dims = page.evaluate("""() => ({
        viewport: document.documentElement.clientWidth,
        content: document.documentElement.scrollWidth,
        font: parseFloat(getComputedStyle(document.body).fontSize),
    })""")
    assert dims["content"] <= dims["viewport"] + 1, f"Horizontal overflow: {dims} at {page.url}"
    assert dims["font"] >= 14, f"Small body text: {dims} at {page.url}"


def fill_form(form, fields):
    for name, value in fields.items():
        control = form.locator(f"[name='{name}']")
        if control.evaluate("el => el.tagName") == "SELECT":
            control.select_option(label=value)
        else:
            control.fill(value)


def nav(page, name):
    page.get_by_role("navigation").get_by_role("link", name=name, exact=True).click()
    check_layout(page)


def expect_workload(page, project_id, expected, gap, message):
    response = page.request.get(f"{page.url.split('/projects/')[0]}/api/projects/{project_id}/workload")
    assert response.ok
    result = response.json()
    assert {member["name"]: member["percentage"] for member in result["members"]} == expected
    assert result["gap"] == gap
    expect(page.get_by_text(message, exact=True)).to_be_visible()
    for name, percent in expected.items():
        meter = page.get_by_role("meter", name=f"{name} workload")
        assert float(meter.get_attribute("aria-valuenow")) == percent
        width, filled = meter.evaluate("""track => [
            track.getBoundingClientRect().width,
            track.firstElementChild.getBoundingClientRect().width]""")
        assert width > 0 and abs(filled - width * percent / 100) < 1.1, (name, percent, width, filled)
        label = page.locator(".bar-row").filter(has=meter).locator(".pct")
        expect(label).to_have_text(f"{percent}%")
    expect(page.locator(".balance")).to_contain_text(f"{gap} pp")


def check_demo(page, pid, audit):
    before = {"Alex": 45, "Emma": 30, "David": 15, "Mia": 10}
    after = {"Alex": 30, "Emma": 30, "David": 15, "Mia": 25}
    original = audit.demo_owners()
    assert original["Debug and Test"] == "Alex" and not audit.demo_history()
    expect_workload(page, pid, before, 35, "Workload may be unbalanced.")
    expect(page.locator(".stat").filter(has_text="Team effort")).to_contain_text("20")
    audit.snapshot(page, "04_workload_before")
    suggestion = page.locator("#suggestion")
    expect(suggestion).to_contain_text("Debug and Test")
    expect(suggestion).to_contain_text("Mia has the required skills (testing).")
    suggestion.get_by_text("Compare member percentages", exact=True).click()
    expect(suggestion.locator("details[open]")).to_contain_text("45% → 30%")
    expect(suggestion.locator("details[open]")).to_contain_text("10% → 25%")
    audit.snapshot(suggestion, "05_reassignment_suggestion")
    suggestion.get_by_role("button", name="Keep Current Tasks").click()
    expect(suggestion.get_by_role("heading", name="Current tasks kept")).to_be_visible()
    assert audit.demo_owners() == original and not audit.demo_history()
    suggestion.get_by_role("button", name="Review Suggestion").click()
    suggestion.get_by_role("button", name="Apply Suggestion").click()
    dialog = page.get_by_role("dialog")
    for text in ("Debug and Test", "Alex", "Mia"):
        expect(dialog).to_contain_text(text)
    audit.snapshot(page, "06_confirmation_dialog")
    expect(dialog.get_by_role("button", name="Cancel")).to_be_focused()
    dialog.get_by_role("button", name="Cancel").click()
    expect(dialog).to_be_hidden()
    assert audit.demo_owners() == original and not audit.demo_history()
    audit.passed("Read four workload bars, compare simulated shares, keep tasks, reopen and cancel confirmation")
    suggestion.get_by_role("button", name="Apply Suggestion").click()
    dialog.locator("#confirm-action").click()
    expect(page.get_by_text("Workload is balanced.", exact=True)).to_be_visible()
    expect_workload(page, pid, after, 15, "Workload is balanced.")
    assert audit.demo_owners() == {**original, "Debug and Test": "Mia"}
    assert len(audit.demo_history()) == 1
    page.evaluate("window.scrollTo({top: 0, behavior: 'instant'})")
    audit.snapshot(page, "07_workload_after")
    progress = page.locator("#progress")
    expect(progress).to_contain_text("1 of 5 tasks completed")
    expect(progress.locator("tr").filter(has_text="Debug and Test")).to_contain_text("Mia")
    audit.snapshot(progress, "08_project_progress")
    audit.passed("Approve only Debug and Test, verify 35 to 15 percentage points, one history entry and unchanged completion")


def check_crud(page, audit):
    nav(page, "Projects")
    form = page.locator("form[data-new-project]")
    project = "Library study"
    due = (date.today() + timedelta(days=10)).isoformat()
    fill_form(form, {"name": project, "course": "CSC 211", "due_date": due,
                     "description": "A temporary audit workspace."})
    form.get_by_role("button", name="Create Project").click()
    expect(page).to_have_url(re.compile(r"/projects/\d+/"))
    pid = int(urlsplit(page.url).path.split("/")[2])
    page.get_by_role("link", name="Project settings").click()
    form = page.locator("form[data-method='PUT']")
    fill_form(form, {"description": "Study plan updated."})
    form.get_by_role("button", name="Save Project").click()
    expect(page.locator("#toast")).to_contain_text("saved", ignore_case=True)
    assert audit.rows("SELECT name,description FROM projects WHERE id=?", (pid,)) == [(project, "Study plan updated.")]
    audit.passed("Create and edit a project, then read the saved fields from the isolated database")

    nav(page, "Analytics")
    expect(page.get_by_text("No workload data yet. Add tasks to calculate team workload.")).to_be_visible()
    nav(page, "Tasks")
    expect(page.get_by_text("No tasks yet. Save the first task to see it here.")).to_be_visible()
    expect(page.get_by_text("Add a team member before assigning a task.")).to_be_visible()
    nav(page, "Team")
    member_form = page.locator("form[data-editor='member']")
    for name in ("Robin", "Sam"):
        fill_form(member_form, {"name": name, "role": "Student", "skills": "Testing, Research"})
        member_form.get_by_role("button", name="Add Member").click()
        expect(page.get_by_role("heading", name=name, exact=True)).to_be_visible()
    page.get_by_role("button", name="Edit Robin").click()
    fill_form(member_form, {"role": "Researcher"})
    member_form.locator("[data-save]").click()
    expect(page.get_by_text("Researcher", exact=True)).to_be_visible()
    audit.passed("Empty project and task states, adding members, editing a member's role")

    nav(page, "Tasks")
    task_form = page.locator("form[data-editor='task']")
    task = "Review survey"
    fill_form(task_form, {"name": task, "estimated_hours": "1.5", "difficulty": "Medium",
                          "due_date": due, "assigned_member_id": "Robin", "required_skills": "Testing"})
    task_form.locator("[data-save]").click()
    card = page.locator(".task-card").filter(has=page.get_by_role("heading", name=task))
    expect(card).to_contain_text("Robin")
    expect(card).to_contain_text("1.5 h")
    page.locator("#filter-owner").select_option(label="Sam")
    expect(card).to_be_hidden()
    expect(page.get_by_text("No tasks match these filters.")).to_be_visible()
    page.locator("#filter-owner").select_option(label="Robin")
    expect(card).to_be_visible()
    page.locator("#filter-status").select_option(label="Completed")
    expect(card).to_be_hidden()
    page.locator("#filter-status").select_option(label="Not Started")
    expect(card).to_be_visible()
    nav(page, "Analytics")
    expect_workload(page, pid, {"Robin": 100, "Sam": 0}, 100, "Workload may be unbalanced.")
    audit.passed("Create and assign a task, filter by owner and status, and include a zero-task member")

    nav(page, "Tasks")
    page.get_by_role("button", name=f"Edit {task}").click()
    fill_form(task_form, {"estimated_hours": "3", "difficulty": "High",
                          "assigned_member_id": "Sam", "status": "Completed"})
    task_form.locator("[data-save]").click()
    expect(card).to_contain_text("Completed")
    expect(card).to_contain_text("Sam")
    nav(page, "Analytics")
    expect_workload(page, pid, {"Robin": 0, "Sam": 100}, 100, "Workload may be unbalanced.")
    result = page.request.get(page.url.replace("/projects/", "/api/projects/").replace("/analytics", "/workload")).json()
    assert result["total_effort"] == 6 and result["progress"] == 100
    expect(page.get_by_text("No suitable reassignment found.", exact=True)).to_be_visible()
    audit.passed("Edit effort, change owner and status, then recalculate progress and effort including completed work")

    nav(page, "Tasks")
    page.get_by_role("button", name=f"Delete {task}").click()
    dialog = page.get_by_role("dialog")
    expect(dialog).to_contain_text(task)
    dialog.get_by_role("button", name="Cancel").click()
    expect(card).to_be_visible()
    page.get_by_role("button", name=f"Delete {task}").click()
    dialog.locator("#confirm-action").click()
    expect(card).to_have_count(0)
    assert audit.rows("SELECT COUNT(*) FROM tasks WHERE project_id=?", (pid,)) == [(0,)]
    audit.passed("Cancel deletion, then confirm deletion and verify the saved result")
    return pid


def check_application(page, base, audit):
    response = page.goto(base + "/")
    assert response and response.ok
    expect(page.get_by_role("heading", name="Projects", exact=True)).to_be_visible()
    assert page.locator("link[rel='stylesheet']").evaluate("el => el.sheet.cssRules.length > 0")
    page.keyboard.press("Tab")
    expect(page.get_by_role("link", name="Skip to content")).to_be_focused()
    card = page.locator(".project-card").filter(has=page.get_by_role("heading", name="Data Mining Project"))
    card.get_by_role("link", name="Project details").click()
    expect(page.get_by_role("heading", name="Project information")).to_be_visible()
    expect(page.locator("#f-name")).to_have_value("Data Mining Project")
    audit.snapshot(page, "01_project_setup")
    nav(page, "Team")
    for name in ("Alex", "Emma", "David", "Mia"):
        expect(page.get_by_role("heading", name=name, exact=True)).to_be_visible()
    audit.snapshot(page, "02_team_management")
    nav(page, "Tasks")
    expect(page.locator(".task-card")).to_have_count(5)
    audit.snapshot(page, "03_task_management")
    nav(page, "Projects")
    card.get_by_role("link", name="Open Project").click()
    demo_id = int(urlsplit(page.url).path.split("/")[2])
    audit.passed("Homepage, keyboard skip link, project setup, demo team and task views, and Open Project")
    check_demo(page, demo_id, audit)
    custom_id = check_crud(page, audit)
    nav(page, "Projects")
    card.get_by_role("link", name="Project details").click()
    page.get_by_role("button", name="Reset Demo").click()
    dialog = page.get_by_role("dialog")
    expect(dialog).to_be_visible()
    dialog.get_by_role("button", name="Cancel").click()
    assert audit.demo_owners()["Debug and Test"] == "Mia"
    page.get_by_role("button", name="Reset Demo").click()
    dialog.locator("#confirm-action").click()
    expect(dialog).to_be_hidden()
    nav(page, "Analytics")
    expect_workload(page, demo_id, {"Alex": 45, "Emma": 30, "David": 15, "Mia": 10},
                    35, "Workload may be unbalanced.")
    assert not audit.demo_history()
    assert audit.demo_owners()["Debug and Test"] == "Alex"
    assert audit.rows("SELECT COUNT(*) FROM members WHERE project_id=?", (custom_id,)) == [(2,)]
    audit.passed("Cancel and approve isolated demo reset, restore original ownership and gap, preserve separate project")


def check_mobile(page, base, audit):
    page.goto(base + "/")
    check_layout(page)
    card = page.locator(".project-card").filter(has=page.get_by_role("heading", name="Data Mining Project"))
    card.get_by_role("link", name="Open Project").tap()
    expect(page.get_by_role("heading", name="Workload overview")).to_be_visible()
    check_layout(page)
    assert page.evaluate("window.innerWidth") == MOBILE["width"]
    distribution = page.locator(".distribution")
    distribution.evaluate("el => el.scrollIntoView({block: 'start', behavior: 'instant'})")
    expect(distribution).to_contain_text("Workload may be unbalanced.")
    audit.snapshot(page, "10_mobile_layout")
    page.get_by_role("button", name="Apply Suggestion").tap()
    dialog = page.get_by_role("dialog")
    expect(dialog).to_be_in_viewport()
    dialog.get_by_role("button", name="Cancel").tap()
    nav(page, "Tasks")
    page.locator("#filter-owner").select_option(label="Mia")
    expect(page.locator(".task-card:visible")).to_have_count(1)
    nav(page, "Projects")
    custom = page.locator(".project-card").filter(has=page.get_by_role("heading", name="Library study"))
    custom.get_by_role("link", name="Open Project").tap()
    nav(page, "Team")
    form = page.locator("form[data-editor='member']")
    fill_form(form, {"name": "Morgan", "role": "Mobile tester", "skills": "Research"})
    form.get_by_role("button", name="Add Member").tap()
    expect(page.get_by_role("heading", name="Morgan", exact=True)).to_be_visible()
    check_layout(page)
    audit.passed("390 × 844 touch layout: navigate, read bars, cancel dialog, filter tasks and submit a member form")


def check_showcase(page, base, audit):
    response = page.goto(base + "/showcase/")
    assert response and response.ok
    expect(page.get_by_role("heading", level=1)).to_be_visible()
    expect(page.get_by_text("Usability evaluation results will be added after testing with real participants.")).to_be_visible()
    expect(page.get_by_role("heading", name=re.compile("demo video", re.I))).to_be_visible()
    check_layout(page)
    missing_anchors = page.locator("a[href^='#']").evaluate_all("""links => links
        .map(link => decodeURIComponent(link.hash.slice(1)))
        .filter(id => id && !document.getElementById(id))""")
    assert not missing_anchors, f"Unresolved anchors: {missing_anchors}"
    links = page.locator("a[href], img[src], link[rel='stylesheet']").evaluate_all(
        "nodes => [...new Set(nodes.map(node => node.href || node.src))]"
    )
    for url in links:
        if urlsplit(url).netloc == urlsplit(base).netloc:
            result = page.request.get(url)
            assert result.ok, f"Broken showcase reference: {result.status} {url}"
            result.dispose()
    images = page.locator("img")
    assert images.count() > 0
    for picture in images.all():
        picture.scroll_into_view_if_needed()
        expect(picture).to_have_js_property("complete", True)
        assert picture.evaluate("img => img.naturalWidth > 0"), f"Broken image: {picture.get_attribute('src')}"
    page.evaluate("window.scrollTo({top: 0, behavior: 'instant'})")
    audit.snapshot(page, "09_project_showcase")
    audit.passed(f"Showcase content, {images.count()} images, local links, anchors and stylesheet references")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture", action="store_true",
                        help="Write the screenshots into docs/screenshots (otherwise use temporary storage)")
    parser.add_argument("--section", choices=("all", "app", "showcase"), default="all")
    parser.add_argument("--channel", choices=("chrome", "msedge", "chromium"),
                        help="Choose a browser instead of automatic local browser discovery")
    args = parser.parse_args()
    with TemporaryDirectory(prefix="fairteam-browser-") as temp:
        directory = Path(temp)
        output = ROOT / "docs" / "screenshots" if args.capture else directory / "screenshots"
        output.mkdir(parents=True, exist_ok=True)
        audit = BrowserAudit(output, directory / "browser-check.sqlite3")
        with isolated_server(directory) as base, sync_playwright() as playwright:
            browser = launch_browser(playwright, args.channel)
            try:
                desktop = browser.new_page(viewport=DESKTOP, device_scale_factor=1, reduced_motion="reduce")
                audit.observe(desktop)
                print(f"Browser: {browser.version}; "
                      f"{desktop.evaluate('navigator.userAgent')}", flush=True)
                if args.section in ("all", "app"):
                    check_application(desktop, base, audit)
                    mobile = browser.new_page(
                        viewport=MOBILE, device_scale_factor=1, is_mobile=True, has_touch=True,
                        reduced_motion="reduce",
                    )
                    audit.observe(mobile)
                    check_mobile(mobile, base, audit)
                if args.section in ("all", "showcase"):
                    desktop.set_viewport_size(DESKTOP)
                    check_showcase(desktop, base, audit)
                    desktop.set_viewport_size(MOBILE)
                    check_layout(desktop)
                    audit.passed("Showcase also fits the 390 px viewport")
                if audit.errors:
                    raise AssertionError("Browser diagnostics:\n" + "\n".join(audit.errors))
                print(f"{len(audit.checks)} checks passed, {len(audit.images)} screenshots, "
                      "zero unexpected browser diagnostics.", flush=True)
            finally:
                browser.close()


if __name__ == "__main__":
    main()
