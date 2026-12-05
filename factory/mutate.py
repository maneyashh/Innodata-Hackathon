"""Mutation check: do the feature tests catch deliberately broken implementations?

For each task, the reference patch is applied in a scratch worktree. Small
operator changes (==, and/or, True/False, <, >, not) are made to code lines
the patch adds (docstrings and comments are skipped). Each mutant is copied
into the task's Docker image and the fail_to_pass tests must fail on it.
A mutant the tests fail on is "killed".

Usage: python factory/mutate.py [task-slug ...]
Writes evidence/mutation.json.
"""
import ast, json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO = ROOT / "repo-click"
TASKS = ROOT / "tasks"
WORK = ROOT / "work" / "mutation"
EVID = ROOT / "evidence"
MAX_PER_TASK = 12

OPS = [
    (r"==", "!="),
    (r"!=", "=="),
    (r"\band\b", "or"),
    (r"\bor\b", "and"),
    (r"\bTrue\b", "False"),
    (r"\bFalse\b", "True"),
    (r"\bis not\b", "is"),
    (r"(?<![-=<>!])<(?![=<])", "<="),
    (r"(?<![-=<>])>(?![=>])", ">="),
    (r"\bnot (?=\w)", ""),
    (r"\breturn\b.*$", "return None"),
    (r"\bNone\b", "False"),
    (r'"[^"\n]+"', lambda m: m.group(0)[:-1] + 'X"'),
]


def sh(cmd, cwd=None, check=True, inp=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", input=inp)
    if check and r.returncode != 0:
        raise RuntimeError(f"{cmd}\n{r.stderr}")
    return r.stdout


def patch_of(task):
    text = (task / "solution" / "solve.sh").read_text(encoding="utf-8")
    return text.split("<<'PATCH_EOF'\n", 1)[1].split("\nPATCH_EOF", 1)[0] + "\n"


def non_code_lines(path):
    """Line numbers that are docstrings or comments."""
    src = path.read_text(encoding="utf-8")
    skip = set()
    for node in ast.walk(ast.parse(src)):
        body = getattr(node, "body", None)
        if (isinstance(body, list) and body and isinstance(body[0], ast.Expr)
                and isinstance(getattr(body[0], "value", None), ast.Constant)
                and isinstance(body[0].value.value, str)):
            d = body[0]
            skip.update(range(d.lineno, d.end_lineno + 1))
    for i, line in enumerate(src.splitlines(), 1):
        if line.strip().startswith("#"):
            skip.add(i)
    return skip


def mutants_from(patch, wt):
    """Yield (file, new_line_no, original_line, mutated_line, op) for added code lines."""
    out, cur_file, new_no, skip = [], None, 0, set()
    for line in patch.splitlines():
        if line.startswith("+++ b/"):
            cur_file = line[6:]
            skip = non_code_lines(wt / cur_file)
        elif line.startswith("@@"):
            new_no = int(re.search(r"\+(\d+)", line).group(1))
            continue
        elif line.startswith("+") and not line.startswith("+++"):
            text = line[1:]
            if text.strip() and new_no not in skip:
                for pat, rep in OPS:
                    m = re.search(pat, text)
                    if not m:
                        continue
                    new = rep(m) if callable(rep) else rep
                    mut = text[:m.start()] + new + text[m.end():]
                    if mut == text:
                        continue
                    shown = "string literal" if callable(rep) else (new.strip() or "(removed)")
                    op = f"{m.group(0).strip() or 'not'} -> {shown}"
                    out.append((cur_file, new_no, text, mut, op))
            new_no += 1
        elif not line.startswith("-"):
            new_no += 1
    return out


def run_f2p(cname, f2p):
    p = subprocess.run(
        ["docker", "exec", cname, "bash", "-c",
         "cd /app && find /app/src -name __pycache__ -prune -exec rm -rf {} + ; /opt/venv/bin/python -m pytest -q -rA --tb=no -p no:cacheprovider "
         + " ".join(repr(x) for x in f2p)],
        capture_output=True, text=True, encoding="utf-8", errors="replace")
    res = {nid: o for o, nid in re.findall(r"^(PASSED|FAILED|ERROR) (.+?)\r?$", p.stdout, re.M)}
    return sum(res.get(t) == "PASSED" for t in f2p), len(f2p)


def main(slugs):
    EVID.mkdir(exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    report = {}
    for task in sorted(TASKS.iterdir()):
        if slugs and task.name not in slugs:
            continue
        slug = task.name
        patch = patch_of(task)
        wt = WORK / slug
        sh(["git", "-C", str(REPO), "worktree", "remove", "--force", str(wt)], check=False)
        base_commit = re.search(r'base_commit = "(\w+)"', (task / "task.toml").read_text()).group(1)
        sh(["git", "-C", str(REPO), "worktree", "add", "--detach", str(wt), base_commit])
        cname = f"mut-{slug}"[:60]
        try:
            sh(["git", "apply", "-"], cwd=wt, inp=patch)
            muts = mutants_from(patch, wt)[:MAX_PER_TASK]
            img = f"click-mut-{slug}"
            sh(["docker", "build", "-q", "-t", img, str(task / "environment")])
            f2p = json.loads((task / "tests" / "fail_to_pass.json").read_text())
            sh(["docker", "rm", "-f", cname], check=False)
            sh(["docker", "create", "--name", cname, img, "sleep", "3600"])
            sh(["docker", "start", cname])
            sh(["docker", "cp", str(task / "tests" / "test_feature.py"), f"{cname}:/app/tests/test_feature.py"])
            changed = sorted(set(re.findall(r"^\+\+\+ b/(.+)$", patch, re.M)))
            for rel in changed:
                sh(["docker", "cp", str(wt / rel), f"{cname}:/app/{rel}"])
            ok, n = run_f2p(cname, f2p)  # reference patch must pass its own tests

            results = []
            for rel, lno, orig, mut, op in muts:
                lines = (wt / rel).read_text(encoding="utf-8").split("\n")
                if lines[lno - 1] != orig:
                    continue
                lines[lno - 1] = mut
                tmp = WORK / f"mutant_{slug}.py"
                tmp.write_text("\n".join(lines), encoding="utf-8", newline="\n")
                sh(["docker", "cp", str(tmp), f"{cname}:/app/{rel}"])
                mok, _ = run_f2p(cname, f2p)
                results.append({"file": rel, "line": lno, "op": op,
                                "original": orig.strip(), "mutant": mut.strip(),
                                "killed": mok < n})
                sh(["docker", "cp", str(wt / rel), f"{cname}:/app/{rel}"])
            killed = sum(r["killed"] for r in results)
            report[slug] = {"reference_f2p_passing": f"{ok}/{n}", "mutants": len(results),
                            "killed": killed,
                            "score": round(killed / len(results), 2) if results else None,
                            "details": results}
            print(f"{slug}: reference {ok}/{n}, killed {killed}/{len(results)}", flush=True)
        finally:
            sh(["docker", "rm", "-f", cname], check=False)
            sh(["git", "-C", str(REPO), "worktree", "remove", "--force", str(wt)], check=False)

    old = EVID / "mutation.json"
    merged = json.loads(old.read_text(encoding="utf-8")) if old.exists() else {}
    merged.update(report)
    old.write_text(json.dumps(merged, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
