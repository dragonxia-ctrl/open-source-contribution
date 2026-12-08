import torch

D = torch.float64
calls = []


class Logged(torch.Tensor):
    @classmethod
    def __torch_function__(cls, func, types, args=(), kwargs=None):
        calls.append(getattr(func, "__name__", str(func)))
        with torch._C.DisableTorchFunctionSubclass():
            out = func(*args, **(kwargs or {}))
        return out + 1.0 if torch.is_tensor(out) else out


x = torch.tensor([1.0, 2.0], dtype=D).as_subclass(Logged)
print("type:", type(x).__name__)
print("_is_view:", x._is_view())
try:
    print("_base type:", type(x._base).__name__, "_base is x:", x._base is x)
except Exception as e:
    print("_base access failed:", type(e).__name__, str(e)[:100])
print("torch_function calls after metadata access:", calls)

calls.clear()
from torch._subclasses.fake_tensor import FakeTensorMode

with FakeTensorMode() as mode:
    try:
        ft = mode.from_tensor(x)
        print("from_tensor ok:", ft)
    except Exception as e:
        print("from_tensor failed:", type(e).__name__, str(e).splitlines()[0][:140])
print("torch_function calls during from_tensor:", calls)
