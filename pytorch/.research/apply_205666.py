from pathlib import Path

BASE = Path(r"C:\Users\joshu\workspace\pytorch-patches\.work\205666")


def replace(path, old, new, expected=1):
    p = BASE / path
    s = p.read_text(encoding="utf-8", newline="")
    got = s.count(old)
    assert got == expected, f"{path}: expected {expected}, got {got}"
    p.write_text(s.replace(old, new), encoding="utf-8", newline="")


replace(
    r"torch\_subclasses\fake_tensor.py",
    """        out = self.meta_converter(
            t,
            shape_env=shape_env,
            callback=mk_fake_tensor,
            source=source,
            symbolic_context=symbolic_context,
            trace=trace,
        )
""",
    """        # Converting a tensor to meta must not run a subclass's
        # __torch_function__: the converter reads attributes like `_base`, and
        # an implementation that post-processes results would otherwise run
        # real ops while a FakeTensorMode is active (gh-205666).
        with torch._C.DisableTorchFunctionSubclass():
            out = self.meta_converter(
                t,
                shape_env=shape_env,
                callback=mk_fake_tensor,
                source=source,
                symbolic_context=symbolic_context,
                trace=trace,
            )
""",
)

replace(
    r"test\dynamo\test_subclasses.py",
    """    def test_base_torch_function_tracing(self):
        def fn(x):
            return torch.add(x, 1)
""",
    """    def test_torch_function_computed_return_with_aot_autograd(self):
        # gh-205666: converting a subclass input to a fake tensor must not
        # dispatch its __torch_function__; the extra op would run under
        # FakeTensorMode and leave a real tensor in the graph.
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

        def fn(x):
            return x.sin().sum()

        for cls in (Plus1Outside, Plus1Inside):
            with self.subTest(cls=cls.__name__):
                x = torch.tensor([1.0, 2.0], dtype=torch.float64).as_subclass(cls)
                torch._dynamo.reset()
                expected = fn(x)
                actual = torch.compile(fn, backend="aot_eager", fullgraph=True)(x)
                self.assertEqual(actual, expected)

    def test_base_torch_function_tracing(self):
        def fn(x):
            return torch.add(x, 1)
""",
)

print("edits applied")
