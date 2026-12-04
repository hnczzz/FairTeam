"""Rank eligible one-task moves without changing the underlying records."""
from services.workload import effort, gap, percentages, totals
from validation import normalize_skills


def skill_set(text):
    return set(filter(None, normalize_skills(text).split(", ")))


def recommend(members, tasks, revision):
    by_id = {m["id"]: m for m in members}
    tasks = [task for task in tasks if task["assigned_member_id"] in by_id]
    points, _ = totals(members, tasks)
    before = gap(points)
    if len(members) < 2 or before < 20:
        return None
    skills = {m["id"]: skill_set(m["skills"]) for m in members}
    best = None
    best_rank = None
    for task in tasks:
        if task["status"] == "Completed":
            continue
        owner = task["assigned_member_id"]
        required = skill_set(task["required_skills"])
        cost = effort(task)
        for new_id, recipient in by_id.items():
            if points[new_id] >= points[owner] or not required <= skills[new_id]:
                continue
            simulated = points.copy()
            simulated[owner] -= cost
            simulated[new_id] += cost
            after = gap(simulated)
            rank = (after, task["due_date"], task["id"], new_id)
            if after >= before or (best_rank is not None and rank >= best_rank):
                continue
            best_rank = rank
            best = {"task_id": task["id"], "task_name": task["name"],
                    "from_id": owner, "to_id": new_id, "from_name": by_id[owner]["name"], "to_name": recipient["name"],
                    "hours": task["estimated_hours"], "difficulty": task["difficulty"], "effort": float(cost),
                    "required_skills": task["required_skills"], "due_date": task["due_date"], "revision": revision,
                    "before_gap": float(before), "after_gap": float(after), "reduction": float(before - after),
                    "before": percentages(points), "after": percentages(simulated)}
    return best
