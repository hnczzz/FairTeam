from concurrent.futures import ThreadPoolExecutor
from contextlib import closing

import pytest
from app import create_app
from database import connect

HEADERS = {"X-FairTeam-Request":"1"}
PROJECT = {"name":"Studio", "due_date":"2027-04-30", "description":"Prototype", "course":"CSC 211"}
TASK = {"name":"Draft", "due_date":"2027-04-12", "difficulty":"Medium", "estimated_hours":2.5}


@pytest.fixture
def app(tmp_path):
    return create_app({"TESTING": True, "DATABASE":str(tmp_path/"test.sqlite3")})


def write(client, method, url, data):
    return client.open(url, method=method, json=data, headers=HEADERS)


def demo(client):
    return "/api/projects/" + str(next(p["id"] for p in client.get("/api/projects").json if p["is_demo"]))


def approval(client, base):
    return {**client.get(base+"/suggestion").json["suggestion"], "confirmed":True}


def test_new_project_lifecycle(app):
    c = app.test_client()
    project = write(c,"POST","/api/projects",PROJECT)
    assert project.status_code == 201
    base = "/api/projects/"+str(project.json["id"])
    assert c.get(base).json["description"] == "Prototype"
    assert write(c,"PUT",base,{**PROJECT,"name":"Revised"}).json["name"] == "Revised"
    owners = []
    for name in ("A","B"):
        r = write(c,"POST",base+"/members",{"name":name,"skills":" Writing,  TESTING, writing "})
        assert r.status_code == 201 and r.json["skills"] == "writing, testing"
        owners.append(r.json["id"])
    murl = base+"/members/"+str(owners[0])
    assert write(c,"PUT",murl,{"name":"Editor","skills":"writing","role":"Lead"}).json == c.get(murl).json
    tasks = base+"/tasks"
    record = {**TASK, "assigned_member_id":owners[0], "description":"First draft","required_skills":"Writing"}
    r = write(c,"POST",tasks,record)
    assert r.status_code == 201
    item = tasks+"/"+str(r.json["id"])
    saved = c.get(item).json
    assert all(saved[k] == v for k,v in {**record,"required_skills":"writing"}.items())
    assert c.get(tasks).json == [saved]
    assert c.get(base+"/workload").json["total_effort"] == 3.75
    assert write(c,"PUT",item,{**record,"estimated_hours":3,"difficulty":"High","assigned_member_id":owners[1],"status":"Completed"}).status_code == 200
    result = c.get(base+"/workload").json
    assert result["members"][1]["effort"] == 6 and result["progress"] == 100
    second = create_app({"DATABASE":app.config["DATABASE"]}).test_client()
    assert second.get(item).json["assigned_member_id"] == owners[1]
    assert write(c,"DELETE",item,{}).status_code == 204
    assert c.get(item).status_code == 404
    assert c.get(base+"/workload").json["state"] == "empty"
    # Build a fresh study scenario from an empty task list, then complete UC2/UC3.
    for title, index, hours, difficulty, status in [
        ("Implementation",0,5,"Low","Completed"), ("Proofread",0,2,"Medium","Not Started"),
        ("Charts",1,2,"Low","Completed"),
    ]:
        data = {**TASK,"name":title,"assigned_member_id":owners[index],"estimated_hours":hours,
                "difficulty":difficulty,"status":status,"required_skills":"writing"}
        assert write(c,"POST",tasks,data).status_code == 201
    initial_tasks = c.get(tasks).json
    assert c.get(base+"/workload").json["gap"] == 60
    proposed = approval(c,base)
    assert proposed["task_name"] == "Proofread"
    assert write(c,"POST",base+"/suggestion/apply",{**proposed,"confirmed":False}).status_code == 400
    assert c.get(tasks).json == initial_tasks and not c.get(base+"/reassignment-history").json
    accepted = write(c,"POST",base+"/suggestion/apply",approval(c,base))
    assert accepted.json["workload"]["gap"] == 0 and accepted.json["workload"]["state"] == "balanced"
    assert write(c,"POST","/api/demo/reset",{"confirmed":True}).status_code == 200
    restarted = create_app({"DATABASE":app.config["DATABASE"]}).test_client()
    assert restarted.get(base+"/workload").json["gap"] == 0
    assert len(restarted.get(base+"/reassignment-history").json) == 1
    assert len(restarted.get(tasks).json) == 3


@pytest.mark.parametrize("field,value", [("name","  "),("estimated_hours",0),("estimated_hours",-1),("estimated_hours","NaN"),
    ("estimated_hours","Infinity"),("estimated_hours","abc"),("estimated_hours",True),("estimated_hours",1e-7),("difficulty","Average"),
    ("assigned_member_id",""),("assigned_member_id",-9),("due_date","2027-02-30"),("due_date","20270401"),("status","Done")])
def test_invalid_task_fields(app,field,value):
    c = app.test_client()
    base = demo(c)
    body = {**TASK,"assigned_member_id":c.get(base+"/members").json[0]["id"], field:value}
    r = write(c,"POST",base+"/tasks",body)
    assert r.status_code == 422 and field in r.json["fields"]
    assert len(c.get(base+"/tasks").json) == 5


