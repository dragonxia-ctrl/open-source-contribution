from pathlib import Path

BASE = Path(r"C:\Users\joshu\workspace\pytorch-patches\.work")


def replace(path, old, new, expected=1):
    p = BASE / path
    s = p.read_text(encoding="utf-8", newline="")
    got = s.count(old)
    assert got == expected, f"{path}: expected {expected} occurrence(s), got {got}"
    p.write_text(s.replace(old, new), encoding="utf-8", newline="")


# ---------------- 207744: LossCTC.cu bounds check ----------------
replace(
    r"207744\aten\src\ATen\native\cuda\LossCTC.cu",
    """  // bookkeeping
  int64_t b = threadIdx.y + blockIdx.y * blockDim.y;
  int64_t input_length = input_lengths[b];
  int64_t target_length = target_lengths[b];
  int64_t lp_batch_offset = b*lp_batch_stride;
  int64_t la_batch_offset = b*la_batch_stride;
  int64_t tg_batch_offset = tg_batch_offsets[b];

  if (b >= batch_size)
    return;
""",
    """  // bookkeeping
  int64_t b = threadIdx.y + blockIdx.y * blockDim.y;

  if (b >= batch_size)
    return;

  int64_t input_length = input_lengths[b];
  int64_t target_length = target_lengths[b];
  int64_t lp_batch_offset = b*lp_batch_stride;
  int64_t la_batch_offset = b*la_batch_stride;
  int64_t tg_batch_offset = tg_batch_offsets[b];
""",
)

# ---------------- 196596: inductor addmm decomposition ----------------
replace(
    r"196596\torch\_inductor\decomposition.py",
    """    if out_dtype is not None:
        return NotImplemented

    def add_input(out: torch.Tensor) -> torch.Tensor:
""",
    """    if out_dtype is not None:
        return NotImplemented
    # When alpha == 0, eager ignores the matmul output, including NaNs. The
    # rewrites below compute `alpha * out`, where 0 * NaN is NaN, so fall back
    # to the ATen implementation.
    if statically_known_true(alpha == 0):
        return NotImplemented

    def add_input(out: torch.Tensor) -> torch.Tensor:
""",
)

replace(
    r"196596\test\inductor\test_torchinductor.py",
    """    def test_addmm(self):
        def fn(a, b, c):
            return (torch.addmm(a + 1, b + 2, c + 3) + 4,)

        self.common(
            fn,
            (
                torch.randn(8, 8),
                torch.randn(8, 8),
                torch.randn(8, 8),
            ),
        )

    def test_addmv(self):
""",
    """    def test_addmm(self):
        def fn(a, b, c):
            return (torch.addmm(a + 1, b + 2, c + 3) + 4,)

        self.common(
            fn,
            (
                torch.randn(8, 8),
                torch.randn(8, 8),
                torch.randn(8, 8),
            ),
        )

    def test_addmm_alpha_zero_nan(self):
        # gh-196596: alpha == 0 ignores the matmul result, including NaNs, so
        # the decomposition must not compute `0 * nan`.
        def fn_alpha0(bias, mat1, mat2):
            return torch.addmm(bias, mat1, mat2, alpha=0)

        def fn_alpha0_beta0(bias, mat1, mat2):
            return torch.addmm(bias, mat1, mat2, alpha=0, beta=0)

        bias = torch.randn(4, device=self.device)
        mat1 = torch.full((1, 4), float("nan"), device=self.device)
        mat2 = torch.randn(4, 4, device=self.device)

        for fn in (fn_alpha0, fn_alpha0_beta0):
            expected = fn(bias, mat1, mat2)
            actual = torch.compile(fn, fullgraph=True)(bias, mat1, mat2)
            self.assertEqual(actual, expected)

    def test_addmv(self):
""",
)

# ---------------- 204992: optimizer scalar dtype ----------------
replace(
    r"204992\torch\optim\optimizer.py",
    """def _get_scalar_dtype(is_fused: bool | None = None) -> torch.dtype:
    if is_fused:
        return torch.float32
    return (
        torch.float64 if torch.get_default_dtype() == torch.float64 else torch.float32
    )
""",
    """def _get_scalar_dtype(
    is_fused: bool | None = None, param_dtype: torch.dtype | None = None
) -> torch.dtype:
    if is_fused:
        return torch.float32
    if param_dtype == torch.float64:
        return torch.float64
    return (
        torch.float64 if torch.get_default_dtype() == torch.float64 else torch.float32
    )
""",
)

replace(
    r"204992\torch\optim\adam.py",
    """                        if group["capturable"] or group["fused"]
                        else torch.tensor(step_val, dtype=_get_scalar_dtype())
""",
    """                        if group["capturable"] or group["fused"]
                        else torch.tensor(
                            step_val,
                            dtype=_get_scalar_dtype(param_dtype=p.dtype),
                        )
""",
)

replace(
    r"204992\torch\optim\adam.py",
    """                        else torch.tensor(0.0, dtype=_get_scalar_dtype(), device="cpu")
""",
    """                        else torch.tensor(
                            0.0,
                            dtype=_get_scalar_dtype(param_dtype=p.dtype),
                            device="cpu",
                        )
""",
)

