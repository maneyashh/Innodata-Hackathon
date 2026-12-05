"""Verifier: reward = 0 if any pass_to_pass test regresses, else fraction of fail_to_pass passing.

The feature tests and the existing regression tests run in separate pytest
processes, so a feature test that fails to import cannot mask or fake
regressions in the existing suite.
"""
import json, os, re, subprocess, sys

TESTS = os.path.dirname(os.path.abspath(__file__))
f2p = json.load(open(os.path.join(TESTS, "fail_to_pass.json")))
p2p = json.load(open(os.path.join(TESTS, "pass_to_pass.json")))
RESULT_RE = re.compile(r"^(PASSED|FAILED|ERROR|SKIPPED|XFAIL|XPASS) (.+?)\r?$", re.M)


def run(ids):
    p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-rA", "--tb=no",
                        "-p", "no:cacheprovider", *ids],
                       cwd="/app", capture_output=True, text=True)
    return {nid: out for out, nid in RESULT_RE.findall(p.stdout)}


res_f2p = run(f2p)
res_p2p = run(p2p)

regress = [t for t in p2p if res_p2p.get(t) not in ("PASSED", "SKIPPED", "XFAIL")]
passed_f2p = sum(res_f2p.get(t) == "PASSED" for t in f2p)
reward = 0.0 if regress else passed_f2p / len(f2p)
os.makedirs("/logs/verifier", exist_ok=True)
with open("/logs/verifier/reward.txt", "w") as fh:
    fh.write(str(reward))
print(f"fail_to_pass passed {passed_f2p}/{len(f2p)}; pass_to_pass regressions {len(regress)}; reward {reward}")
