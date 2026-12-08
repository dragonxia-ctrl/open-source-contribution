import importlib.util
import shutil
import sys
import unittest
from pathlib import Path

import torch

SRC = Path(r"C:\Users\joshu\AppData\Roaming\Python\Python313\site-packages\torch\optim")
DST = Path(r"C:\Users\joshu\workspace\pytorch-patches\.research\verify204992\torch\optim")
DST.mkdir(parents=True, exist_ok=True)
for name in (
    "optimizer.py",
    "adam.py",
    "adamw.py",
    "adamax.py",
    "adagrad.py",
    "radam.py",
    "nadam.py",
):
    text = (SRC / name).read_text(encoding="utf-8")
    (DST / name).write_text(text, encoding="utf-8", newline="\n")


def replace(filename, old, new, expected=1):
    p = DST / filename
    s = p.read_text(encoding="utf-8", newline="")
    got = s.count(old)
    assert got == expected, f"{filename}: expected {expected}, got {got}"
    p.write_text(s.replace(old, new), encoding="utf-8", newline="")


replace(
    "optimizer.py",
    """def _get_scalar_dtype(is_fused: bool | None = None) -> torch.dtype:
    if is_fused:
        return torch.float32
    return (
        torch.float64 if torch.get_default_dtype() == torch.float64 else torch.float32
    )
""",
    """def _get_scalar_dtype(
    is_fused: bool | None = None, param_dtype: torch.dtype | None = None
) -> torch.dtype:
    if is_fused:
        return torch.float32
    if param_dtype == torch.float64:
        return torch.float64
    return (
        torch.float64 if torch.get_default_dtype() == torch.float64 else torch.float32
    )
""",
)

replace(
    "adam.py",
    """                        if group["capturable"] or group["fused"]
                        else torch.tensor(step_val, dtype=_get_scalar_dtype())
""",
    """                        if group["capturable"] or group["fused"]
                        else torch.tensor(
                            step_val,
                            dtype=_get_scalar_dtype(param_dtype=p.dtype),
                        )
""",
)
replace(
    "adam.py",
    """                        else torch.tensor(0.0, dtype=_get_scalar_dtype(), device="cpu")
""",
    """                        else torch.tensor(
                            0.0,
                            dtype=_get_scalar_dtype(param_dtype=p.dtype),
                            device="cpu",
                        )
""",
)

replace(
    "adamax.py",
    """                        if group["capturable"]
                        else torch.tensor(step_val, dtype=_get_scalar_dtype())
""",
    """                        if group["capturable"]
                        else torch.tensor(
                            step_val,
                            dtype=_get_scalar_dtype(param_dtype=p.dtype),
                        )
""",
)
replace(
    "adamax.py",
    """                    if group["capturable"]
                    else torch.tensor(0.0, dtype=_get_scalar_dtype())
""",
    """                    if group["capturable"]
                    else torch.tensor(
                        0.0, dtype=_get_scalar_dtype(param_dtype=p.dtype)
                    )
""",
)

replace(
    "radam.py",
    """                        if group["capturable"]
                        else torch.tensor(step_val, dtype=_get_scalar_dtype())
""",
    """                        if group["capturable"]
                        else torch.tensor(
                            step_val,
                            dtype=_get_scalar_dtype(param_dtype=p.dtype),
                        )
""",
)
replace(
    "radam.py",
    """                        if group["capturable"]
                        else torch.tensor(0.0, dtype=_get_scalar_dtype())
""",
    """                        if group["capturable"]
                        else torch.tensor(
                            0.0, dtype=_get_scalar_dtype(param_dtype=p.dtype)
                        )
""",
)

