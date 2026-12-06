"""Tiny local UI server for the Coding Task Factory. Run: python ui/server.py
Then open http://localhost:8765 in your browser. Standard library only."""
import json, os, subprocess, sys, threading, time, tomllib, pathlib
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

ROOT = pathlib.Path(__file__).resolve().parent.parent
TASKS = ROOT / "tasks"
JOBS = ROOT / "jobs"
WORK = ROOT / "work"
LOG = WORK / "ui_generate.log"
STATUS = WORK / "status.json"  # written by factory/generate.py at every stage
PAGE = pathlib.Path(__file__).with_name("index.html")
STATE = {"proc": None, "started": False}  # started: a generation was launched by this server
lock = threading.Lock()


def reward(agent, slug):
    hits = list(JOBS.glob(f"val-{agent}-{slug}/*/verifier/reward.txt"))
    if not hits:
        return None
    try:
        return float(hits[0].read_text().strip())
    except ValueError:
        return None


def read_status():
    for _ in range(5):  # the generator may be replacing the file right now
        try:
            return json.loads(STATUS.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return None
        except (OSError, ValueError):
            time.sleep(0.1)
    return None


def running():
    p = STATE["proc"]
    return p is not None and p.poll() is None


def run_state():
    """idle | running | done | failed. Only reflects runs started by this server."""
    if running():
        return "running"
    s = read_status() if STATE["started"] else None
    if s is None:
        return "idle"
    return "done" if s.get("stage") == "done" else "failed"


def list_tasks():
    """Only tasks accepted in the current run, in acceptance order."""
    s = read_status() if STATE["started"] else None
    out = []
    for slug in (s or {}).get("accepted", []):
        t = TASKS / slug
        if not (t / "task.toml").exists():
            continue
        meta = tomllib.loads((t / "task.toml").read_text(encoding="utf-8"))
        instr = (t / "instruction.md").read_text(encoding="utf-8") if (t / "instruction.md").exists() else ""
        out.append({
            "slug": slug,
            "title": meta.get("metadata", {}).get("title", slug),
            "description": meta.get("task", {}).get("description", ""),
            "instruction": instr,
            "oracle": reward("oracle", slug),
            "nop": reward("nop", slug),
        })
    return out


def status_payload():
    s = read_status() if STATE["started"] else None
    log = LOG.read_text(encoding="utf-8", errors="replace") if LOG.exists() else ""
    code = STATE["proc"].returncode if STATE["proc"] is not None else None
    return {"state": run_state(), "running": running(), "status": s,
            "exit_code": code, "log": "\n".join(log.splitlines()[-40:])}


def start_generate(n):
    with lock:
        if running():
            return False
        WORK.mkdir(parents=True, exist_ok=True)
        now = time.time()
        # Reset the status file so the page never shows an earlier run.
        (WORK / "status.json").write_text(json.dumps({
            "stage": "starting",
            "detail": "Building the Docker image and starting the container. The first build can take several minutes.",
            "target": n, "accepted": [], "current": 1, "max_attempts": 6,
            "started": now, "updated": now,
        }), encoding="utf-8")
        STATE["started"] = True
        log = open(LOG, "w", encoding="utf-8")
        STATE["proc"] = subprocess.Popen(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
             str(ROOT / "factory" / "run_in_docker.ps1"), str(n)],
            cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        )
        return True


class Handler(BaseHTTPRequestHandler):
    def _json(self, obj, code=200):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            body = PAGE.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/api/tasks":
            self._json({"tasks": list_tasks()})
        elif self.path == "/api/status":
            self._json(status_payload())
        else:
            self._json({"error": "not found"}, 404)

    def do_POST(self):
        if self.path == "/api/generate":
            length = int(self.headers.get("Content-Length", 0) or 0)
            data = json.loads(self.rfile.read(length) or b"{}")
            n = max(1, min(int(data.get("n", 5)), 10))
            ok = start_generate(n)
            self._json({"started": ok}, 200 if ok else 409)
        else:
            self._json({"error": "not found"}, 404)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    print("Open http://localhost:8765")
    ThreadingHTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
