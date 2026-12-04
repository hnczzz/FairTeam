"""Compute workload using exact rational numbers until presentation."""
from fractions import Fraction

WEIGHTS = {"Low": 1, "Medium": Fraction(3, 2), "High": 2}


def effort(task):
    hours = Fraction(str(task["estimated_hours"]))
    if hours <= 0 or task["difficulty"] not in WEIGHTS:
        raise ValueError("A task needs positive hours and a supported difficulty.")
    return hours * WEIGHTS[task["difficulty"]]


def totals(members, tasks):
    points = {m["id"]: Fraction(0) for m in members}
    hours = points.copy()
    for task in tasks:
        owner = task["assigned_member_id"]
        points[owner] += effort(task)
        hours[owner] += Fraction(str(task["estimated_hours"]))
    return points, hours


def gap(points):
    total = sum(points.values())
    if not total:
        return Fraction(0)
    return (max(points.values()) - min(points.values())) * 100 / total


def percentages(points):
    """Apportion 1,000 tenths of a percent using largest remainders, then ID."""
    total = sum(points.values())
    if not total:
        return dict.fromkeys(points, 0)
    raw = {key: value * 1000 / total for key, value in points.items()}
    tenths = {key: int(value) for key, value in raw.items()}
    ranked = sorted(raw, key=lambda key: (-(raw[key] - tenths[key]), key))
    for key in ranked[:1000 - sum(tenths.values())]:
        tenths[key] += 1
    return {key: value / 10 for key, value in tenths.items()}


def summarize(members, tasks):
    points, hours = totals(members, tasks)
    shares = percentages(points)
    distance = gap(points)
    completed = sum(task["status"] == "Completed" for task in tasks)
    if not tasks:
        state, message = "empty", "No workload data yet. Add tasks to calculate team workload."
    elif len(members) < 2:
        state, message = "single", "Add another team member to compare workload."
    elif distance >= 20:
        state, message = "unbalanced", "Workload may be unbalanced."
    else:
        state, message = "balanced", "Workload is balanced."
    return {
        "state": state, "message": message, "gap": float(distance),
        "member_count": len(members), "task_count": len(tasks),
        "total_hours": float(sum(hours.values())), "total_effort": float(sum(points.values())),
        "completed": completed, "progress": round(100 * completed / len(tasks), 1) if tasks else 0,
        "members": [{**member, "hours": float(hours[member["id"]]), "effort": float(points[member["id"]]),
                     "percentage": shares[member["id"]]} for member in members],
    }
