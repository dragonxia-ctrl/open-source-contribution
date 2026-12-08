import torch
import torch.nn as nn

torch.set_num_threads(1)
D = torch.float64
print("torch:", torch.__version__)
print("default dtype:", torch.get_default_dtype())
GRADS = [0.5, -1.0, 0.125]


def _p():
    return nn.Parameter(torch.tensor([1.0], dtype=D))


def adam_compiled():
    p = _p()
    opt = torch.optim.Adam([p], lr=0.1)
    step = torch.compile(lambda: opt.step(), backend="aot_eager")
    for g in GRADS:
        p.grad = torch.tensor([g], dtype=D)
        step()
    return float(p), opt.state[p]["step"]


def adam_eager():
    p = _p()
    opt = torch.optim.Adam([p], lr=0.1)
    for g in GRADS:
        p.grad = torch.tensor([g], dtype=D)
        opt.step()
    return float(p), opt.state[p]["step"]


for name, mod in [("Adam", torch.optim), ("AdamW", torch.optim)]:
    pass

e, _ = adam_eager()
c, step = adam_compiled()
print(f"Adam eager={e!r} compiled={c!r} equal={e == c} rel={abs(c - e) / abs(e):.2e} step_dtype={step.dtype}")

# AdamW via a separate code object
def adamw_eager():
    p = _p()
    opt = torch.optim.AdamW([p], lr=0.1)
    for g in GRADS:
        p.grad = torch.tensor([g], dtype=D)
        opt.step()
    return float(p)

def adamw_compiled():
    p = _p()
    opt = torch.optim.AdamW([p], lr=0.1)
    step = torch.compile(lambda: opt.step(), backend="aot_eager")
    for g in GRADS:
        p.grad = torch.tensor([g], dtype=D)
        step()
    return float(p)

e, c = adamw_eager(), adamw_compiled()
print(f"AdamW eager={e!r} compiled={c!r} equal={e == c} rel={abs(c - e) / abs(e):.2e}")
