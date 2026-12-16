"""Exercise the local grading path with synthetic Jasmine logs, without Docker."""

import importlib.util
import sys
import tempfile
import types
from pathlib import Path

if importlib.util.find_spec("modal") is None:
    # The harness imports its cloud runner eagerly. No evaluation runs use it here.
    sys.modules["swebench.harness.modal_eval"] = types.ModuleType("swebench.harness.modal_eval")

from swebench.harness.constants import END_TEST_OUTPUT, START_TEST_OUTPUT, TEST_EXIT_CODE
from swebench.harness.grading import get_eval_report, get_logs_eval
from swebench.types import TestSpec


def grade(path, failure, maintained):
    spec = TestSpec(
        instance_id="markedjs__marked-example",
        repo="markedjs/marked",
        image="unused",
        version="example",
        eval_script_list=[],
        FAIL_TO_PASS=["target"],
        PASS_TO_PASS=maintained,
        log_parser="parse_log_marked",
        eval_type="fail_only",
    )
    code = int(bool(failure))
    line = f"1) {failure}" if failure else ""
    path.write_text(
        f"{START_TEST_OUTPUT}\n{line}\n2 specs, {code} failures\n"
        f"{END_TEST_OUTPUT}\n{TEST_EXIT_CODE}: {code}\n"
    )
    parsed, found = get_logs_eval(spec, str(path))
    assert found and parsed == ({failure: "FAILED"} if failure else {})
    prediction = {"instance_id": spec.instance_id, "model_patch": "placeholder"}
    report = get_eval_report(spec, prediction, str(path), True)[spec.instance_id]
    print(f"{parsed=} {maintained=} resolved={report['resolved']}")
    return report["resolved"]


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        log = Path(tmp) / "output.txt"
        assert grade(log, None, []) is True
        assert grade(log, "target", []) is False
        assert grade(log, "other", ["other"]) is False
        # Observation on 02e7a74. A policy change might change this result.
        assert grade(log, "other", []) is True
