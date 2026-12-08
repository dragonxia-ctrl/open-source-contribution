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

