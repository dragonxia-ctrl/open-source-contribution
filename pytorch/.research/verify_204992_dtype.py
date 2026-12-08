import torch
import torch.nn as nn

torch.set_num_threads(1)
D = torch.float64
GRADS = [0.5, -1.0, 0.125]


def run(use_compile, step_dtype):
    p = nn.Parameter(torch.tensor([1.0], dtype=D))
    opt = torch.optim.Adam([p], lr=0.1)
    p.grad = torch.zeros_like(p)
    opt.step()  # initialize state; param unchanged for zero grad
    opt.state[p]["step"] = opt.state[p]["step"].to(step_dtype)
    fn = torch.compile(lambda: opt.step(), backend="aot_eager") if use_compile else opt.step
    for g in GRADS:
        p.grad = torch.tensor([g], dtype=D)
        fn()
    return float(p)


for step_dtype in (torch.float32, torch.float64):
    e = run(False, step_dtype)
    c = run(True, step_dtype)
    print(
        f"step_dtype={step_dtype} eager={e!r} compiled={c!r} "
        f"equal={e == c} rel={abs(c - e) / abs(e):.2e}"
    )
