"""Coding Task Factory (Track 1) for pallets/click @ 8.5.1.

Pipeline per task:
  1. Ask an LLM (Groq, OpenAI-compatible) for ONE new feature, expressed as
     exact search/replace edits on the source plus a pytest file.
  2. Apply the edits in a git worktree at the baseline commit.
  3. Validate: new tests must FAIL on the baseline and PASS after the edits,
     and the existing suite must still pass after the edits.
  4. Write a Harbor 0.25 task package.
"""
import json, os, re, shutil, subprocess, sys, time, urllib.request, pathlib

ROOT = pathlib.Path(os.environ.get("FACTORY_ROOT") or pathlib.Path(__file__).resolve().parent.parent)
REPO = ROOT / "repo-click"
WORK = ROOT / "work"
TASKS = ROOT / "tasks"
BASE = "08b803cf32ceb2ae6a772c62d5da42757a897d44"
REPO_URL = "https://github.com/pallets/click"
MODEL = os.environ.get("FACTORY_MODEL", "openai/gpt-oss-120b")
STATUS = WORK / "status.json"  # live pipeline stage; the UI status bar reads it


def status(stage, detail="", **extra):
    """Record the current pipeline stage. Merges into work/status.json."""
    WORK.mkdir(exist_ok=True)
    data = {}
    for _ in range(5):  # the UI may be reading the file at the same moment
        try:
            data = json.loads(STATUS.read_text(encoding="utf-8"))
            break
        except FileNotFoundError:
            break
        except (OSError, ValueError):
            time.sleep(0.2)
    data.update(extra)
    data.update(stage=stage, detail=detail, updated=time.time())
    tmp = WORK / "status.tmp"
    tmp.write_text(json.dumps(data), encoding="utf-8")
    for _ in range(10):
        try:
            os.replace(tmp, STATUS)
            return
        except PermissionError:
            time.sleep(0.2)
    print("  (status update skipped: file busy)")

# Five distinct focus areas so the tasks don't overlap.
SEEDS = [
    ("src/click/core.py", "class Option(", "Option behaviour in core.py (the Option class: how options parse, default, or validate values)"),
    ("src/click/types.py", "class Choice(", "Parameter types in types.py (Choice, IntRange, and other ParamType subclasses)"),
    ("src/click/formatting.py", "class HelpFormatter", "Help-text and table formatting in formatting.py (HelpFormatter, wrapping, column layout)"),
    ("src/click/exceptions.py", "class UsageError", "Error reporting in exceptions.py (UsageError, BadParameter, messages, exit codes)"),
    ("src/click/testing.py", "class CliRunner", "Test utilities in testing.py (CliRunner, Result, input handling)"),
    ("src/click/decorators.py", "def option(", "Decorators in decorators.py (the option decorator and how parameters are attached)"),
    ("src/click/formatting.py", "def join_options(", "Option rendering in formatting.py (join_options and how option names are shown)"),
    ("src/click/types.py", "class DateTime(", "Parameter types in types.py (DateTime, FloatRange, and other ParamType subclasses)"),
    ("src/click/utils.py", "def echo(", "Output helpers in utils.py (echo, and text stream handling)"),
    ("src/click/shell_completion.py", "class CompletionItem(", "Shell completion in shell_completion.py (CompletionItem and completion helpers)"),
]


def api_key():
    key = os.environ.get("GROQ_API_KEY")
    if not key and os.name == "nt":  # Windows user env may not be inherited by this shell
        key = subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             "[Environment]::GetEnvironmentVariable('GROQ_API_KEY','User')"],
            capture_output=True, text=True).stdout.strip()
    if not key:
        sys.exit("GROQ_API_KEY is not set")
    return key


def read_key(name):
    """Env var first, then Windows user env (new shells may not inherit it)."""
    key = os.environ.get(name)
    if not key and os.name == "nt":
        key = subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             f"[Environment]::GetEnvironmentVariable('{name}','User')"],
            capture_output=True, text=True).stdout.strip()
    return key or None


