# vLLM 待选 PR 清单

2026-12-15 09:20–09:30（北京时间） · dragonxia-ctrl · [vllm-project/vllm](https://github.com/vllm-project/vllm/issues)

**可直接开始的新 PR 共 0 项。本轮暂不开新 PR。** 目前没有核实到同时满足全部条件的 issue。优先跟进已有 [#72804](https://github.com/vllm-project/vllm/pull/72804)，新需求先关注 #42487。

## 待确认，均未入选

两条均开放、无人指派，已读全部评论，未发现认领、已提交修复或时间线 PR。两条都带有 `stale` 标签，缺少面向贡献者的明确开工邀请。

| 顺序 | Issue | 评论 | 判断与下一步 |
|---|---|---:|---|
| 1 | [#42487 按模式中断推理](https://github.com/vllm-project/vllm/issues/42487) | 2 | [成员回复](https://github.com/vllm-project/vllm/issues/42487#issuecomment-4619632185)仅给出现有[按 token 数控制推理的文档](https://github.com/vllm-project/vllm/blob/main/docs/features/reasoning_outputs.md#thinking-budget-control)。先确认是否接受按文本匹配结束推理，以及首版是否可限于固定字符串。获同意后重点验证跨 token 匹配、仅结束推理段和正常输出不受影响。 |
| 2 | [#46633 Qwen3.5 397B 在 B300 启动崩溃](https://github.com/vllm-project/vllm/issues/46633) | 3 | [项目成员给出临时办法](https://github.com/vllm-project/vllm/issues/46633#issuecomment-4792379950)，[另一位用户无法复现](https://github.com/vllm-project/vllm/issues/46633#issuecomment-5436895854)。缺少当前主分支的 B300 复现和明确邀请，暂缓。 |

以上两项还搜索过仓库 PR 的编号和相关关键词，未核实到直接对应修复。关键词检索不能排除未关联、未公开或刚刚提交的工作。

## 主要排除记录

前 11 项覆盖全部未指派的 [help wanted](https://github.com/vllm-project/vllm/issues?q=is%3Aissue+is%3Aopen+no%3Aassignee+label%3A%22help+wanted%22) 和 [good first issue](https://github.com/vllm-project/vllm/issues?q=is%3Aissue+is%3Aopen+no%3Aassignee+label%3A%22good+first+issue%22) 条目，后 6 项展示其他认领情况。按整条 issue 判断，跟踪帖里有人做子任务也排除。

| Issue | 主题 | 评论 | 排除证据 |
|---|---|---:|---|
| [#40544](https://github.com/vllm-project/vllm/issues/40544) | 融合 MoE 算子 | 8 | [明确表示想接手](https://github.com/vllm-project/vllm/issues/40544#issuecomment-4300402357) |
| [#40004](https://github.com/vllm-project/vllm/issues/40004) | 优先级抢占调度 | 27 | [主动认领，另有评论引用 PR #40087](https://github.com/vllm-project/vllm/issues/40004#issuecomment-4324988443)、[后续](https://github.com/vllm-project/vllm/issues/40004#issuecomment-4410985734) |
| [#39428](https://github.com/vllm-project/vllm/issues/39428) | 编译融合端到端测试 | 13 | [已有人主动接手](https://github.com/vllm-project/vllm/issues/39428#issuecomment-4219535904) |
| [#39030](https://github.com/vllm-project/vllm/issues/39030) | 部分 rank 加载慢 | 7 | [已表示要定位根因](https://github.com/vllm-project/vllm/issues/39030#issuecomment-5492312700) |
| [#38246](https://github.com/vllm-project/vllm/issues/38246) | FlashInfer 编译日志 | 12 | [明确说正在做](https://github.com/vllm-project/vllm/issues/38246#issuecomment-4136192799) |
| [#38175](https://github.com/vllm-project/vllm/issues/38175) | ViT 完整 CUDA Graph | 61 | [GLM-V 子任务有人认领，跟踪帖有多条 PR](https://github.com/vllm-project/vllm/issues/38175#issuecomment-4275329732) |
| [#33702](https://github.com/vllm-project/vllm/issues/33702) | NIXL 分离式服务路线图 | 9 | [评论已贴 PR #54483](https://github.com/vllm-project/vllm/issues/33702#issuecomment-5472936320) |
| [#28498](https://github.com/vllm-project/vllm/issues/28498) | RL 端口冲突 | 25 | [已明确表示会做](https://github.com/vllm-project/vllm/issues/28498#issuecomment-3524884229) |
| [#25750](https://github.com/vllm-project/vllm/issues/25750) | Whisper 功能跟踪 | 32 | [已有人开发离线音频分块](https://github.com/vllm-project/vllm/issues/25750#issuecomment-3958153035) |
| [#23957](https://github.com/vllm-project/vllm/issues/23957) | Phi4Flash 支持 | 12 | [已请求分配](https://github.com/vllm-project/vllm/issues/23957#issuecomment-5773114040) |
| [#16353](https://github.com/vllm-project/vllm/issues/16353) | 多模态 CI 基准 | 15 | [明确表达接手意愿](https://github.com/vllm-project/vllm/issues/16353#issuecomment-4194802968) |
| [#72282](https://github.com/vllm-project/vllm/issues/72282) | FlexAttention 测量 | 4 | [项目成员同意的是已认领者，后者已贴出结果](https://github.com/vllm-project/vllm/issues/72282#issuecomment-7485099464)、[后续](https://github.com/vllm-project/vllm/issues/72282#issuecomment-7485248219) |
| [#72398](https://github.com/vllm-project/vllm/issues/72398) | Muse Spark Open 批次一致性 | 2 | [已有三个修复分支，邀请面向分支作者](https://github.com/vllm-project/vllm/issues/72398#issuecomment-7502573473)、[后续](https://github.com/vllm-project/vllm/issues/72398#issuecomment-7553521976) |
| [#73929](https://github.com/vllm-project/vllm/issues/73929) | MLA DCP 工作区设备错误 | 2 | [已有贡献者写出修复，报告者随后同意其提 PR](https://github.com/vllm-project/vllm/issues/73929#issuecomment-7667955529)、[后续](https://github.com/vllm-project/vllm/issues/73929#issuecomment-7668070330) |
| [#73149](https://github.com/vllm-project/vllm/issues/73149) | 采样并列值处理 | 2 | [两位贡献者都已表达认领意愿](https://github.com/vllm-project/vllm/issues/73149#issuecomment-7570436311) |
| [#52053](https://github.com/vllm-project/vllm/issues/52053) | DSpark 置信度校准 | 2 | [已有贡献者明确想接手](https://github.com/vllm-project/vllm/issues/52053#issuecomment-5730326596) |
| [#74304](https://github.com/vllm-project/vllm/issues/74304) | 前缀缓存跳过缺块 | 1 | [复查时新增认领留言](https://github.com/vllm-project/vllm/issues/74304#issuecomment-7719908399) |

## 覆盖范围与判断标准

1. 按创建日期以 2026-09-15 为界分两段查询 [开放、未指派且没有直接关联 PR 的 issue](https://github.com/vllm-project/vllm/issues?q=is%3Aissue+is%3Aopen+no%3Aassignee+-linked%3Apr)，去重后 1,562 条。另查 11 条招募标签记录，其中 3 条已在主集合，补入 8 条。再核对新增 [#74441](https://github.com/vllm-project/vllm/issues/74441)，作者已有实现计划。合计 1,571 条，检索期间列表会变化。
2. 要求开放、未锁定、无 assignee，正文及评论中没有自荐、要求分配、在做、已有分支或提交修复的信号。把招募标签、项目成员或协作者明确邀请他人实现视作开工信号。仅认可方向、转发资料、机器人提醒、给指定认领者的同意均不算。
3. 主集合先读每条的前 40 条评论和前 40 条交叉引用及连接事件。1,033 条存在 PR 引用，按避免重复工作原则保守排除，引用可能只是上下文，未逐条认定为修复。其余 529 条的相关时间线均已读完，二次查询读全 1,498 条评论。按 GitHub 的 MEMBER、OWNER、COLLABORATOR 身份复查了其中 48 条有项目方留言的讨论，另检查项目方正文、招募标签和邀请措辞。筛选结合程序和人工判断，未将无评论视为获准。
4. [筛选明细](screening.csv)每行一条记录，含链接、结论、评论覆盖数和可用证据。[证据索引](evidence.json)保存重点讨论的原评论链接。scan.py 和 review.py 用于重新读取 GitHub 元数据，依次运行后只更新本地缓存，报告及人工判断为本次快照。

## 已有 PR 的决定

GitHub 当前显示 [#72800](https://github.com/vllm-project/vllm/pull/72800)、[#72802](https://github.com/vllm-project/vllm/pull/72802)、[#72803](https://github.com/vllm-project/vllm/pull/72803)、[#72804](https://github.com/vllm-project/vllm/pull/72804) 开放且均非草稿，最新提交的检查汇总均为 SUCCESS。[#72801](https://github.com/vllm-project/vllm/pull/72801) 已关闭且未合并。12 月 8 日的本地快照已过时，原文件保留。

优先跟进 [#72804 的 Slurm 讨论](https://github.com/vllm-project/vllm/pull/72804#discussion_r4902930712)。你已在 [回复](https://github.com/vllm-project/vllm/pull/72804#discussion_r4903724001) 中说明加入了 `srun --overlap`，做过语法和模拟双节点验证。原讨论已过时、尚未标记解决，真实集群验证仍缺。建议等待审阅者确认，有集群时补测服务端口能否正常启动。其余三个开放 PR 未看到未解决的审阅线程。

本次只读查询 GitHub，未认领、发评论、改分支或提交 PR。
