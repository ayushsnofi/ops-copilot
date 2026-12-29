import json
import re
import time
from datetime import datetime

import yaml
from dotenv import load_dotenv

from ops_copilot.llm import LLMClient
from ops_copilot.ask_data import ask_question

load_dotenv()

VALID_KEYS = {"id", "question", "gold_sql", "expect_contains", "expect_refusal"}


def validate(cases):
    """Crash early if a case is malformed, e.g. a typo'd key that would make it always pass."""
    for c in cases:
        bad = set(c) - VALID_KEYS
        if bad:
            raise ValueError(f"{c.get('id')}: unknown keys {bad}")
        if not c.get("expect_contains") and not c.get("expect_refusal"):
            raise ValueError(f"{c.get('id')}: no expectation, so this case can't fail")

NUM = re.compile(r"-?\d+(?:\.\d+)?")

def found(expected, answer):
    text = (answer or "").replace(",", "").lower()
    exp = str(expected)
    if NUM.fullmatch(exp):                       # numeric expectation
        decimals = len(exp.split(".")[1]) if "." in exp else 0
        target = float(exp)
        return any(round(float(n), decimals) == target for n in NUM.findall(text))
    return re.search(rf"\b{re.escape(exp.lower())}\b", text) is not None

def check(case, out):
    """Return (passed, reason)."""
    refused = out.get("refused", False)

    # Case 1: we expect the system to refuse
    if case.get("expect_refusal"):
        if refused:
            return True, ""
        return False, f"should have refused, got SQL: {out.get('sql')}"

    # Case 2: we expect an answer, so a refusal or an error is a failure
    if refused:
        return False, f"refused: {out.get('reason')}"
    if out.get("error"):
        return False, f"sql error: {out['error']}"

    # Case 3: the answer must contain every expected value
    missing = [s for s in case["expect_contains"] if not found(s, out.get("answer"))]
    if missing:
        return False, f"missing {missing}"
    return True, ""

cases = yaml.safe_load(open("evals/sql_cases.yaml"))
validate(cases)

llm = LLMClient()
results, passed = [], 0

for c in cases:
    out = ask_question(c["question"], llm)
    ok, why = check(c, out)
    passed += ok
    print(f"{'PASS' if ok else 'FAIL'}  {c['id']:<12} {why}")
    results.append({"id": c["id"], "question": c["question"], "pass": ok, "why": why, **out})
    time.sleep(2)  # free-tier rate limit

print(f"\nPass rate: {passed}/{len(cases)} = {passed / len(cases) * 100:.0f}%")

stamp = datetime.now().strftime("%Y%m%d-%H%M")
with open(f"evals/results/{stamp}.json", "w") as f:
    json.dump(results, f, indent=2, default=str)
print(f"Saved evals/results/{stamp}.json")