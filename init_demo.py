"""Add the original demo only if missing."""
from contextlib import closing
from database import connect, initialize, transaction
from init_db import database_path
from demo import seed

if __name__ == "__main__":
    with closing(connect(database_path())) as db:
        initialize(db)
        with transaction(db, write=True):
            pid = seed(db)
    print(f"Demo project ready (ID {pid}).")
