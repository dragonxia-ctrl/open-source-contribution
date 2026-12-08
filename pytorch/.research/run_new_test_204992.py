import importlib
import importlib.util
import sys
import unittest

import torch

simulate = len(sys.argv) > 1 and sys.argv[1] == "simulate"
if simulate:
    for mod_name in ("adam", "nadam", "radam", "adamax", "adagrad"):
        mod = importlib.import_module(f"torch.optim.{mod_name}")
        mod._get_scalar_dtype = lambda *a, **k: torch.float64
    print("SIMULATING param-aware step dtype fix (fp64 params -> fp64 step)")

path = r"C:\Users\joshu\workspace\pytorch-patches\.work\204992\test\dynamo\test_optimizers.py"
spec = importlib.util.spec_from_file_location("test_optimizers_patched", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

suite = unittest.TestSuite()
suite.addTest(
    mod.End2EndTests("test_float64_params_compiled_step_matches_eager")
)
result = unittest.TextTestRunner(verbosity=2).run(suite)
sys.exit(0 if result.wasSuccessful() else 1)