def providers():
    """Every configured (base_url, model, key) pair; the LLM rotates through them on 429."""
    out = []
    for name in ["GROQ_API_KEY"] + [f"GROQ_API_KEY_{i}" for i in range(2, 7)]:
        k = read_key(name)
        if k:
            out.append(("https://api.groq.com/openai/v1", MODEL, k))
    extra = [
        ("NVIDIA_API_KEY", "https://integrate.api.nvidia.com/v1",
         "NVIDIA_MODEL", "mistralai/mistral-large-4-1t-a52b"),
        ("OPENROUTER_API_KEY", "https://openrouter.ai/api/v1",
         "OPENROUTER_MODEL", "qwen/qwen3.6-35b-a3b"),
    ]
    for key_name, base, model_env, default_model in extra:
        k = read_key(key_name)
        if k:
            out.append((base, os.environ.get(model_env, default_model), k))
    return out


_rr = [0]
_dead = set()  # providers that returned 402/403/404/410 this run


def llm(messages, max_tokens=6000):
    provs = [p for p in providers() if p not in _dead]
    if not provs:
        raise RuntimeError(f"no usable providers left (dead: {len(_dead)})")
    last = None
    for attempt in range(len(provs) * 12):
        base, model, key = cur = provs[_rr[0] % len(provs)]
        body = json.dumps({"model": model, "messages": messages,
                           "max_tokens": max_tokens,
                           "temperature": 0.7}).encode()
        req = urllib.request.Request(
            base + "/chat/completions", data=body,
            headers={"Authorization": f"Bearer {key}",
                     "Content-Type": "application/json",
                     "User-Agent": "Mozilla/5.0"})
        status("propose", f"Asking {model} for one new feature")
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                return json.load(r)["choices"][0]["message"]["content"]
        except Exception as e:  # rate limit / transient: switch key and retry
            last = e
            print(f"  llm retry {attempt} ({model}): {e}")
            status("propose", f"{model} did not answer ({'rate limit' if '429' in str(e) else 'error'}); switching provider")
            if "413" in str(e):
                raise
            if any(code in str(e) for code in ("402", "403", "404", "410")):
                _dead.add(cur)  # account or model unusable for this run
                return llm(messages, max_tokens)
            _rr[0] += 1  # next key
            if "429" in str(e):
                time.sleep(10)  # Groq rate limit: back off
            elif attempt % len(provs) == len(provs) - 1:
                time.sleep(20)  # all keys were tried once; pause briefly
    raise RuntimeError(f"LLM failed: {last}")


def parse_json(text):
    m = re.search(r"\{.*\}", text, re.S)
    return json.loads(m.group(0))


def sh(cmd, cwd, env=None, timeout=900):
    e = dict(os.environ, PYTHONUTF8="1", **(env or {}))
    p = subprocess.run(cmd, cwd=cwd, env=e, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=timeout)
    return p.returncode, p.stdout + p.stderr


RESULT_RE = re.compile(r"^(PASSED|FAILED|ERROR|SKIPPED|XFAIL|XPASS) (.+?)\r?$", re.M)


def run_pytest(wt, ids):
    """Run pytest in worktree `wt` (uses its src/ via PYTHONPATH). Returns {id: outcome}."""
    code, out = sh([sys.executable, "-m", "pytest", "-q", "-rA", "--tb=line",
                    "-p", "no:cacheprovider", *ids], wt,
                   env={"PYTHONPATH": str(wt / "src")})
    res = {nid: outc for outc, nid in RESULT_RE.findall(out)}
    return res, out


def make_worktree(slug):
    wt = WORK / slug
    if wt.exists():
        sh(["git", "worktree", "remove", "--force", str(wt)], REPO)
        shutil.rmtree(wt, ignore_errors=True)
    code, out = sh(["git", "worktree", "add", "--detach", str(wt), BASE], REPO)
    if code:
        sys.exit(out)
    return wt


