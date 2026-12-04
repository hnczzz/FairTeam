from copy import deepcopy
from fractions import Fraction

import pytest
from services.workload import effort, gap, percentages, summarize
from services.reassignment import recommend


def member(key, skills="testing, design"):
    return {"id": key, "name": f"Member {key}", "skills": skills}


def task(key, owner, hours, difficulty="Low", skills="", due="2027-01-04", status="Not Started"):
    return {"id":key, "assigned_member_id":owner, "estimated_hours":hours, "difficulty":difficulty,
            "name":f"Task {key}", "required_skills":skills, "due_date":due, "status":status}


@pytest.mark.parametrize("difficulty,expected", [("Low",1.25),("Medium",1.875),("High",2.5)])
def test_fractional_effort(difficulty, expected):
    assert effort(task(1,1,1.25,difficulty)) == expected


@pytest.mark.parametrize("hours,difficulty", [(0,"Low"),(-1,"Low"),("Infinity","Low"),("NaN","Low"),(1,"Other")])
def test_bad_effort(hours, difficulty):
    with pytest.raises(ValueError):
        effort(task(1,1,hours,difficulty))


@pytest.mark.parametrize("a,b,expected,state", [(1199,801,19.9,"balanced"),(6,4,20,"unbalanced"),(1201,799,20.1,"unbalanced"),(11999,8001,19.99,"balanced")])
def test_unrounded_threshold(a,b,expected,state):
    data = summarize([member(1),member(2)], [task(1,1,a),task(2,2,b)])
    assert data["state"] == state and data["gap"] == expected


def test_empty_single_zero_and_completed():
    assert summarize([],[])["state"] == "empty"
    assert summarize([member(1)],[])["state"] == "empty"
    records = [task(1,1,2,"Medium",status="Completed")]
    assert summarize([member(1)], records)["state"] == "single"
    result = summarize([member(1),member(2)], records)
    assert [m["percentage"] for m in result["members"]] == [100,0]
    assert result["total_effort"] == 3 and result["total_hours"] == 2 and result["progress"] == 100


@pytest.mark.parametrize("n", [3,7,18,37])
def test_rounding(n):
    result = percentages({i:Fraction(1) for i in range(n)})
    assert abs(sum(result.values()) - 100) < .00001
    assert max(result.values()) - min(result.values()) <= .10000001


@pytest.mark.parametrize("skills,required,expected", [("  TESTING, DeSign ", "design, testing",True),("testing","design, testing",False),("","design",False),("","",True)])
def test_skills_and_pure_simulation(skills,required,expected):
    members = [member(1),member(2,skills)]
    tasks = [task(1,1,6,status="Completed"),task(2,1,2,skills=required)]
    original = deepcopy(tasks)
    move = recommend(members,tasks,2)
    assert bool(move) == expected and tasks == original
    if move:
        assert move["task_id"] == 2 and move["after_gap"] < move["before_gap"]


def test_ranking_prioritizes_improvement_then_deadline_then_ids():
    members = [member(2),member(1),member(3)]
    tasks = [task(4,1,1,due="2026-01-01"), task(3,1,2),task(2,1,2),task(1,1,2,due="2028-01-01"),task(5,1,4,status="Completed")]
    for sequence in [tasks,list(reversed(tasks))]:
        result = recommend(members,sequence,0)
        assert (result["task_id"],result["to_id"]) == (2,2)


@pytest.mark.parametrize("tasks", [[task(1,1,5)], [task(1,1,6),task(2,2,3,status="Completed")], [task(1,1,3),task(2,2,3)], [], [task(1,1,5,status="Completed")]])
def test_no_improving_move(tasks):
    assert recommend([member(1),member(2)],tasks,0) is None


def test_unknown_owner_is_ineligible_in_detached_input():
    members = [member(1), member(2)]
    valid = [task(1, 1, 6, status="Completed"), task(2, 1, 2)]
    assert recommend(members, valid + [task(3, 999, 12)], 4) == recommend(members, valid, 4)