def test_scope_and_errors(app):
    c = app.test_client()
    base = demo(c)
    other = "/api/projects/"+str(write(c,"POST","/api/projects",PROJECT).json["id"])
    owner = c.get(base+"/members").json[0]["id"]
    assert write(c,"POST",other+"/tasks",{**TASK,"assigned_member_id":owner}).status_code == 422
    assert c.get(other+"/members/"+str(owner)).status_code == 404
    tid = c.get(base+"/tasks").json[0]["id"]
    assert write(c,"DELETE",other+"/tasks/"+str(tid),{}).status_code == 404
    for url in ["/api/projects/abc","/api/projects/999999999999999999999",base+"/members/9999",base+"/tasks/9999"]:
        response = c.get(url)
        assert response.status_code == 404 and "error" in response.json
    assert c.post("/api/projects",json=PROJECT).status_code == 403
    assert c.post("/api/projects",json=PROJECT,headers={**HEADERS,"Origin":"https://example.org"}).status_code == 403
    assert c.post("/api/projects",data="text",headers=HEADERS).status_code == 415
    assert c.post("/api/projects",data="{",content_type="application/json",headers=HEADERS).status_code == 400
    assert write(c,"POST","/api/projects",{}).status_code == 422


def test_original_workflow_and_archived_history(app):
    c = app.test_client()
    base = demo(c)
    before = c.get(base+"/workload").json
    tasks = c.get(base+"/tasks").json
    members = before["members"]
    assert [m["name"] for m in members] == ["Alex","Emma","David","Mia"]
    assert [m["effort"] for m in members] == [9,6,3,2]
    assert [m["percentage"] for m in members] == [45,30,15,10]
    assert before["gap"] == 35 and before["message"] == "Workload may be unbalanced."
    move = approval(c,base)
    assert (move["task_name"],move["from_name"],move["to_name"],move["effort"]) == ("Debug and Test","Alex","Mia",3)
    assert c.get(base+"/tasks").json == tasks and c.get(base+"/reassignment-history").json == []
    assert write(c,"POST",base+"/suggestion/apply",{**move,"confirmed":False}).status_code == 400
    assert c.get(base+"/tasks").json == tasks
    assert approval(c,base) == move
    response = write(c,"POST",base+"/suggestion/apply",move)
    assert response.status_code == 200
    result = response.json["workload"]
    assert [m["effort"] for m in result["members"]] == [6,6,3,5]
    assert [m["percentage"] for m in result["members"]] == [30,30,15,25]
    assert result["gap"] == 15 and result["message"] == "Workload is balanced."
    assert c.get(base+"/suggestion").json["suggestion"] is None
    reopened = create_app({"DATABASE":app.config["DATABASE"]}).test_client()
    new_tasks = reopened.get(base+"/tasks").json
    changes = [t["id"] for old,t in zip(tasks,new_tasks) if t["assigned_member_id"] != old["assigned_member_id"]]
    assert changes == [move["task_id"]]
    assert reopened.get(base+"/workload").json == result
    assert write(c,"DELETE",base+"/tasks/"+str(move["task_id"]),{}).status_code == 204
    history = c.get(base+"/reassignment-history").json[0]
    assert history["task_id"] is None and history["task_name"] == "Debug and Test" and history["new_workload_gap"] == 15
    assert write(c,"POST","/api/demo/reset",{"confirmed":False}).status_code == 400
    assert write(c,"POST","/api/demo/reset",{"confirmed":True}).status_code == 200
    assert c.get(base+"/workload").json["gap"] == 35 and c.get(base+"/reassignment-history").json == []


def test_stale_or_tampered_approval(app):
    c = app.test_client()
    base = demo(c)
    move = approval(c,base)
    for field in ("revision","task_id","from_id","to_id"):
        assert write(c,"POST",base+"/suggestion/apply",{**move,field:9999}).status_code == 409
    other = "/api/projects/"+str(write(c,"POST","/api/projects",PROJECT).json["id"])
    assert write(c,"POST",other+"/suggestion/apply",move).status_code == 409
    write(c,"PUT",base+"/members/"+str(move["to_id"]),{"name":"Mia","skills":"design"})
    assert write(c,"POST",base+"/suggestion/apply",move).status_code == 409
    assert c.get(base+"/reassignment-history").json == []


def test_approval_is_atomic_on_failure(app):
    c = app.test_client()
    base = demo(c)
    move = approval(c,base)
    tasks = c.get(base+"/tasks").json
    with closing(connect(app.config["DATABASE"])) as db:
        db.execute("""CREATE TRIGGER test_fail BEFORE INSERT ON reassignment_history
                      BEGIN SELECT RAISE(ABORT,'history insert failed'); END""")
    assert write(c,"POST",base+"/suggestion/apply",move).status_code == 503
    assert c.get(base+"/tasks").json == tasks
    assert c.get(base+"/reassignment-history").json == []


def test_double_approval_commits_once(app):
    c = app.test_client()
    base = demo(c)
    move = approval(c,base)
    def apply_once(_):
        return write(app.test_client(),"POST",base+"/suggestion/apply",move).status_code
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(apply_once,range(2))) == [200,409]
    assert len(c.get(base+"/reassignment-history").json) == 1
