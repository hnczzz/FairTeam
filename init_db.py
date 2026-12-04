"""Create missing tables. Run again without erasing existing records."""
from contextlib import closing
from database import connect, initialize, ROOT
import os

def database_path():
    return os.environ.get("FAIRTEAM_DB", str(ROOT / "instance" / "fairteam.sqlite3"))

if __name__ == "__main__":
    with closing(connect(database_path())) as db:
        initialize(db)
    print("Database initialized.")