def apply_edits(wt, edits):
    for ed in edits:
        f = wt / ed["path"]
        if not f.exists():
            raise ValueError(f"file {ed['path']} does not exist")
        text = f.read_text(encoding="utf-8")
        n = text.count(ed["old"])
        if n == 0:  # tolerate indentation / trailing-space differences
            fl = text.split("\n")
            ol = [l.strip() for l in ed["old"].strip("\n").split("\n")]
            hits = [i for i in range(len(fl) - len(ol) + 1)
                    if [l.strip() for l in fl[i:i + len(ol)]] == ol]
            if len(hits) == 1:
                i = hits[0]
                new_lines = ed["new"].strip("\n").split("\n")
                fl[i:i + len(ol)] = new_lines
                f.write_text("\n".join(fl), encoding="utf-8")
                continue
        if n != 1:
            raise ValueError(f"'old' text found {n} times in {ed['path']} (must be exactly 1). "
                             f"Copy it verbatim from the provided source.")
        f.write_text(text.replace(ed["old"], ed["new"], 1), encoding="utf-8")


def source_context(seed_path, marker):
    """Excerpt starting at the focus class (kept small enough for the API limit)."""
    text = (REPO / seed_path).read_text(encoding="utf-8")
    start = max(text.find(marker), 0)
    return text[start:start + 9000]


PROMPT = """You design realistic feature-development tasks for the Python library `click` (version 8.5.1).

Focus area for this task: {focus}.
Already-taken titles (do NOT repeat or overlap them): {taken}

Design ONE new feature or behaviour change (NOT a bug fix) that a competent engineer could implement in 1-3 hours.
It must be verifiable with deterministic pytest tests that use only click's public API and `click.testing.CliRunner`.
No network, no timing-dependent tests.

Return ONLY a JSON object with these keys:
{{
  "title": "short feature title",
  "instruction": "Markdown spec for the engineer. Describe the new behaviour precisely: exact public names, signatures, accepted inputs, outputs, error messages/exit codes. Include 1-2 small examples. Do not mention tests or hidden files. Say the work happens in /app (the click repo) and that tests are run with pytest from /app.",
  "edits": [
    {{"path": "src/click/...", "old": "exact existing text copied verbatim from the source, unique in its file", "new": "replacement text"}}
  ],
  "test_file": "complete pytest module as Python source code (starts with imports, uses CliRunner) that asserts the new behaviour. NOT a file path. Every test name must start with test_."
}}

Rules:
- "old" must be copied character-for-character from the source below and occur exactly once in that file. Prefer short unique anchors (1-10 lines).
- Keep edits minimal but complete; the edits must make all tests pass.
- The new tests MUST FAIL on the current unmodified source, so they must exercise a new name, option, parameter or output that does not exist yet. Do not test existing behaviour.
- Do not change existing behaviour that the existing test suite relies on.
- Output JSON only, no markdown fences.

Source file {path}:
-----
{src}
-----
"""


def generate_candidate(idx, seed, taken, feedback=None):
    path, marker, focus = seed
    msgs = [{"role": "user", "content": PROMPT.format(
        focus=focus, taken=", ".join(taken) or "(none)", path=path,
        src=source_context(path, marker))}]
    if feedback:
        msgs.append({"role": "user", "content":
                     "Your previous answer failed validation:\n" + feedback +
                     "\nReturn a corrected full JSON object."})
    cand = parse_json(llm(msgs))
    for key in ("title", "edits", "test_file"):
        if key not in cand:
            raise ValueError(f"model reply missing '{key}'")
    tf = cand.get("test_file", "").strip()
    tf = re.sub(r"^```\w*\n|\n?```$", "", tf)  # strip code fences
    cand["test_file"] = re.sub(r"^\s*tests/\S+\.py\s*\n", "", tf) + "\n"  # strip path header
    return cand


