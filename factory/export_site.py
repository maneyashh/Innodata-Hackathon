"""Export the generated tasks and their validation results to site/tasks.json for the static (Vercel) viewer.
Run: python factory/export_site.py"""
import json, pathlib, tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"


def reward(agent, slug):
    hits = list((ROOT / "jobs").glob(f"val-{agent}-{slug}/*/verifier/reward.txt"))
    if not hits:
        return None
    try:
        return float(hits[0].read_text().strip())
    except ValueError:
        return None


tasks = []
for t in sorted((ROOT / "tasks").iterdir()):
    if not (t / "task.toml").exists():
        continue
    meta = tomllib.loads((t / "task.toml").read_text(encoding="utf-8"))
    instr = (t / "instruction.md").read_text(encoding="utf-8") if (t / "instruction.md").exists() else ""
    tasks.append({
        "slug": t.name,
        "title": meta.get("metadata", {}).get("title", t.name),
        "description": meta.get("task", {}).get("description", ""),
        "instruction": instr,
        "oracle": reward("oracle", t.name),
        "nop": reward("nop", t.name),
    })

SITE.mkdir(exist_ok=True)
(SITE / "tasks.json").write_text(json.dumps({"tasks": tasks}, indent=2), encoding="utf-8")
print(f"wrote {len(tasks)} tasks -> site/tasks.json")