replace(
    "nadam.py",
    """                            if group["capturable"]
                            else torch.tensor(step_val, dtype=_get_scalar_dtype())
""",
    """                            if group["capturable"]
                            else torch.tensor(
                                step_val,
                                dtype=_get_scalar_dtype(param_dtype=p.dtype),
                            )
""",
)
replace(
    "nadam.py",
    """                            if group["capturable"]
                            else torch.tensor(mu_prod_val, dtype=_get_scalar_dtype())
""",
    """                            if group["capturable"]
                            else torch.tensor(
                                mu_prod_val,
                                dtype=_get_scalar_dtype(param_dtype=p.dtype),
                            )
""",
)
replace(
    "nadam.py",
    """                        if group["capturable"]
                        else torch.tensor(0.0, dtype=_get_scalar_dtype())
""",
    """                        if group["capturable"]
                        else torch.tensor(
                            0.0, dtype=_get_scalar_dtype(param_dtype=p.dtype)
                        )
""",
)
replace(
    "nadam.py",
    """                        if group["capturable"]
                        else torch.tensor(1.0, dtype=_get_scalar_dtype())
""",
    """                        if group["capturable"]
                        else torch.tensor(
                            1.0, dtype=_get_scalar_dtype(param_dtype=p.dtype)
                        )
""",
)

replace(
    "adagrad.py",
    """                    if group["fused"]
                    else torch.tensor(0.0, dtype=_get_scalar_dtype())
""",
    """                    if group["fused"]
                    else torch.tensor(
                        0.0, dtype=_get_scalar_dtype(param_dtype=p.dtype)
                    )
""",
)
replace(
    "adagrad.py",
    """                        if group["fused"]
                        else torch.tensor(step_val, dtype=_get_scalar_dtype())
""",
    """                        if group["fused"]
                        else torch.tensor(
                            step_val,
                            dtype=_get_scalar_dtype(param_dtype=p.dtype),
                        )
""",
)
replace(
    "adagrad.py",
    """        if not step_is_tensor:
            for s in state_values:
                s["step"] = torch.tensor(
                    float(s["step"]), dtype=_get_scalar_dtype(is_fused=fused)
                )
""",
    """        if not step_is_tensor:
            for p, s in self.state.items():
                s["step"] = torch.tensor(
                    float(s["step"]),
                    dtype=_get_scalar_dtype(is_fused=fused, param_dtype=p.dtype),
                )
""",
)
replace(
    "adagrad.py",
    """                        if group["fused"]
                        else torch.tensor(0.0, dtype=_get_scalar_dtype())
""",
    """                        if group["fused"]
                        else torch.tensor(
                            0.0, dtype=_get_scalar_dtype(param_dtype=p.dtype)
                        )
""",
)

print("applied edits to 2.15 copies")


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, filename)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


opt_mod = load("torch.optim.optimizer", str(DST / "optimizer.py"))
adam_mod = load("torch.optim.adam", str(DST / "adam.py"))
adamw_mod = load("torch.optim.adamw", str(DST / "adamw.py"))
nadam_mod = load("torch.optim.nadam", str(DST / "nadam.py"))
radam_mod = load("torch.optim.radam", str(DST / "radam.py"))
adamax_mod = load("torch.optim.adamax", str(DST / "adamax.py"))
adagrad_mod = load("torch.optim.adagrad", str(DST / "adagrad.py"))

torch.optim.Adam = adam_mod.Adam
torch.optim.AdamW = adamw_mod.AdamW
torch.optim.NAdam = nadam_mod.NAdam
torch.optim.RAdam = radam_mod.RAdam
torch.optim.Adamax = adamax_mod.Adamax
torch.optim.Adagrad = adagrad_mod.Adagrad
print("loaded patched modules")

TEST = Path(
    r"C:\Users\joshu\workspace\pytorch-patches\.work\204992\test\dynamo\test_optimizers.py"
)
spec = importlib.util.spec_from_file_location("test_optimizers_patched", str(TEST))
test_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(test_mod)

suite = unittest.TestSuite()
suite.addTest(test_mod.End2EndTests("test_float64_params_compiled_step_matches_eager"))
result = unittest.TextTestRunner(verbosity=2).run(suite)
sys.exit(0 if result.wasSuccessful() else 1)
