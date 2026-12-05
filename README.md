# Coding Task Factory (Track 1, pallets/click 8.5.1)

Generates five verified feature-development tasks in Harbor 0.25 format from the click repo at commit `08b803cf32ceb2ae6a772c62d5da42757a897d44`.

**Run the pipeline:** `powershell -ExecutionPolicy Bypass -File factory/run_in_docker.ps1 5` (steps below). Design, models, validation numbers, and manual fixes are in [TECHNICAL.md](TECHNICAL.md).

## What is here
- `tasks/` - the five accepted live-generated task packages (`instruction.md`, `solution/`, `tests/`, `environment/Dockerfile`, `task.toml`).
- `factory/` - the generator (`generate.py`), the verifier template (`grade.py`), the mutation tester (`mutate.py`), the Docker setup (`Dockerfile`) and launchers (`run_in_docker.ps1`, `run_in_docker.sh`).
- `validate.sh` - runs the Harbor `oracle` and `nop` checks for every task.
- `ui/` - the local viewer (`python ui/server.py`, then open http://127.0.0.1:8765).
- `site/` - static copy of the viewer for Vercel (`vercel.json` serves this folder). It reads `site/tasks.json`, which `python factory/export_site.py` regenerates from `tasks/` and `jobs/`. Generation is local-only.
- `evidence/mutation.json` - mutation-testing results.
- `jobs/` - Harbor validation run output for the five tasks.
- `work/` is local scratch and is not committed (the Docker run rebuilds what it needs).

## Setup (Windows, step by step)
1. Install Docker Desktop and start it.
2. Put your provider keys in Windows user environment variables (one `setx` per key, e.g. `setx GROQ_API_KEY "your-key"`). Open a new PowerShell after setting them.
3. Open PowerShell in this project folder and run:
   `powershell -ExecutionPolicy Bypass -File factory/run_in_docker.ps1 5`

The script builds the image, computes the pass-to-pass baseline inside Linux (2604 passing tests), and generates up to 5 tasks. Accepted tasks already in `tasks/` are kept and skipped.

## Validation
Each task was checked with Harbor 0.25.0:
- `nop` (no change) must score 0.0 and `oracle` (reference patch) must score 1.0.
- Final run (all five tasks, `-k 1 --no-delete -y`, after the license change): `jobs/final/`. Results: nop 0.0 and oracle 1.0 for all five tasks. Older runs are in `jobs/val-*` and `jobs/val2-*`. Run `bash validate.sh` to repeat the final run.

| Task | nop | oracle |
|---|---|---|
| add-choicelist-param-type-for-comma-sepa | 0/5 | 5/5 |
| add-positivefloat-param-type-for-values | 0/3 | 3/3 |
| add-public-format-option-helper | 0/3 | 3/3 |
| allow-list-of-strings-as-input-to-clirun | 0/1 | 1/1 |
| support-passing-a-pre-created-option-ins | 0/2 | 2/2 |

## Mutation testing
`factory/mutate.py` applies small code mutations to the reference patch and checks that the feature tests catch them. Results are in `evidence/mutation.json`.

| Task | Killed | Survivors |
|---|---|---|
| add-choicelist-param-type-for-comma-sepa | 6/8 | 2 annotation-only (`None -> False` in type hints) |
| add-positivefloat-param-type-for-values | 2/3 | 1 annotation-only |
| add-public-format-option-helper | 3/3 | none |
| allow-list-of-strings-as-input-to-clirun | 1/1 | none |
| support-passing-a-pre-created-option-ins | 6/8 | 2 annotation-only |

All 5 survivors change only type annotations, so they do not change behavior. Every behavioral mutant is killed.

## Known limits
- 24 baseline tests fail in this environment and are excluded from the regression check.
- The generator needs internet access and working LLM keys; tasks it writes are only accepted after they pass every check above.
