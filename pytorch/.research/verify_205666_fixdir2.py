import torch
import torch._dynamo
from torch._subclasses.fake_tensor import FakeTensorConverter

D = torch.float64

_orig = FakeTensorConverter.from_real_tensor


def _patched(self, *args, **kwargs):
    with torch._C.DisableTorchFunctionSubclass():
        return _orig(self, *args, **kwargs)


FakeTensorConverter.from_real_tensor = _patched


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


for name, cls in (("Passthru", Passthru), ("Plus1Outside", Plus1Outside), ("Plus1Inside", Plus1Inside)):
    x = torch.tensor([1.0, 2.0], dtype=D).as_subclass(cls)
    torch._dynamo.reset()
    eager = float(body(x))
    try:
        compiled = float(torch.compile(body, backend="aot_eager", fullgraph=True)(x))
        print(f"{name}: eager={eager!r} compiled={compiled!r} equal={eager == compiled}")
    except Exception as e:  # noqa: BLE001
        print(f"{name}: FAILED {type(e).__name__}: {str(e).splitlines()[0][:110]}")
