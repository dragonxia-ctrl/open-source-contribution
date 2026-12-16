"""Inspect the requested launch arguments without running a server or opening a port."""

import sys
from types import ModuleType, SimpleNamespace
from unittest.mock import patch

from dspy.clients import lm_local


class CommandCaptured(Exception):
    pass


def capture(extra):
    lm = SimpleNamespace(model="local:example", launch_kwargs=extra)
    with (
        patch.dict(sys.modules, {"sglang": ModuleType("sglang")}),
        patch.object(lm_local, "get_free_port", return_value=12345),
        patch.object(lm_local.subprocess, "Popen", side_effect=CommandCaptured) as launch,
    ):
        try:
            lm_local.LocalProvider.launch(lm)
        except CommandCaptured:
            return launch.call_args.args[0]
        raise AssertionError("No server command captured")


if __name__ == "__main__":
    default = capture({})
    requested = capture({"extra_args": "--cuda-graph-max-bs 96"})
    print("Same argv:", default == requested)
    print("Flag forwarded:", "--cuda-graph-max-bs" in requested)
    assert default == requested and "--cuda-graph-max-bs" not in requested
