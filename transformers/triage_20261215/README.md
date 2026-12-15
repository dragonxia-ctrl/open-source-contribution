# Transformers 开源贡献候选清单

2026-12-15 09:55–10:00（北京时间） · dragonxia-ctrl · [huggingface/transformers](https://github.com/huggingface/transformers/issues)

**决定先做 [#29466 BASED](https://github.com/huggingface/transformers/issues/29466) 的 360M 权重验证。** 列出的 3 条都有面向贡献者的邀请，其中 SAM 3D 有先在 Hub 发布的要求，Grok-1 已有社区实现。建议目前只推进 BASED，先确认能复现原模型输出。此次完成选题，没有向上游留言、推送或发 PR。

## 候选按首次创建时间降序排列

| 创建时间（北京） | Issue | 评论 | 开工依据 | 优先级和限制 |
|---|---|---:|---|---|
| 2025-11-24 01:40 | [#42344 SAM 3D](https://github.com/huggingface/transformers/issues/42344) | 2 | [ArthurZucker 提供移植资料](https://github.com/huggingface/transformers/issues/42344#issuecomment-6297367970)，[qgallouedec 给出路线](https://github.com/huggingface/transformers/issues/42344#issuecomment-6994420127) | 第 2。先确认受限权重访问，再考虑 SAM 3D Body 的 Hub 版本。维护者建议先在 Hub 发布，原帖所问的微调仍缺官方路径。 |
| 2024-03-18 06:19 | [#29704 Grok-1](https://github.com/huggingface/transformers/issues/29704) | 4 | [ArthurZucker 邀请移植](https://github.com/huggingface/transformers/issues/29704#issuecomment-6297296375) | 第 3。[已有社区 Hub 实现](https://github.com/huggingface/transformers/issues/29704#issuecomment-2009459115)，未见作者认领 Transformers 上游移植。约 314B 参数的原始 JAX 权重需要较多验证资源，暂缓。 |
| 2024-03-06 02:26 | [#29466 BASED](https://github.com/huggingface/transformers/issues/29466) | 2 | [ArthurZucker 邀请移植并给出权重](https://github.com/huggingface/transformers/issues/29466#issuecomment-6297289543) | 第 1。[另一条留言](https://github.com/huggingface/transformers/issues/29466#issuecomment-2036108181)询问如何推动进度，没有表示要自行实现。可先用公开 360M 权重验证。 |

## 首个 PR 的范围

建议题目为 “Add native support for the BASED language model”。准备好后在 PR 正文使用 `Fixes #29466`。若只实现部分功能，则先说明实际覆盖范围。

1. 对照 [原项目](https://github.com/HazyResearch/based) 和 [360M 检查点](https://huggingface.co/hazyresearch/based-360m/tree/main) 核对配置、层顺序及权重名称。目录中有 config.json 和约 1.45 GB 的 pytorch_model.bin。先在独立环境验证原版模型可以对固定输入生成参考 logits，记录依赖、设备与误差。尚未下载权重或实跑。
2. 参照 [模块化模型指南](https://github.com/huggingface/transformers/blob/main/docs/source/en/modular_transformers.md) 设计配置、基础模型和因果语言模型。重点处理滑动窗口注意力与全局线性注意力的组合，以及分步生成时的状态更新。
3. 用小配置覆盖形状、掩码、缓存与不使用缓存时的结果一致性。另以真实检查点对照原版的前向结果和短序列生成。验证资源或参考输出不足时先解决这些问题，再提交。
4. 开 PR 前再查最新的评论和重复 PR。遵循[贡献指南](https://github.com/huggingface/transformers/blob/main/CONTRIBUTING.md)和[仓库工作约定](https://github.com/huggingface/transformers/blob/main/AGENTS.md)。项目不办理指派，符合条件时直接提交，避免索要指派或短期批量开 PR。重复低质量贡献有被封禁的风险。

## 检索与排除

按项目贡献指南的三个入口检索开放、无指派的 issue。筛选对象是符合这些入口的记录，未把普通问题或仅由他人获得 triaged 标签的条目纳入。

| 入口 | 结果 |
|---|---:|
| [contributions-welcome](https://github.com/huggingface/transformers/issues?q=is%3Aissue+is%3Aopen+no%3Aassignee+label%3Acontributions-welcome) | 7 |
| [New model](https://github.com/huggingface/transformers/issues?q=is%3Aissue+is%3Aopen+no%3Aassignee+label%3A%22New+model%22) | 75 |
| [dragonxia-ctrl 创建且已 triaged](https://github.com/huggingface/transformers/issues?q=is%3Aissue+is%3Aopen+no%3Aassignee+label%3Atriaged+author%3Adragonxia-ctrl) | 0 |

[#36205](https://github.com/huggingface/transformers/issues/36205) 同时有两个标签。去重共 81 条，读取 666 条评论并核对时间线。最终 3 条候选、3 条资料不足暂缓、75 条排除。未检索到 dragonxia-ctrl 在该仓库的开放 PR。

- 整条 issue 为判断单位。正文或讨论中出现明确认领、已有分支或 PR 均保守排除，包括早前认领和关闭的同题 PR。45 条有 PR 交叉引用或关联事件，交叉引用未必解决相同问题。4 条导出器跟踪帖已有子项认领，未拆分子项。其余 contributions-welcome 也都有参与记录。
- 仅提出问题、询问如何推动进度，或提供独立的 Hub 实现但未声称准备提交上游 PR，单独标注。3 条候选都带 New model 标签，且均有公开邀请。未发现直接对应 PR。关键词检索无法排除未公开、改名或刚提交的工作。
- 按编号和关键词组合反查 PR 标题与正文，包括 `hazyresearch/based`、`based-360m`、`BasedForCausalLM`、`sam-3d-objects`、`sam-3d-body`、`sam3d`、`xai-org/grok-1` 和 `grok1`。核对 [main 的模型注册表](https://github.com/huggingface/transformers/blob/main/src/transformers/models/auto/auto_mappings.py)，未见上述 3 个原生模型的对应条目。
- 资料不足的 [#26298](https://github.com/huggingface/transformers/issues/26298#issuecomment-6297503947)、[#21682](https://github.com/huggingface/transformers/issues/21682#issuecomment-6297485548)、[#18395](https://github.com/huggingface/transformers/issues/18395#issuecomment-6297467014) 均缺少可核实的公开检查点或足够的实现资料，没有列为可开工对象。

[候选 CSV](candidates.csv) · [完整筛选表](screening.csv) · [判定及证据](review.json) · [时间线与评论链接](timeline.json) · [只读查询脚本](scan.py)

脚本只更新 GitHub 时间线元数据。人工判定、CSV 和报告保留本次快照。所有时间均为北京时间。
