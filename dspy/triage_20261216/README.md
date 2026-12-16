# DSPy 可贡献议题筛选

2026-12-16 北京时间。优先联系 [#10674](https://github.com/stanfordnlp/dspy/issues/10674) 的维护者，询问能否接手 `dspy/utils/lazy_import.py` 的类型工作。若要求整个议题无人参与，可看 [#8661](https://github.com/stanfordnlp/dspy/issues/8661)，但它仍处在需求讨论阶段。

## #10674 只考虑 lazy_import.py

跟踪帖明确欢迎人工参与。已有 6 条评论，涉及 syncify、logging_utils、annotation、hasher、unbatchify、exceptions、magicattr 等文件。未发现有人认领 lazy_import.py，也未发现同范围的开放 PR。另核对了 [#11115](https://github.com/stanfordnlp/dspy/pull/11115) 的文件清单，包级懒加载改动未触及这个文件。整个跟踪帖已有多个 PR，贡献时应注明具体文件并避免关闭总议题。

核对 [main f1b0fb5](https://github.com/stanfordnlp/dspy/commit/f1b0fb5ce239916654423297555ea364bb83818e) 和项目指定的 ty 0.0.89。默认 `ty check` 通过，[当前检查范围](https://github.com/stanfordnlp/dspy/blob/f1b0fb5ce239916654423297555ea364bb83818e/pyproject.toml) 未包含该文件。单独检查得到以下 3 条诊断。

| 源码 | 现象 | 设计时要确认的点 |
|---|---|---|
| [第 67 行](https://github.com/stanfordnlp/dspy/blob/f1b0fb5ce239916654423297555ea364bb83818e/dspy/utils/lazy_import.py#L67) | frame_data 使用无类型参数的 dict | 用 TypedDict 表达文件名、行号、函数名和允许为空的源码上下文 |
| [第 72 行](https://github.com/stanfordnlp/dspy/blob/f1b0fb5ce239916654423297555ea364bb83818e/dspy/utils/lazy_import.py#L72) 与 [第 111 行](https://github.com/stanfordnlp/dspy/blob/f1b0fb5ce239916654423297555ea364bb83818e/dspy/utils/lazy_import.py#L111) | 两个代理的 __getattr__ 参数 attr 与基类 name 不一致 | 确认关键字调用兼容性，区分缺依赖时必然抛错与动态模块属性访问 |

如果维护者同意，范围包括加入 ty 的 include、在 tests/typing 中添加正反例、保持延迟加载和并发行为。原有 lazy_import 测试 19 项通过。这里识别的是静态检查缺口，未发现这 19 项测试中的运行故障。

## #8661 多个候选答案的相对评分

开放、未分配、零评论，未查到同题 PR。原帖在询问如何比较所有回答。[Refine.forward](https://github.com/stanfordnlp/dspy/blob/f1b0fb5ce239916654423297555ea364bb83818e/dspy/predict/refine.py#L135-L165) 按轮计算奖励，可提前停止，后续尝试还依赖反馈。[#9252](https://github.com/stanfordnlp/dspy/pull/9252) 讨论单次奖励的返回格式。建议先讨论是否需要一个收集候选后统一排序的独立示例。该帖始于 2025 年 8 月，未获维护者确认。现有 Refine 测试 7 项通过。

## 暂缓和排除

| 议题 | 理由 |
|---|---|
| [#9100](https://github.com/stanfordnlp/dspy/issues/9100) SGLang 启动参数 | 零评论，但已有关闭的 [#9310](https://github.com/stanfordnlp/dspy/pull/9310)。[本地探针](probe_9100.py) 拦截进程创建，传入 extra_args 后命令参数仍相同。未启动服务，未核实旧 PR 关闭原因 |
| [#11052](https://github.com/stanfordnlp/dspy/issues/11052) 空训练集 | 已有 [#11053](https://github.com/stanfordnlp/dspy/pull/11053)、[#11066](https://github.com/stanfordnlp/dspy/pull/11066)、[#11097](https://github.com/stanfordnlp/dspy/pull/11097) |
| [#11015](https://github.com/stanfordnlp/dspy/issues/11015) Aerospike | 作者在正文说明已着手实现 |
| [#10592](https://github.com/stanfordnlp/dspy/issues/10592) GEPA 文档 | 已有两人在评论中申请 |
| [#10484](https://github.com/stanfordnlp/dspy/issues/10484) 反思提示 | 作者在正文链接了 [#10483](https://github.com/stanfordnlp/dspy/pull/10483) |

## 复核

[筛选快照](issues.csv) 收录 [359 个开放未分配议题](https://github.com/stanfordnlp/dspy/issues?q=is%3Aissue+is%3Aopen+no%3Aassignee)。在 552 个开放 PR 的标题和正文中查找编号，165 个议题有提及。CSV 的 `open_pr_number_mentions` 仅表示文本匹配。对入选项另查了正文、评论、关联状态、同题关键词和历史 PR。未逐条人工审查全部议题，认领状态可能变化。

[贡献指南](https://github.com/stanfordnlp/dspy/blob/main/CONTRIBUTING.md#ai-generated-contributions) 要求本人理解并提交贡献，在 PR 描述中说明工具使用、任务来源和提示词。项目拒绝全自动提交。

以下命令从工作区根目录运行。第二条 ty 命令预期报告上述 3 条诊断。两组运行测试合计 26 项通过。

```bash
cd dspy/.work/source
export PYTHONPATH="$PWD:$PWD/../deps" DSPY_CACHEDIR="$PWD/../.dspy_cache"
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 TMPDIR="$PWD/../tmp"
export PATH="/devtools/anaconda3/envs/yunlong-env/bin:$PATH"
../deps/bin/ty check
../deps/bin/ty check dspy/utils/lazy_import.py
python -B -m pytest -q -p no:cacheprovider -p pytest_mock -p pytest_asyncio.plugin tests/utils/test_lazy_import.py tests/predict/test_refine.py
python -B ../../triage_20261216/probe_9100.py
```
