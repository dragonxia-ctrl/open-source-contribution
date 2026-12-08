import torch

print("torch:", torch.__version__)
torch.manual_seed(0)


def f_alpha0(x, a, b):
    return torch.addmm(x, a, b, alpha=0)


def f_beta0(x, a, b):
    return torch.addmm(x, a, b, beta=0)


nan = float("nan")

x = torch.randn(4)
a = torch.full((1, 4), nan)
b = torch.randn(4, 4)
backend = "aot_eager_decomp_partition"
print("alpha=0 eager:   ", f_alpha0(x, a, b))
print("alpha=0 compiled:", torch.compile(f_alpha0, backend=backend, fullgraph=True)(x, a, b))

x2 = torch.full((1, 4), nan)
a2 = torch.randn(1, 4)
print("beta=0 eager:    ", f_beta0(x2, a2, b))
print("beta=0 compiled: ", torch.compile(f_beta0, backend=backend, fullgraph=True)(x2, a2, b))