replace(
    r"204992\torch\optim\adamax.py",
    """                        if group["capturable"]
                        else torch.tensor(step_val, dtype=_get_scalar_dtype())
""",
    """                        if group["capturable"]
                        else torch.tensor(
                            step_val,
                            dtype=_get_scalar_dtype(param_dtype=p.dtype),
                        )
""",
)
replace(
    r"204992\torch\optim\adamax.py",
    """                    if group["capturable"]
                    else torch.tensor(0.0, dtype=_get_scalar_dtype())
""",
    """                    if group["capturable"]
                    else torch.tensor(
                        0.0, dtype=_get_scalar_dtype(param_dtype=p.dtype)
                    )
""",
)

replace(
    r"204992\torch\optim\radam.py",
    """                        if group["capturable"]
                        else torch.tensor(step_val, dtype=_get_scalar_dtype())
""",
    """                        if group["capturable"]
                        else torch.tensor(
                            step_val,
                            dtype=_get_scalar_dtype(param_dtype=p.dtype),
                        )
""",
)
replace(
    r"204992\torch\optim\radam.py",
    """                        if group["capturable"]
                        else torch.tensor(0.0, dtype=_get_scalar_dtype())
""",
    """                        if group["capturable"]
                        else torch.tensor(
                            0.0, dtype=_get_scalar_dtype(param_dtype=p.dtype)
                        )
""",
)

replace(
    r"204992\torch\optim\nadam.py",
    """                            if group["capturable"]
                            else torch.tensor(step_val, dtype=_get_scalar_dtype())
""",
    """                            if group["capturable"]
                            else torch.tensor(
                                step_val,
                                dtype=_get_scalar_dtype(param_dtype=p.dtype),
                            )
""",
)
replace(
    r"204992\torch\optim\nadam.py",
    """                            if group["capturable"]
                            else torch.tensor(mu_prod_val, dtype=_get_scalar_dtype())
""",
    """                            if group["capturable"]
                            else torch.tensor(
                                mu_prod_val,
                                dtype=_get_scalar_dtype(param_dtype=p.dtype),
                            )
""",
)
replace(
    r"204992\torch\optim\nadam.py",
    """                        if group["capturable"]
                        else torch.tensor(0.0, dtype=_get_scalar_dtype())
""",
    """                        if group["capturable"]
                        else torch.tensor(
                            0.0, dtype=_get_scalar_dtype(param_dtype=p.dtype)
                        )
""",
)
replace(
    r"204992\torch\optim\nadam.py",
    """                        if group["capturable"]
                        else torch.tensor(1.0, dtype=_get_scalar_dtype())
""",
    """                        if group["capturable"]
                        else torch.tensor(
                            1.0, dtype=_get_scalar_dtype(param_dtype=p.dtype)
                        )
""",
)

replace(
    r"204992\torch\optim\adagrad.py",
    """                    if group["fused"]
                    else torch.tensor(0.0, dtype=_get_scalar_dtype())
""",
    """                    if group["fused"]
                    else torch.tensor(
                        0.0, dtype=_get_scalar_dtype(param_dtype=p.dtype)
                    )
""",
)
replace(
    r"204992\torch\optim\adagrad.py",
    """                        if group["fused"]
                        else torch.tensor(step_val, dtype=_get_scalar_dtype())
""",
    """                        if group["fused"]
                        else torch.tensor(
                            step_val,
                            dtype=_get_scalar_dtype(param_dtype=p.dtype),
                        )
""",
)
replace(
    r"204992\torch\optim\adagrad.py",
    """        if not step_is_tensor:
            for s in state_values:
                s["step"] = torch.tensor(
                    float(s["step"]), dtype=_get_scalar_dtype(is_fused=fused)
                )
""",
    """        if not step_is_tensor:
            for p, s in self.state.items():
                s["step"] = torch.tensor(
                    float(s["step"]),
                    dtype=_get_scalar_dtype(is_fused=fused, param_dtype=p.dtype),
                )
""",
)
replace(
    r"204992\torch\optim\adagrad.py",
    """                        if group["fused"]
                        else torch.tensor(0.0, dtype=_get_scalar_dtype())
""",
    """                        if group["fused"]
                        else torch.tensor(
                            0.0, dtype=_get_scalar_dtype(param_dtype=p.dtype)
                        )
""",
)

replace(
    r"204992\test\dynamo\test_optimizers.py",
    """    def test_capturable_optim_on_privateuse1(self):
""",
    """    def test_float64_params_compiled_step_matches_eager(self):
        # gh-204992: with float64 parameters the compiled step must evaluate
        # the bias-correction constants in float64, like eager does.
        grad_values = [0.5, -1.0, 0.125]

        def run(opt_cls, compiled):
            param = Parameter(torch.tensor([1.0], dtype=torch.float64))
            opt = opt_cls([param], lr=0.1)
            step = (
                torch.compile(lambda: opt.step(), backend="aot_eager")
                if compiled
                else opt.step
            )
            for grad in grad_values:
                param.grad = torch.tensor([grad], dtype=torch.float64)
                step()
            return param.detach()

        for opt_cls in (
            torch.optim.Adam,
            torch.optim.AdamW,
            torch.optim.NAdam,
            torch.optim.RAdam,
            torch.optim.Adamax,
            torch.optim.Adagrad,
        ):
            with self.subTest(opt=opt_cls.__name__):
                expected = run(opt_cls, compiled=False)
                actual = run(opt_cls, compiled=True)
                self.assertEqual(actual, expected, rtol=0, atol=0)

    def test_capturable_optim_on_privateuse1(self):
""",
)

print("all edits applied")
