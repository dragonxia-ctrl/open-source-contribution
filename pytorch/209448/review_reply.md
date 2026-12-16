# PyTorch #209448 · 为什么要在 `meta_utils.py` 里临时恢复变换栈

[审阅原文与回复入口](https://github.com/pytorch/pytorch/pull/209448#discussion_r4933030079) · [完整改动](https://github.com/pytorch/pytorch/pull/209448/files) · [核对版本 4c697b7](https://github.com/pytorch/pytorch/commit/4c697b77bfe37d66aec2f42c9d5ad23bfc36069c) · [原始问题 #122200](https://github.com/pytorch/pytorch/issues/122200)

guilhermeleobas 想听你用自己的话解释这个文件。理解下面的例子后，按自己的理解改写英文草稿，在原评论下点 **Reply**。草稿尚未发布。

## 先想两个张量

假设用户在 `torch.func.functionalize` 里调用编译过的函数。后端编译时会接触两个来源不同的张量。

- **后端刚创建的常量**。例如编译器调用 `torch.zeros(2)`。如果调用者的变换还在栈上，这个常量也会被包装。后端再对它运行自己的 `functionalize`，就可能触发内部断言。
- **调用者传进来的示例输入 `x`**。它进入后端前就带有包装。即使把变换栈清空，`x` 上的包装仍然存在。后端调用 `FakeTensorMode().from_tensor(x)` 时，需要保留这些包装的层级。

关键在于 [`describe_tensor` 读取 `current_level()` 的位置](https://github.com/pytorch/pytorch/blob/4c697b77bfe37d66aec2f42c9d5ad23bfc36069c/torch/_subclasses/meta_utils.py#L401-L418)。它描述这个 functional tensor 时会查询**当时活跃的栈**。如果只在后端入口清空栈，它可能找不到层级。如果后端已经启动了自己的变换，它还可能读到另一个变换的层级。

## 用嵌套测试走一遍

在 [`test_backend_fake_input_preserves_nested_levels`](https://github.com/pytorch/pytorch/blob/4c697b77bfe37d66aec2f42c9d5ad23bfc36069c/test/dynamo/test_higher_order_ops.py#L6512-L6531) 中，外层是 `vmap`，内层是 `functionalize`。下表按从外到内的顺序列出活跃的变换。

| 时刻 | 活跃的变换 | 原因 |
|---|---|---|
| 调用者传入 `x` | `vmap(1) → functionalize(2)` | `x` 的最外层包装属于第 2 层，解开一次后是第 1 层 |
| 进入后端 | 空 | 后端创建的张量不受调用者的变换影响 |
| 后端对 `y` 启动自己的变换 | `functionalize(1)` | 后端从空栈开始，可以复用编号 1 |
| 后端要描述原输入 `x` | `vmap(1) → functionalize(2)` | 暂存后端自己的栈，临时恢复属于 `x` 的栈 |
| 描述结束 | `functionalize(1)` | 后端继续处理自己的 `y` |

如果直接读取后端的栈，`x` 的第 2 层就可能被记成第 1 层。测试检查 fake 输入仍保留原来的两层，同时后端自己的计算也能正常完成。

## 两处改动如何配合

1. [Dynamo 调用后端](https://github.com/pytorch/pytorch/blob/4c697b77bfe37d66aec2f42c9d5ad23bfc36069c/torch/_dynamo/output_graph.py#L3595-L3601) 时，用 [`suspend_functorch_for_backend`](https://github.com/pytorch/pytorch/blob/4c697b77bfe37d66aec2f42c9d5ad23bfc36069c/torch/_subclasses/meta_utils.py#L139-L160) 暂时清空调用者的栈，并在当前线程里用弱引用按输入对象身份记录原栈。后端即便换了 `TracingContext`，仍能通过同一个 `x` 找到它的栈。弱引用不会为了这张表额外保活输入。
2. [`MetaConverter.__call__`](https://github.com/pytorch/pytorch/blob/4c697b77bfe37d66aec2f42c9d5ad23bfc36069c/torch/_subclasses/meta_utils.py#L2436-L2453) 只对表中命中的包装输入，在调用 `describe_tensor` 期间换栈。其余输入沿用原路径。两个[栈管理器](https://github.com/pytorch/pytorch/blob/4c697b77bfe37d66aec2f42c9d5ad23bfc36069c/torch/_functorch/pyfunctorch.py#L103-L129) 和 `finally` 负责离开各自作用域时恢复状态，包括发生异常时。

这次隔离只覆盖同步调用 `compiler_fn(gm, example_inputs)` 的时间段。返回的编译函数执行时，调用者的变换已经恢复。可以对照[另三个测试](https://github.com/pytorch/pytorch/blob/4c697b77bfe37d66aec2f42c9d5ad23bfc36069c/test/dynamo/test_higher_order_ops.py#L6431-L6510) 看新建 tracing context、后端自己的变换和异常退出这三种情况。

## 英文回复草稿

> Thanks @guilhermeleobas. The tricky part is that clearing the functorch stack changes how the backend creates new tensors, but it leaves the wrappers on the example inputs intact.
>
> For example, I want `torch.zeros(2)` in the backend to produce an ordinary tensor so the backend can run its own `functionalize`. But if it calls `FakeTensorMode().from_tensor(x)` on a functionalized input, `describe_tensor` reads `current_level()`. In the nested test, `x` belongs to level 2, while the backend's own `functionalize` is at level 1. Reading that stack would give the fake input the wrong level.
>
> That's why I save the caller's layers by input identity in thread-local storage. This still works if the backend creates a fresh `TracingContext`. For a matching input, I swap in its original stack just for `describe_tensor`, then restore the backend's stack. When the compiler returns or raises, the caller gets its original stack back.

## 回复前自检

- 为什么清空栈可以解决后端新建常量的问题，却会影响已经包装好的输入？
- 测试里的两个第 1 层各是谁创建的？为什么只看编号无法判断它们的来源？
- `describe_tensor` 返回时和 `compiler_fn` 返回时，分别应该恢复哪一份栈？
