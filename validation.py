from datetime import date
from decimal import Decimal, InvalidOperation
import re


class Problem(Exception):
    def __init__(self, message, status=422, fields=None):
        super().__init__(message)
        self.status = status
        self.fields = fields or {}


def normalize_skills(value):
    return ", ".join(dict.fromkeys(" ".join(skill.split()).casefold() for skill in value.split(",") if skill.strip()))


def validate(kind, data, db, pid):
    required = {"project": ("name", "due_date"), "member": ("name",), "task": ("name", "due_date", "assigned_member_id", "estimated_hours", "difficulty")}[kind]
    fields = {"project": ("name", "course", "description", "due_date"), "member": ("name", "role", "skills"), "task": ("name", "description", "estimated_hours", "difficulty", "required_skills", "due_date", "assigned_member_id", "status")}[kind]
    errors = {}
    clean = {}
    for key in fields:
        value = data.get(key, "Not Started" if key == "status" else "")
        if isinstance(value, bool) or not isinstance(value, (str, int, float)):
            errors[key] = "Enter a valid value."
            continue
        value = str(value).strip()
        if key in required and not value:
            errors[key] = "This field is required."
        elif key == "due_date":
            try:
                if date.fromisoformat(value).isoformat() != value:
                    raise ValueError
            except ValueError:
                errors[key] = "Enter a valid date in YYYY-MM-DD format."
        elif key == "estimated_hours":
            try:
                n = Decimal(value)
                if not n.is_finite() or not 0 < n <= 10000000 or n != n.quantize(Decimal("0.000001")):
                    raise ValueError
                value = float(n)
            except (InvalidOperation, ValueError):
                errors[key] = "Enter positive hours up to 10,000,000 with at most six decimal places."
        elif key == "assigned_member_id":
            if not re.fullmatch(r"[1-9][0-9]{0,17}", value) or not db.execute("SELECT 1 FROM members WHERE project_id=? AND id=?", (pid, value)).fetchone():
                errors[key] = "Choose a member of this project."
            else:
                value = int(value)
        elif key == "difficulty" and value not in ("Low", "Medium", "High"):
            errors[key] = "Choose Low, Medium, or High."
        elif key == "status" and value not in ("Not Started", "In Progress", "Completed"):
            errors[key] = "Choose a listed task status."
        elif len(value) > (4000 if key == "description" else 200):
            errors[key] = "Shorten this entry."
        elif key in ("skills", "required_skills"):
            value = normalize_skills(value)
        clean[key] = value
    if errors:
        raise Problem("Check the highlighted fields.", fields=errors)
    return clean
