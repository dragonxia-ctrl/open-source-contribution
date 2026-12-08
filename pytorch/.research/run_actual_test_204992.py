import importlib.util
import sys
import unittest

import torch

WORK = r"C:\Users\joshu\workspace\pytorch-patches\.work\204992"
TEST = WORK + r"\test\dynamo\test_optimizers.py"


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, filename)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


opt_mod = load("torch.optim.optimizer", WORK + r"\torch\optim\optimizer.py")
adam_mod = load("torch.optim.adam", WORK + r"\torch\optim\adam.py")
nadam_mod = load("torch.optim.nadam", WORK + r"\torch\optim\nadam.py")
radam_mod = load("torch.optim.radam", WORK + r"\torch\optim\radam.py")
adamax_mod = load("torch.optim.adamax", WORK + r"\torch\optim\adamax.py")
adagrad_mod = load("torch.optim.adagrad", WORK + r"\torch\optim\adagrad.py")

torch.optim.Adam = adam_mod.Adam
torch.optim.AdamW = adam_mod.AdamW
torch.optim.NAdam = nadam_mod.NAdam
torch.optim.RAdam = radam_mod.RAdam
torch.optim.Adamax = adamax_mod.Adamax
torch.optim.Adagrad = adagrad_mod.Adagrad
print("loaded patched optimizer modules")

spec = importlib.util.spec_from_file_location("test_optimizers_patched", TEST)
test_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(test_mod)

suite = unittest.TestSuite()
suite.addTest(test_mod.End2EndTests("test_float64_params_compiled_step_matches_eager"))
result = unittest.TextTestRunner(verbosity=2).run(suite)
sys.exit(0 if result.wasSuccessful() else 1)
