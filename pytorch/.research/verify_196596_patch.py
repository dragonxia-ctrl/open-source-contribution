"""Verify the proposed #196596 fix by monkeypatching the inductor decomposition table.

Mirrors the patch: fall back to ATen when alpha == 0, since eager ignores the
matmul output (including NaNs) in that case.
"""

import torch
import torch._inductor.decomposition as idecomp
from torch.fx.experimental.symbolic_shapes import statically_known_true

aten = torch.ops.aten
_orig_addmm = idecomp.decompositions[aten.addmm.default]


def _patched_addmm(self, mat1, mat2, out_dtype=None, beta=1, alpha=1):
    if statically_known_true(alpha == 0):
        return NotImplemented
    return _orig_addmm(self, mat1, mat2, out_dtype, beta, alpha)


idecomp.decompositions[aten.addmm.default] = _patched_addmm

backend = "aot_eager_decomp_partition"
nan = float("nan")


def check(name, fn, args, exact=True):
    expected = fn(*args)
    actual = torch.compile(fn, backend=backend, fullgraph=True)(*args)
    if exact:
        ok = torch.equal(actual, expected)
    else:
        torch.testing.assert_close(actual, expected)
        ok = True
    print(f"{name}: eager={expected.flatten()[:3].tolist()} compiled={actual.flatten()[:3].tolist()} equal={ok}")
    assert ok, name


def f_alpha0(x, a, b):
    return torch.addmm(x, a, b, alpha=0)


def f_alpha0_beta0(x, a, b):
    return torch.addmm(x, a, b, alpha=0, beta=0)


def f_alpha_half(x, a, b):
    return torch.addmm(x, a, b, alpha=0.5)


x = torch.randn(1, 4)
b = torch.randn(4, 4)
a_nan = torch.full((1, 4), nan)
check("alpha=0, nan in matmul", f_alpha0, (x, a_nan, b))
check("alpha=0,beta=0, nan both", f_alpha0_beta0, (torch.full((1, 4), nan), a_nan, b))
check("alpha=0.5 sanity", f_alpha_half, (x, torch.randn(1, 4), b), exact=False)
print("ALL PASS")
