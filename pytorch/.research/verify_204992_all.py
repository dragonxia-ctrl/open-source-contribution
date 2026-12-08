import sys

import torch
import torch.nn as nn

torch.set_num_threads(1)
D = torch.float64
GRADS = [0.5, -1.0, 0.125]


def _p():
    return nn.Parameter(torch.tensor([1.0], dtype=D))


def run(name, compiled):
    cls = getattr(torch.optim, name)
    p = _p()
    opt = cls([p], lr=0.1, momentum=0.9) if name == "SGD" else cls([p], lr=0.1)
    f = torch.compile(lambda: opt.step(), backend="aot_eager") if compiled else opt.step
    for g in GRADS:
        p.grad = torch.tensor([g], dtype=D)
        f()
    step = opt.state[p].get("step")
    return float(p), (step.dtype if isinstance(step, torch.Tensor) else None)


def emulate_fix():
    # Simulate passing the fp64 parameter dtype to the step counter. For this
    # fp64-only repro this is equivalent to the proposed param-aware helper.
    for mod_name in ("adam", "nadam", "radam", "adamax", "adagrad"):
        mod = __import__(f"torch.optim.{mod_name}", fromlist=["x"])
        mod._get_scalar_dtype = lambda *a, **k: torch.float64


print("torch:", torch.__version__, "default dtype:", torch.get_default_dtype())
if len(sys.argv) > 1 and sys.argv[1] == "fixed":
    emulate_fix()
    print("(simulating param-aware scalar dtype fix)")

names = ["Adam", "AdamW", "NAdam", "RAdam", "Adamax", "Adagrad", "SGD"]
for name in names:
    e, edt = run(name, False)
    c, cdt = run(name, True)
    print(
        f"{name:<8} eager={e!r:<22} compiled={c!r:<22} equal={e == c} "
        f"rel={abs(c - e) / abs(e):.2e} step_dtype={cdt}"
    )
