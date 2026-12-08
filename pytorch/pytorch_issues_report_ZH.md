# PyTorch 新手贡献 Issue 调研报告

**调研日期：** 2026-10-27  
**目标仓库：** [pytorch/pytorch](https://github.com/pytorch/pytorch)  
**调研目标：** 找出当前无人认领、无 PR、且适合新手参与并成为 contributor 的 issue  
**数据来源：** GitHub Search API、issue 页面、issue timeline、当前 main 分支源码核查

## 一、结论摘要

本次调研的核心结论是：**严格符合「good first issue + 无 assignee + 无 open PR」的 issue 只有 6 个，但逐个核查后基本都不能做。** PyTorch 的 `good first issue` 标签池已经严重过期，很多 issue 实际上早已修复，只是没有关闭；另一些则已经有 open PR 或多人认领。

更有效的入口是 `module: bootcamp`、`actionable` 和 `module: docs` 这三个标签池。经过逐条核查，当前真正可做的机会主要集中在以下三类：

1. **测试类：** #63917，为 DDP 的 `broadcast_buffers=True` 补正确性测试。纯测试 PR，是最容易 merge 的类型。
2. **文档类：** #103847，为缺少类型说明的 API 补文档；#198657，为新的 device module 写 API 契约。文档 PR 不需要完整编译 PyTorch，适合第一次贡献。
3. **纯 Python 代码类：** #79452，把 Zero optimizer 的自定义 object broadcast 替换为 c10d 的 `broadcast_object_list`。原 blocker 已被新 API 解决，不需要编译 C++。

同时，报告列出了 10 个「看起来符合条件、但已在 main 修复」的 issue，以及 8 个「已有 open PR 或多人认领」的 issue，供避坑使用。

## 二、筛选方法

### 2.1 严格查询

主查询语句为：

`is:issue is:open label:"good first issue" no:assignee -linked:pr`

该查询对应 GitHub 链接：

[严格筛选：good first issue + 无 assignee + 无 linked PR](https://github.com/pytorch/pytorch/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22+no%3Aassignee+-linked%3Apr)

### 2.2 补充查询

由于严格查询的结果过少且大多失效，增加了三个补充池：

- `module: bootcamp`：PyTorch 用于新人 ramp-up 的标签池。
- `actionable`：maintainer 认为可以行动、PR 可以被直接关联的 issue。
- `module: docs`：文档类 issue，通常不需要编译 PyTorch。

对应链接：

- [module: bootcamp + 无 assignee + 无 PR](https://github.com/pytorch/pytorch/issues?q=is%3Aissue+is%3Aopen+label%3A%22module%3A+bootcamp%22+no%3Aassignee+-linked%3Apr)
- [actionable + module: docs + 无 assignee + 无 PR](https://github.com/pytorch/pytorch/issues?q=is%3Aissue+is%3Aopen+label%3Aactionable+label%3A%22module%3A+docs%22+no%3Aassignee+-linked%3Apr)
- [全部 actionable + 无 assignee + 无 PR](https://github.com/pytorch/pytorch/issues?q=is%3Aissue+is%3Aopen+label%3Aactionable+no%3Aassignee+-linked%3Apr)

### 2.3 人工核查

对每个候选 issue，额外核查了以下信息：

- 是否有 assignee。
- 是否有 open PR。
- timeline 中是否有 cross-referenced PR，包括已关闭但未合并的 PR。
- 评论中是否有人明确表示「我来做」。
- 当前 main 分支的源码或文档是否已经修复了该问题。
- 相关测试文件是否已经覆盖。

### 2.4 局限性

GitHub 的 `-linked:pr` 只能排除通过 `Fixes`、`Closes` 等关键字关联的 PR，无法排除仅在正文中提到 issue 的 PR。因此本报告额外检查了 timeline 和评论。GitHub 状态会随时间变化，动手前应重新确认。

## 三、严格筛选命中的 6 个 issue

| Issue | 标题 | 核查结果 | 建议 |
|---|---|---|---|
| [#158968](https://github.com/pytorch/pytorch/issues/158968) | foreach_map enhancements | 19 条评论，2026-10-25 仍在更新；带 `internal ramp-up task` 标签，是内部新人练手任务 | 不适合外部新手 |
| [#89197](https://github.com/pytorch/pytorch/issues/89197) | gloo BoolTensor 报错 | 功能已由 #105354 修复，目前只缺部分测试；已有 3 人表示想做，无明确 owner | 容易撞车，不建议 |
| [#84593](https://github.com/pytorch/pytorch/issues/84593) | Uneven/dynamic collectives | 大型 API 与设计类 feature，涉及动态 shape 和多后端语义 | 不适合新手 |
| [#74602](https://github.com/pytorch/pytorch/issues/74602) | scatter_object_list rank 问题 | 当前 main 已改用 `group.rank()` 和 `group_src`，问题已修复 | 不要做，可建议关闭 issue |
| [#10756](https://github.com/pytorch/pytorch/issues/10756) | expanded tensor 写入行为 | 已加入 `UserWarning`，问题基本解决 | 不要做 |
| [#6662](https://github.com/pytorch/pytorch/issues/6662) | 文档示例输出自动生成 | 文档基础设施大工程，涉及构建与 CI | 不适合 |

## 四、当前真正可做的 issue

以下 issue 在 2026-10-27 核查时均满足：无 assignee、无 open PR、评论中无明确认领。按推荐优先级排列。

### 4.1 #63917 补 DDP broadcast_buffers 测试（最推荐）

- **Issue：** [#63917 Add tests for DDP broadcast_buffers=True](https://github.com/pytorch/pytorch/issues/63917)
- **类型：** Python 测试
- **难度：** 中等偏低
- **状态：** 无 assignee、无 PR、无人明确认领；标签 `module: bootcamp`、`high priority`
- **为什么适合：** 纯测试 PR，不改变产品行为，是最容易 merge 的类型。当前 `test/distributed/test_c10d_gloo.py` 中只看到 `broadcast_buffers=False` 的用法，`test/distributed/test_c10d_nccl.py` 中没有相关测试。
- **起步文件：** `test/distributed/test_c10d_gloo.py`、`test/distributed/test_c10d_nccl.py`
- **测试思路：** 构造一个带 registered buffer 的 `nn.Module`，在不同 rank 上给 buffer 设置不同初值，用 DDP 包一层并开启 `broadcast_buffers=True`，执行一次 forward/backward 后检查各 rank 的 buffer 是否同步。
- **注意事项：** 需要多进程 gloo；Windows 上建议使用 WSL2。提交前先在该 issue 下留言，让 maintainer 确认测试范围。

### 4.2 #103847 补参数类型文档（最容易 merge）

- **Issue：** [#103847 Some parameters are missing type descriptions](https://github.com/pytorch/pytorch/issues/103847)
- **类型：** 纯文档
- **难度：** 低，但条目较多
- **状态：** 无 assignee、无 PR；带 `actionable` 标签，意味着 PR 可以直接关联，不会被 PR 机器人自动关闭
- **为什么适合：** issue 中列出了约 60 个 API，已有 1/N、2/N 和 LP pooling 三个分片 PR 合并（#137956、#138152、#199695），说明 maintainer 接受这种分片方式。
- **做法：** 只挑一个尚未被覆盖的 API，在对应 docstring 中补充参数类型、默认值和取值范围。不要一次修改全部 60 个。
- **起步文件：** 对应 API 的 docstring，通常位于 `torch/_torch_docs.py` 或 `torch/nn/` 下。
- **注意事项：** 先在 issue 中说明准备处理哪一个 API，避免和已有分片 PR 冲突。

### 4.3 #198657 为新 device module 写 API 契约（零竞争）

- **Issue：** [#198657 document the APIs a new device module needs to support](https://github.com/pytorch/pytorch/issues/198657)
- **类型：** 文档
- **难度：** 中等
- **状态：** 0 条评论、无 PR、无 assignee，完全没人碰
- **内容：** 为第三方 device module（例如 `torch.tpu`）写清楚需要实现哪些类、函数和变量，以及它们的命名、类型和行为语义。
- **适合人群：** 了解 PrivateUse1、accelerator 后端或设备扩展机制的人。
- **注意事项：** 这不是 typo 级任务，范围较大。建议先在 issue 中贴出一个目录大纲，让 maintainer 确认范围后再写。

### 4.4 #79452 Zero optimizer 改用 broadcast_object_list（纯 Python 首选）

- **Issue：** [#79452 Use c10d broadcast_object in Zero](https://github.com/pytorch/pytorch/issues/79452)
- **类型：** Python 重构
- **难度：** 中等
- **状态：** 无 open PR；2022 年有人尝试过，但 PR 已关闭且未合并，之后无人接手
- **为什么现在可以做：** 以前的 blocker 是 `broadcast_object_list` 没有 device 参数；当前 main 已经支持 `device=`，原问题已解。
- **做法：** 在 `torch/distributed/optim/zero_redundancy_optimizer.py` 中，把 `_broadcast_object` 包装成 list 后调用 `dist.broadcast_object_list(..., device=self._default_device)`，再取出第一个元素返回。
- **测试：** `test/distributed/optim/test_zero_redundancy_optimizer.py`
- **注意事项：** 这是纯 Python 改动，不需要编译 C++，适合作为第二个 PR。提交前先确认 `broadcast_object_list` 的 device 语义与现有 `_broadcast_object` 一致。

### 4.5 #62790 删除冗余 c10d 常量（小型 C++ 清理）

- **Issue：** [#62790 Remove c10d::kDefaultFirstBucketBytes](https://github.com/pytorch/pytorch/issues/62790)
- **类型：** C++ 清理
- **难度：** 低，但需要源码编译
- **状态：** 0 条评论、无 PR、无 assignee；带 `module: bootcamp`
- **核查：** `torch/csrc/distributed/c10d/reducer.hpp` 中仍有 `kDefaultFirstBucketBytes`，`torch/csrc/distributed/c10d/init.cpp` 中仍有 pybind 绑定。
- **做法：** 把常量定义移到 Python 侧，删除 C++ 常量和绑定，并确认 `dist._DEFAULT_FIRST_BUCKET_BYTES` 的使用不受影响。
- **注意事项：** 需要完整编译 PyTorch；Windows 上非常痛苦，建议使用 WSL2 或 Linux。

### 4.6 #92141 改进 linalg.eigh 大矩阵报错（maintainer 明确接受）

- **Issue：** [#92141 Improve the error message in linalg.eigh when using large matrices](https://github.com/pytorch/pytorch/issues/92141)
- **类型：** C++ 与 LAPACK
- **难度：** 中高
- **状态：** 无 open PR；旧 PR #174561 已被 stale bot 关闭且未合并；2026-10-21 有人刚表达兴趣，需要先协调
- **为什么值得：** maintainer lezcano 明确回复过「We would accept a fix following …」，说明修复方向已被接受。
- **内容：** 大矩阵（例如 53000×53000）触发 MKL/LAPACK workspace 限制时，给出可理解的错误信息，而不是 `INTERNAL ASSERT FAILED`。
- **起步文件：** `aten/src/ATen/native/BatchLinearAlgebra.cpp`
- **注意事项：** 需要 LAPACK/MKL 和源码编译；应先在该 issue 下确认是否还有人正在做。

### 4.7 #41081 SyncBatchNorm 反向转换（备选 feature）

- **Issue：** [#41081 Add a function to convert SyncBatchNorm layers back to BatchNorm Layers](https://github.com/pytorch/pytorch/issues/41081)
- **类型：** 纯 Python feature
- **难度：** 中等
- **状态：** 无 assignee、无 PR；2020 年有人口头说想做，但没有实际工作
- **内容：** 实现 `SyncBatchNorm.convert_sync_batchnorm` 的逆操作，把 `SyncBatchNorm` 层还原为普通 `BatchNorm1d/2d/3d`。
- **难点：** 原始 BatchNorm 的维度类型已经丢失，需要设计如何恢复；同时要复制权重、偏置、running statistics、训练状态等。
- **注意事项：** 这是 feature request，动手前必须让 maintainer 确认 API 设计和命名。

### 4.8 #64060 合并 NCCL 版本解析（进阶）

- **Issue：** [#64060 Consolidating NCCL version parsing functions](https://github.com/pytorch/pytorch/issues/64060)
- **类型：** C++ 重构
- **难度：** 中
- **状态：** 无 PR、无 assignee；maintainer 讨论过方案并认为可行
- **内容：** `torch/csrc/cuda/nccl.cpp` 目前使用 `NCCL_MAJOR/MINOR/PATCH` 宏，`NCCLUtils.cpp` 使用 `ncclGetVersion()`，需要合并成一套。
- **注意事项：** 需要 Linux 和 NCCL 编译环境，不适合 Windows。

### 4.9 #191005 权重分布可视化文档（需先协调）

- **Issue：** [#191005 Add weight distribution visualization examples to initialization documentation](https://github.com/pytorch/pytorch/issues/191005)
- **类型：** 文档与示例
- **难度：** 中等偏低
- **状态：** 无 PR、无 assignee；已有 2 人在评论中询问范围，但 maintainer 尚未回复
- **内容：** 为 `torch.nn.init` 添加示例，用 matplotlib 展示初始化后的权重分布，例如 `uniform_` 与 `normal_` 的直方图对比。
- **注意事项：** 有两个人已经表达兴趣，动手前应先留言协调，避免重复工作；同时需要 maintainer 确认是改 docstring 还是改 `docs/source/nn.init.md`。

## 五、避坑清单：看起来符合但不要碰

### 5.1 已在 main 修复，只是 issue 没关

| Issue | 标题 | 核查证据 |
|---|---|---|
| [#74602](https://github.com/pytorch/pytorch/issues/74602) | scatter_object_list rank 问题 | 当前 main 已使用 `group.rank()` 和 `group_src` |
| [#10756](https://github.com/pytorch/pytorch/issues/10756) | expanded tensor 写入行为 | 已加入 `UserWarning` |
| [#89197](https://github.com/pytorch/pytorch/issues/89197) | gloo BoolTensor 报错 | #105354 已把 `Bool` 加入 `GENERATE_ALL_TYPES` |
| [#20704](https://github.com/pytorch/pytorch/issues/20704) | 删除 `type_checks.h` 中的 `unpack()` | 该文件已在 #25506 中删除 |
| [#137484](https://github.com/pytorch/pytorch/issues/137484) | linalg.vector_norm 报错信息 | 已改为清晰的 `Expected a non-complex scalar` |
| [#76338](https://github.com/pytorch/pytorch/issues/76338) | bucketize 文档左右边界描述 | 当前文档已写 `left boundary is open` |
| [#61835](https://github.com/pytorch/pytorch/issues/61835) | broadcasting 文档与实现不一致 | 当前 `broadcasting.md` 已删除错误规则 |
| [#58139](https://github.com/pytorch/pytorch/issues/58139) | torch.unique 函数签名文档 | 评论称已由 #66132 修复 |
| [#62917](https://github.com/pytorch/pytorch/issues/62917) | torch.fx 使用 `linecache.lazycache` | 当前代码已使用 `linecache.lazycache` |
| [#105778](https://github.com/pytorch/pytorch/issues/105778) | backends 文档缺少 CPU 后端 | 当前 `backends.md` 已包含 `torch.backends.cpu` |

### 5.2 已有 open PR 或多人认领

| Issue | 标题 | 当前状态 |
|---|---|---|
| [#74809](https://github.com/pytorch/pytorch/issues/74809) | gather 对 permuted NumPy 数组返回错误结果 | PR #201316 已开 |
| [#85234](https://github.com/pytorch/pytorch/issues/85234) | all_gather 在 numel 为 0 时 SIGFPE | PR #198456 已开 |
| [#153149](https://github.com/pytorch/pytorch/issues/153149) | avg_pool2d 的 kernel_size 文档不一致 | PR #191857 已开 |
| [#131273](https://github.com/pytorch/pytorch/issues/131273) | cummin 对空 tensor 的 dim 越界处理 | PR #183716 已开 |
| [#108744](https://github.com/pytorch/pytorch/issues/108744) | DTensor 测试迁移到 MultithreadTestCase | PR #198266 已开 |
| [#201308](https://github.com/pytorch/pytorch/issues/201308) | EMA 接受 NaN decay | PR #201309 已开 |
| [#194584](https://github.com/pytorch/pytorch/issues/194584) | torch.load 的 MPS 报错信息 | PR #194331 已开 |
| [#191005](https://github.com/pytorch/pytorch/issues/191005) | 权重分布可视化文档 | 已有 2 人询问范围，建议先协调 |

### 5.3 大型设计或基础设施任务

| Issue | 标题 | 原因 |
|---|---|---|
| [#158968](https://github.com/pytorch/pytorch/issues/158968) | foreach_map enhancements | 内部 ramp-up 任务，涉及 Inductor 与 Dynamo |
| [#84593](https://github.com/pytorch/pytorch/issues/84593) | Uneven/dynamic collectives | 大型 API 设计 |
| [#6662](https://github.com/pytorch/pytorch/issues/6662) | 文档示例输出自动生成 | 文档基础设施工程 |
| [#97469](https://github.com/pytorch/pytorch/issues/97469) | 改进 collectives fingerprinting | 涉及 CPython GC 与 c10d 构建目标，实际难度高于标签 |
| [#189832](https://github.com/pytorch/pytorch/issues/189832) | 删除 FlopCounterMode 文档 | 文档内容存在争议，maintainer 尚未认可具体错误 |

## 六、PyTorch 贡献流程建议

1. **阅读贡献指南并签署 CLA。** 先阅读 [CONTRIBUTING.md](https://github.com/pytorch/pytorch/blob/main/CONTRIBUTING.md)，并在 [cla.pytorch.org](https://cla.pytorch.org/) 签署 Contributor License Agreement。
2. **先在 issue 下留言，不要直接写代码。** 给出 2 到 3 行计划，例如：准备改哪个文件、加什么测试、如何验证。请求 maintainer 确认范围或 assign。
3. **等待 maintainer 回复。** PyTorch 的 PR 模板明确要求：PR 必须关联带 `actionable` 标签的 issue，或者事先获得 maintainer 同意；否则会被机器人自动关闭。
4. **保持 PR 小而聚焦。** 一个 issue 对应一个 PR，避免顺手重构无关代码。
5. **提交前运行相关测试和 lint。** 例如 `python test/distributed/optim/test_zero_redundancy_optimizer.py -k ...`，并使用 `lintrunner` 或 `ruff` 检查代码风格。
6. **PR 标题使用 `[module] ...` 格式。** 正文写 `Fixes #NNNN`，并附上「测试计划」和实际运行过的命令。
7. **积极回复 review。** PyTorch maintainer 通常很忙，PR 可能需要多轮修改；保持 diff 小、回复具体，能显著提高 merge 概率。
8. **Windows 注意事项。** 文档和纯 Python 改动不需要完整编译；C++ 改动需要源码构建，建议使用 WSL2 或 Linux。文档 PR 可以先不构建整站文档，但应至少跑相关 doctest 和 lint。

## 七、推荐顺序与投入估计

| 优先级 | Issue | 类型 | 预计投入 | 适合人群 |
|---|---|---|---|---|
| 1 | [#103847](https://github.com/pytorch/pytorch/issues/103847) | 文档 | 半天到 1 天 | 第一次贡献、想快速拿到 merged PR |
| 2 | [#63917](https://github.com/pytorch/pytorch/issues/63917) | Python 测试 | 2 到 4 天 | 想学 DDP、愿意写多进程测试 |
| 3 | [#79452](https://github.com/pytorch/pytorch/issues/79452) | Python 重构 | 3 到 5 天 | 有分布式基础、不想编译 C++ |
| 4 | [#198657](https://github.com/pytorch/pytorch/issues/198657) | 文档 | 3 到 7 天 | 了解 PrivateUse1 或设备后端 |
| 5 | [#62790](https://github.com/pytorch/pytorch/issues/62790) | C++ 清理 | 1 到 2 天，另加编译时间 | 能搭好 PyTorch 源码构建环境 |
| 6 | [#92141](https://github.com/pytorch/pytorch/issues/92141) | C++ 与 LAPACK | 1 到 2 周 | 熟悉 LAPACK、愿意处理大矩阵 |
| 7 | [#41081](https://github.com/pytorch/pytorch/issues/41081) | Python feature | 1 周左右 | 想做 API 设计、愿意先讨论方案 |
| 8 | [#64060](https://github.com/pytorch/pytorch/issues/64060) | C++ 重构 | 1 周左右 | 有 Linux 和 NCCL 环境 |
| 9 | [#191005](https://github.com/pytorch/pytorch/issues/191005) | 文档 | 2 到 3 天 | 会 matplotlib、愿意先协调范围 |

## 八、搜索入口汇总

| 目的 | 查询链接 |
|---|---|
| 严格筛选 good first issue | [打开](https://github.com/pytorch/pytorch/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22+no%3Aassignee+-linked%3Apr) |
| module: bootcamp 新人池 | [打开](https://github.com/pytorch/pytorch/issues?q=is%3Aissue+is%3Aopen+label%3A%22module%3A+bootcamp%22+no%3Aassignee+-linked%3Apr) |
| actionable + 文档 | [打开](https://github.com/pytorch/pytorch/issues?q=is%3Aissue+is%3Aopen+label%3Aactionable+label%3A%22module%3A+docs%22+no%3Aassignee+-linked%3Apr) |
| 全部 actionable | [打开](https://github.com/pytorch/pytorch/issues?q=is%3Aissue+is%3Aopen+label%3Aactionable+no%3Aassignee+-linked%3Apr) |

## 九、备注

- 本报告中的「无人认领」是根据 assignee、open PR 和评论内容推断的，并不等同于 GitHub 上存在正式的认领记录。
- `-linked:pr` 只能排除通过关键字关联的 PR，不能排除仅在正文中提到 issue 的 PR；本报告已额外检查 timeline。
- 所有 issue 状态在 2026-10-27 核查；GitHub 状态会变化，动手前请重新打开 issue 确认。
- 报告中的「已修复」判断基于当前 main 分支源码或文档，不保证最新 nightly wheel 与 main 完全一致。
