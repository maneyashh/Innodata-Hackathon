# Technical explanation

## What the pipeline does

`factory/generate.py` produces Harbor 0.25 task packages for pallets/click 8.5.1
(commit `08b803cf32ceb2ae6a772c62d5da42757a897d44`, BSD-3-Clause).

For each task:

1. **Seed.** One of ten focus areas (for example `Option` in `core.py`, `Choice` in
   `types.py`, `HelpFormatter`, `CliRunner`) is passed to the model so tasks differ.
2. **Propose.** An LLM returns one new feature as JSON: a title, exact search/replace
   edits to `src/click/*.py`, and a pytest file. The model is `openai/gpt-oss-120b`
   on Groq. Groq keys rotate on rate limits. NVIDIA and OpenRouter are fallbacks.
3. **Apply.** Edits are applied to a git worktree at the base commit. Anchors match
   with whitespace tolerance. An anchor that matches zero or several places is an error.
4. **Validate** (the gate; a candidate is only kept if all checks pass):
   - the new tests **fail** on the unmodified base commit;
   - the new tests **pass** after the edits;
   - the existing suite (`pass_to_pass`) **still passes** after the edits.
   On failure the error text is fed back to the model for up to 6 attempts per seed.
5. **Package.** Writes `tasks/<slug>/` with `instruction.md`, `task.toml` (base commit,
   license, timeouts), `environment/Dockerfile`, `solution/solve.sh` (the reference
   patch), and `tests/` (feature tests, `fail_to_pass.json`, `pass_to_pass.json`, `grade.py`, `test.sh`).

The verifier (`factory/grade.py`, copied into every task) runs the feature tests and the
pass-to-pass tests in separate pytest processes, so one failing group cannot mask the other.
The pass-to-pass list is the 2604 tests that pass on the base commit inside the Linux
container. 24 environment-specific failures and 1 xfail are excluded.

## Models and tools

| Use | Tool |
|---|---|
| Task generation | Groq `openai/gpt-oss-120b` (keys 1–6 rotate), fallback NVIDIA `mistralai/mistral-large-4-1t-a52b`, OpenRouter `qwen/qwen3.6-35b-a3b` |
| Task runner | Harbor 0.25.0 (`harbor run -a nop|oracle`) |
| Test runner | pytest (repo's own `addopts`, so `stress` tests are deselected) |
| Mutation testing | `factory/mutate.py`, AST-level operator swaps on lines the reference patch adds |
| Environment | Docker (`factory/Dockerfile`), launched by `factory/run_in_docker.ps1` |

## Validation evidence

Harbor matrix for the five shipped tasks, with `-k 1 --no-delete -y`:
`nop` (no change, must fail) and `oracle` (reference patch, must pass).
Every task: `nop` reward 0.0, `oracle` reward 1.0. Logs are in `jobs/final/` after `validate.sh` runs.

Mutation testing (`evidence/mutation.json`): 18 of 23 mutants killed.

| Task | Killed | Mutants |
|---|---|---|
| add-choicelist-param-type-for-comma-sepa | 6 | 8 |
| add-positivefloat-param-type-for-values | 2 | 3 |
| add-public-format-option-helper | 3 | 3 |
| allow-list-of-strings-as-input-to-clirun | 1 | 1 |
| support-passing-a-pre-created-option-ins | 6 | 8 |

All 5 survivors are annotation-only changes (type hints) that do not change behaviour,
so they are equivalent mutants. Every behavioural mutant was killed.

## Manual fixes (documented, not hidden)

The pipeline is automatic, but these hand edits were made after generation. Each one
is listed so judges can see exactly what a human changed.

1. **Added tests** to the generated `tests/test_feature.py` (and matching `fail_to_pass.json` IDs):
   - ChoiceList: `test_choicelist_name_and_repr`, `test_choicelist_case_sensitive_by_default`
   - PositiveFloat: `test_positive_float_non_integer_negative_keeps_decimal`
   - Public-format: `test_format_option_default_is_not_flag`
   Reason: mutation survivors showed behavioural gaps the generated tests did not cover.
2. **Exact assertion** in support-passing: the error message check was changed from a
   substring match to an exact string match. Reason: a weaker assertion let a mutant survive.
3. **Line endings** were normalised from CRLF to LF across all task files. The generator now
   writes LF. Reason: mixed line endings made files differ between Windows and the Linux container.
4. **Removed one fail_to_pass test** from an earlier, now-archived task because it passed on
   the base commit (the gate would now reject this automatically).

## Known limits (disclosed)

- **Batch, not continuous.** `generate.py <n>` runs a batch. It does not run as a
  service. The UI's Generate button runs one batch in Docker.
- **Free-tier provider fragility.** Groq rate limits and provider model changes can slow
  or stop a run. Rotation and fallbacks handle most cases; a run can still fail.
- **Public-format helper is thin.** `format_option` is a small helper. It is kept because
  it passed every check, but it is the weakest of the five for variation.
- **Mutation coverage is partial.** Mutants are simple operator swaps, not a full
  mutation suite. The 18/23 result is a floor, not a full quality measure.
- **Upstream novelty** was checked by search: none of the five feature names appear in
  pallets/click 8.5.1 source or in the newer tags available at the time.
- **Public site is a snapshot.** https://innodata.vercel.app/ is a static viewer of
  `site/tasks.json`. It does not run the pipeline. Run the pipeline locally with
  `factory/run_in_docker.ps1`.
