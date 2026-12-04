"""Check persistence across two actual app.py processes in an isolated directory."""
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]


@contextmanager
def server(env, url):
    process = subprocess.Popen([sys.executable, str(ROOT / "app.py")], cwd=ROOT, env=env,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for attempt in range(80):
            if process.poll() is not None:
                raise RuntimeError("Server exited during startup")
            try:
                with urlopen(url, timeout=1) as response:
                    assert response.status == 200
                break
            except URLError:
                time.sleep(.1)
        else:
            raise RuntimeError("Server did not become ready")
        yield
    finally:
        process.terminate()
        process.wait(timeout=10)


def get(url):
    with urlopen(url, timeout=5) as response:
        return json.load(response)


def main():
    with tempfile.TemporaryDirectory(prefix="fairteam-restart-") as tmp:
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0))
            port = sock.getsockname()[1]
        url = f"http://127.0.0.1:{port}"
        env = {**os.environ,"FAIRTEAM_DB":str(Path(tmp)/"restart.sqlite3"),"FAIRTEAM_PORT":str(port)}
        with server(env,url):
            pid = next(p["id"] for p in get(url+"/api/projects") if p["is_demo"])
            api = f"{url}/api/projects/{pid}"
            move = get(api+"/suggestion")["suggestion"]
            assert move["before_gap"] == 35
            body = {**move,"confirmed":True}
            req = Request(api+"/suggestion/apply", data=json.dumps(body).encode(), method="POST",
                          headers={"Content-Type":"application/json","X-FairTeam-Request":"1"})
            with urlopen(req,timeout=5) as response:
                assert json.load(response)["workload"]["gap"] == 15
        with server(env,url):
            assert get(api+"/workload")["gap"] == 15
            assert len(get(api+"/reassignment-history")) == 1
            assert next(t for t in get(api+"/tasks") if t["id"]==move["task_id"])["assigned_member_id"] == move["to_id"]
        print("PASS: owner, 15-point gap and one history entry persist across two app.py processes.")


if __name__ == "__main__":
    main()
