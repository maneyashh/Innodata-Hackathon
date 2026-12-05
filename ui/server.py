"""Tiny local UI server for the Coding Task Factory. Run: python ui/server.py
Then open http://localhost:8765 in your browser. Standard library only."""
import json, re, subprocess, sys, threading, time, tomllib, pathlib
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

ROOT = pathlib.Path(__file__).resolve().parent.parent
TASKS = ROOT / "tasks"
JOBS = ROOT / "jobs"
LOG = ROOT / "work" / "ui_generate.log"
PAGE = pathlib.Path(__file__).with_name("index.html")
STATE = {"proc": None, "since": None}  # since: start time of the latest generation
lock = threading.Lock()


def reward(agent, slug):
    hits = list(JOBS.glob(f"val-{agent}-{slug}/*/verifier/reward.txt"))
    if not hits:
        return None
    try:
        return float(hits[0].read_text().strip())
    except ValueError:
        return None


def list_tasks():
    out = []
    if STATE["since"] is None:  # nothing generated yet in this session
        return out
    for t in sorted(TASKS.iterdir()):
        if not (t / "task.toml").exists():
            continue
        if (t / "task.toml").stat().st_mtime < STATE["since"]:  # written by an older run
            continue
        meta = tomllib.loads((t / "task.toml").read_text(encoding="utf-8"))
        instr = (t / "instruction.md").read_text(encoding="utf-8") if (t / "instruction.md").exists() else ""
        out.append({
            "slug": t.name,
            "title": meta.get("metadata", {}).get("title", t.name),
            "description": meta.get("task", {}).get("description", ""),
            "instruction": instr,
            "oracle": reward("oracle", t.name),
            "nop": reward("nop", t.name),
        })
    return out


def running():
    p = STATE["proc"]
    return p is not None and p.poll() is None


def start_generate(n):
    with lock:
        if running():
            return False
        STATE["since"] = time.time()
        LOG.parent.mkdir(parents=True, exist_ok=True)
        log = open(LOG, "w", encoding="utf-8")
        STATE["proc"] = subprocess.Popen(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
             str(ROOT / "factory" / "run_in_docker.ps1"), str(n)],
            cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
            env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"},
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
            text = LOG.read_text(encoding="utf-8", errors="replace") if LOG.exists() else ""
            self._json({"running": running(), "log": "\n".join(text.splitlines()[-40:])})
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