def validate(slug, cand):
    """Returns (ok, feedback, info)."""
    status("apply", "Applying the proposed edits to a clean copy of pallets/click")
    wt = make_worktree(slug)
    try:
        apply_edits(wt, cand["edits"])
    except ValueError as e:
        return False, f"Edit error: {e}", None
    test_rel = f"tests/test_feature_{slug.replace('-', '_')}.py"
    (wt / test_rel).write_text(cand["test_file"], encoding="utf-8")
    ids = [f"{test_rel}::{n}" for n in re.findall(r"^def (test_\w+)", cand["test_file"], re.M)]
    if not ids:
        return False, ("test_file contains no test_ functions. test_file must be the full Python test source code, "
                       "not a file path. Start it with the imports and include def test_... functions."), None
    # 1) on baseline (no edits) the feature tests must fail
    status("gate1", "Check 1 of 3: the new tests must FAIL on the unmodified code")
    sh(["git", "checkout", "--", "."], wt)
    fail_res, _ = run_pytest(wt, ids)
    still_passing = [i for i in ids if fail_res.get(i) == "PASSED"]
    if still_passing:
        return False, ("These new tests already PASS on the unmodified baseline, so they do not test the feature: "
                       + ", ".join(still_passing)), None
    # 2) apply edits, then feature tests must pass
    status("gate2", "Check 2 of 3: the new tests must PASS after the edits")
    apply_edits(wt, cand["edits"])
    feat_res, feat_out = run_pytest(wt, ids)
    bad = [i for i in ids if feat_res.get(i) != "PASSED"]
    if bad:
        tail = "\n".join(feat_out.splitlines()[-40:])
        return False, f"Feature tests failing after your edits: {bad}\n{tail}", None
    # 3) full existing suite must still pass (pass_to_pass)
    status("gate3", "Check 3 of 3: the existing tests must still pass (no regressions)")
    base_ids = json.loads((WORK / "pass_to_pass_base.json").read_text())
    full_res, full_out = run_pytest(wt, [])  # whole suite, same addopts as grader
    regress = [i for i in base_ids if full_res.get(i) not in ("PASSED", "SKIPPED", "XFAIL")]
    if regress:
        tail = "\n".join(full_out.splitlines()[-40:])
        return False, f"Your edits broke existing tests: {regress[:10]}\n{tail}", None
    patch = sh(["git", "diff", "--", "src"], wt)[1]
    info = {"fail_to_pass": ids, "pass_to_pass": base_ids, "patch": patch,
            "test_file": cand["test_file"], "test_rel": test_rel}
    return True, "", info


def compute_pass_to_pass():
    """Baseline run of the existing suite; keep the tests that pass at BASE."""
    p = WORK / "pass_to_pass_base.json"
    if p.exists():
        return
    wt = make_worktree("baseline")
    res, _ = run_pytest(wt, [])  # whole suite, same addopts as grader
    ids = sorted(k for k, v in res.items() if v == "PASSED")
    p.write_text(json.dumps(ids, indent=1))
    print(f"baseline passing tests: {len(ids)}")


def write_package(slug, cand, info):
    d = TASKS / slug
    if d.exists():
        shutil.rmtree(d)
    (d / "environment").mkdir(parents=True)
    (d / "solution").mkdir()
    (d / "tests").mkdir()
    (d / "instruction.md").write_text(cand["instruction"].strip() + "\n", encoding="utf-8")
    (d / "environment" / "Dockerfile").write_text(f"""FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends git python3 python3-venv python3-pip ca-certificates && rm -rf /var/lib/apt/lists/*
RUN git clone {REPO_URL} /app && cd /app && git checkout {BASE}
RUN python3 -m venv /opt/venv && /opt/venv/bin/pip install -q -e /app pytest
ENV PATH="/opt/venv/bin:$PATH"
WORKDIR /app
""", encoding="utf-8")
    (d / "task.toml").write_text(f"""schema_version = "1.4"

[task]
name = "innodata/click-{slug}"
description = {json.dumps(cand["title"])}
keywords = ["python", "click", "feature"]

[metadata]
repo = "{REPO_URL}"
base_commit = "{BASE}"
repo_version = "8.5.1"
license = "BSD-3-Clause"  # pallets/click LICENSE.txt
track = "track-1-feature"
title = {json.dumps(cand["title"])}

[verifier]
timeout_sec = 900

[agent]
timeout_sec = 1800

[environment]
build_timeout_sec = 1200
cpus = 2
memory_mb = 4096
storage_mb = 10240
""", encoding="utf-8")
    patch = info["patch"]
    (d / "solution" / "solve.sh").write_text(
        "#!/bin/bash\nset -e\ncd /app\ncat > /tmp/solution.patch <<'PATCH_EOF'\n"
        + patch + "\nPATCH_EOF\ngit apply /tmp/solution.patch\n", encoding="utf-8")
    (d / "solution" / "solve.sh").chmod(0o755)
    (d / "tests" / "test_feature.py").write_text(info["test_file"], encoding="utf-8")
    (d / "tests" / "fail_to_pass.json").write_text(json.dumps(
        [i.replace(info["test_rel"], "tests/test_feature.py") for i in info["fail_to_pass"]], indent=1))
    (d / "tests" / "pass_to_pass.json").write_text(json.dumps(info["pass_to_pass"], indent=1))
    (d / "tests" / "test.sh").write_text("""#!/bin/bash
mkdir -p /logs/verifier
cp /tests/test_feature.py /app/tests/test_feature.py
cd /app
/opt/venv/bin/python /tests/grade.py
""", encoding="utf-8")
    (d / "tests" / "test.sh").chmod(0o755)
    shutil.copy(ROOT / "factory" / "grade.py", d / "tests" / "grade.py")
    # Windows text mode writes CRLF; force LF so bash scripts run in Linux containers.
    for f in d.rglob("*"):
        if f.is_file():
            b = f.read_bytes()
            if b"\r\n" in b:
                f.write_bytes(b.replace(b"\r\n", b"\n"))


