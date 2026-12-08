import traceback

import torch

D = torch.float64


class Plus1Outside(torch.Tensor):
    @classmethod
    def __torch_function__(cls, func, types, args=(), kwargs=None):
        with torch._C.DisableTorchFunctionSubclass():
            out = func(*args, **(kwargs or {}))
        return out + 1.0 if torch.is_tensor(out) else out


def body(x):
    return x.sin().sum()


x = torch.tensor([1.0, 2.0], dtype=D).as_subclass(Plus1Outside)
try:
    torch.compile(body, backend="aot_eager")(x)
except Exception:
    traceback.print_exc()
