"""Repro for https://github.com/pytorch/pytorch/issues/205666"""

import torch
import torch._dynamo

print(f"torch {torch.__version__}")
D = torch.float64


class Passthru(torch.Tensor):
    @classmethod
    def __torch_function__(cls, func, types, args=(), kwargs=None):
        with torch._C.DisableTorchFunctionSubclass():
            return func(*args, **(kwargs or {}))


class Plus1Outside(torch.Tensor):
    @classmethod
    def __torch_function__(cls, func, types, args=(), kwargs=None):
        with torch._C.DisableTorchFunctionSubclass():
            out = func(*args, **(kwargs or {}))
        return out + 1.0 if torch.is_tensor(out) else out


class Plus1Inside(torch.Tensor):
    @classmethod
    def __torch_function__(cls, func, types, args=(), kwargs=None):
        with torch._C.DisableTorchFunctionSubclass():
            out = func(*args, **(kwargs or {}))
            return out + 1.0 if torch.is_tensor(out) else out


def body(x):
    return x.sin().sum()


def run(cls, backend=None):
    x = torch.tensor([1.0, 2.0], dtype=D).as_subclass(cls)
    torch._dynamo.reset()
    try:
        out = body(x) if backend is None else torch.compile(body, backend=backend)(x)
        return f"ok {float(out):.10f}"
    except Exception as exc:  # noqa: BLE001
        first = str(exc).splitlines()[0]
        kind = (
            "AssertionError(FakeTensor)"
            if "Please convert all Tensors" in str(exc)
            else type(exc).__name__
        )
        return f"{kind}: {first[:80]}"


for name, cls in (("Passthru", Passthru), ("Plus1Outside", Plus1Outside), ("Plus1Inside", Plus1Inside)):
    print(f"\n  {name}:")
    for backend in (None, "eager", "aot_eager", "inductor"):
        tag = "plain eager" if backend is None else f'backend="{backend}"'
        print(f"    {tag:<18} -> {run(cls, backend)}")
