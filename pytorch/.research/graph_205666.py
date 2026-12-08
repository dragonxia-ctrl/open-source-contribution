import torch
import torch._dynamo

torch._dynamo.reset()
D = torch.float64


class Plus1Outside(torch.Tensor):
    @classmethod
    def __torch_function__(cls, func, types, args=(), kwargs=None):
        with torch._C.DisableTorchFunctionSubclass():
            out = func(*args, **(kwargs or {}))
        return out + 1.0 if torch.is_tensor(out) else out


def body(x):
    return x.sin().sum()


graphs = []


def backend(gm, example_inputs):
    graphs.append(gm)
    print("=== Dynamo graph ===")
    gm.graph.print_tabular()
    print("=== example inputs ===")
    for inp in example_inputs:
        print(" ", type(inp), repr(inp))
    return gm.forward


x = torch.tensor([1.0, 2.0], dtype=D).as_subclass(Plus1Outside)
out = torch.compile(body, backend=backend)(x)
print("out:", out)