def main(n=5):
    TASKS.mkdir(exist_ok=True)
    WORK.mkdir(exist_ok=True)
    if not (REPO / ".git").exists():
        sys.exit("repo-click clone missing")
    status("baseline", "Recording the existing test baseline inside the Linux container",
           target=n, accepted=[], current=1)
    compute_pass_to_pass()
    accepted = []  # tasks accepted in this run; the UI shows exactly these
    # keep tasks already accepted in earlier runs; track how many are pre-existing
    initial = sorted(p.name for p in TASKS.iterdir() if (p / "task.toml").exists())
    done = list(initial)
    taken = []
    for p in TASKS.iterdir():
        m = re.search(r'^title = (".*")$', (p / "task.toml").read_text(encoding="utf-8"), re.M) if (p / "task.toml").exists() else None
        if m:
            taken.append(json.loads(m.group(1)))
    # cycle through every seed (up to 3 passes) until n NEW tasks are accepted
    for seed_idx in range(len(SEEDS) * 3):
        if len(accepted) >= n:
            break
        seed = SEEDS[seed_idx % len(SEEDS)]
        feedback = None
        for attempt in range(1, 7):
            status("propose", "Choosing a feature idea", focus=seed[0], attempt=attempt,
                   max_attempts=6, current=min(len(accepted) + 1, n))
            print(f"[{len(accepted)+1}/{n}] seed {seed_idx+1} attempt {attempt}: {seed[0]}")
            try:
                cand = generate_candidate(seed_idx, seed, taken, feedback)
            except Exception as e:
                feedback = f"Invalid JSON or missing keys: {e}"
                continue
            slug = re.sub(r"[^a-z0-9]+", "-", cand["title"].lower()).strip("-")[:40].rstrip("-")
            if slug in done:
                feedback = "That title duplicates an existing task. Choose a different feature."
                continue
            try:
                ok, feedback, info = validate(slug, cand)
            except Exception as e:
                ok, feedback, info = False, f"Validation error: {e}", None
            if ok:
                status("write", f"Writing tasks/{slug} as a Harbor task package")
                write_package(slug, cand, info)
                taken.append(cand["title"])
                done.append(slug)
                accepted.append(slug)
                print(f"  OK -> tasks/{slug}")
                status("write", f"Accepted tasks/{slug}", accepted=list(accepted), last_rejection="")
                break
            print("  rejected:", feedback.splitlines()[0][:200])
            status("propose", "Candidate rejected; trying again",
                   last_rejection=feedback.splitlines()[0][:200])
    final = f"Finished: {len(accepted)} of {n} new tasks accepted"
    if len(accepted) < n:
        final += " (ran out of focus areas before the target)"
    status("done", final, accepted=list(accepted))
    print("tasks:", done)


if __name__ == "__main__":
    try:
        main(int(sys.argv[1]) if len(sys.argv) > 1 else 5)
    except BaseException as e:  # report the failure to the UI, then re-raise
        status("error", f"{type(e).__name__}: {e}")
        raise
