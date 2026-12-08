import torch
import torch._dynamo
import torch._subclasses.meta_utils as meta_utils

D = torch.float64

_orig_call = meta_utils.MetaConverter.__call__


def _patched_call(self, t, shape_env=None, *, callback=None, source=None,
                  symbolic_context=None, trace=True):
    with torch._C.DisableTorchFunctionSubclass():
        return _orig_call(
            self, t, shape_env, callback=callback, source=source,
            symbolic_context=symbolic_context, trace=trace,
        )


meta_utils.MetaConverter.__call__ = _patched_call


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


for name, cls in (("Plus1Outside", Plus1Outside), ("Plus1Inside", Plus1Inside)):
    x = torch.tensor([1.0, 2.0], dtype=D).as_subclass(cls)
    torch._dynamo.reset()
    eager = float(body(x))
    try:
        compiled = float(torch.compile(body, backend="aot_eager")(x))
        print(f"{name}: eager={eager!r} compiled={compiled!r} equal={eager == compiled}")
    except Exception as e:  # noqa: BLE001
        print(f"{name}: FAILED {type(e).__name__}: {str(e).splitlines()[0][:120]}")
