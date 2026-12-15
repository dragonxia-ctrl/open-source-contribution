# 仅缺明确开工邀请的 vLLM 候选

2026-12-15 09:32–09:35（北京时间）复查上次时间线未发现关联 PR 的 529 条记录，共读到 1,499 条评论，保守筛出 69 条。按 GitHub createdAt 首次创建时间降序，未使用最近更新或重新打开时间。

入表时为开放、未锁定、无指派，未发现明确认领、已提交对应 PR、关联 PR 或项目方明确开工邀请。建议、复现和本地验证本身不视为认领。仅按这些协作条件筛选，未验证每个故障是否仍可复现。排除了归属不清、有在做迹象或缺乏具体内容的条目。未遍历所有无关联的 PR，不能排除遗漏。

评论数含机器人。stale 表示 GitHub 有该标签。上轮重点列出的两项为 [#46633](https://github.com/vllm-project/vllm/issues/46633) 和 [#42487](https://github.com/vllm-project/vllm/issues/42487)。

|序号|创建时间（北京）|Issue|主题|评论|说明|
|---:|---|---|---|---:|---|
|1|2026-12-15 08:38:41|[#74431](https://github.com/vllm-project/vllm/issues/74431)|Inkling 的 _q_kernel 指针偏移溢出|2|已有本地验证，未见认领|
|2|2026-12-15 08:26:19|[#74426](https://github.com/vllm-project/vllm/issues/74426)|MiniMax-M3 的 _swiglu_oai_kernel 指针偏移溢出|1|—|
|3|2026-12-15 07:00:14|[#74401](https://github.com/vllm-project/vllm/issues/74401)|FlyDSL 两个 _reduce_partitions 内核指针偏移溢出|0|—|
|4|2026-12-15 06:10:32|[#74395](https://github.com/vllm-project/vllm/issues/74395)|MHC 的 _rmsnorm_nw_kernel 行偏移溢出|1|—|
|5|2026-12-15 04:47:38|[#74381](https://github.com/vllm-project/vllm/issues/74381)|Qwen4 在 Ampere 上使用未校准 FP8 KV 时长任务质量下降|0|—|
|6|2026-12-15 01:17:32|[#74337](https://github.com/vllm-project/vllm/issues/74337)|FLA 默认 L2Norm 内核偏移溢出|0|—|
|7|2026-12-15 00:24:19|[#74323](https://github.com/vllm-project/vllm/issues/74323)|Triton merge_attn_states 内核 token 偏移溢出|1|—|
|8|2026-12-14 16:46:19|[#74215](https://github.com/vllm-project/vllm/issues/74215)|gptq_shuffle 的 bit 为零时进程崩溃|0|—|
|9|2026-12-13 02:31:12|[#73898](https://github.com/vllm-project/vllm/issues/73898)|CUDA MPS 共享 GPU 时两个服务同时卡住|1|—|
|10|2026-12-11 15:56:05|[#73586](https://github.com/vllm-project/vllm/issues/73586)|持续请求下 GPU 显存单调增长|1|—|
|11|2026-12-11 10:45:24|[#73523](https://github.com/vllm-project/vllm/issues/73523)|升级 FastAPI、setuptools 和 NumPy|0|—|
|12|2026-12-09 10:03:37|[#72961](https://github.com/vllm-project/vllm/issues/72961)|混合 GDN/Mamba 模型的后续请求无法复用状态|0|—|
|13|2026-12-07 09:32:28|[#72303](https://github.com/vllm-project/vllm/issues/72303)|进程间通信安全问题报告|0|—|
|14|2026-12-05 00:22:45|[#71905](https://github.com/vllm-project/vllm/issues/71905)|ROCm gfx1151 预编译包获取失败|1|—|
|15|2026-12-03 21:57:17|[#71610](https://github.com/vllm-project/vllm/issues/71610)|Qwen3.5 的下一 token 概率受分块预填充影响|0|—|
|16|2026-12-01 09:42:07|[#70943](https://github.com/vllm-project/vllm/issues/70943)|DeepSeek V4 W8A8 在 1P1D 多模态请求下卡死|0|—|
|17|2026-11-30 17:04:48|[#70767](https://github.com/vllm-project/vllm/issues/70767)|DeepSeek V4.1 Flash 单步概率分布异常|0|—|
|18|2026-11-25 21:00:40|[#69902](https://github.com/vllm-project/vllm/issues/69902)|CPU 版本内存占用持续上升|1|评论请求补充复现信息|
|19|2026-11-23 04:18:40|[#69281](https://github.com/vllm-project/vllm/issues/69281)|在 Ampere 上支持 Inkling 2 Mini 的 Marlin 权重路径|0|—|
|20|2026-11-20 21:38:53|[#68964](https://github.com/vllm-project/vllm/issues/68964)|GDN 解码在 CUDA 驱动调用中卡住|0|—|
|21|2026-11-19 21:04:09|[#68695](https://github.com/vllm-project/vllm/issues/68695)|GB10 上 DFlash 或 LiLiCorr 捕获 CUDA Graph 时崩溃|1|—|
|22|2026-11-16 20:02:59|[#67929](https://github.com/vllm-project/vllm/issues/67929)|扩展专家并行负载均衡机制|0|—|
|23|2026-11-09 16:44:58|[#66515](https://github.com/vllm-project/vllm/issues/66515)|GQA 解码静默回退导致性能下降|1|已有独立基准测试|
|24|2026-11-09 04:57:05|[#66423](https://github.com/vllm-project/vllm/issues/66423)|SM120 上 NVFP4 配合推理解析器初始化崩溃|2|有用户未复现|
|25|2026-11-05 11:02:13|[#65793](https://github.com/vllm-project/vllm/issues/65793)|DeepSeek V4.1 Flash 多节点部分 DP 进程输出异常|0|—|
|26|2026-10-30 17:31:24|[#64713](https://github.com/vllm-project/vllm/issues/64713)|为 RTX PRO 6000 编写 DeepSeek V4 Flash Vision Exp 部署指南|0|—|
|27|2026-10-29 21:51:28|[#64523](https://github.com/vllm-project/vllm/issues/64523)|为 ROCm 10 镜像增加版本标签|2|—|
|28|2026-10-28 10:53:49|[#64192](https://github.com/vllm-project/vllm/issues/64192)|为 RTX PRO 6000 编写 DeepSeek V4.1 Flash 部署指南|0|—|
|29|2026-10-27 16:49:03|[#64005](https://github.com/vllm-project/vllm/issues/64005)|MRV2 下 Qwen3-32B 双卡仅输出 token 0|1|有用户未复现|
|30|2026-10-26 11:26:34|[#63646](https://github.com/vllm-project/vllm/issues/63646)|Qwen3.6-27B 单次 API 请求推理失败|0|—|
|31|2026-10-23 14:01:00|[#63276](https://github.com/vllm-project/vllm/issues/63276)|DeepSeek V4.1 Flash1017 数字输出错误|3|—|
|32|2026-10-10 02:44:41|[#60905](https://github.com/vllm-project/vllm/issues/60905)|DeepSeek V4 Pro 超长提示下回答错误|1|—|
|33|2026-10-09 12:06:22|[#60771](https://github.com/vllm-project/vllm/issues/60771)|DeepSeek V4 Flash 0731 重复输出及乱码|2|—|
|34|2026-10-08 13:34:09|[#60551](https://github.com/vllm-project/vllm/issues/60551)|GLM-5.3 配合外部推测解码和 NVFP4 KV 时崩溃|0|—|
|35|2026-10-01 15:13:54|[#59560](https://github.com/vllm-project/vllm/issues/59560)|优化 gfx942 上 Gemma4 的 FP8 MLP 预填充|1|—|
|36|2026-09-23 14:47:54|[#58290](https://github.com/vllm-project/vllm/issues/58290)|多节点 H200 启动时卡在 NCCL 初始化|0|—|
|37|2026-09-19 02:40:05|[#57608](https://github.com/vllm-project/vllm/issues/57608)|推测解码草稿与验证间增加主机端钩子|0|—|
|38|2026-09-16 06:48:47|[#57087](https://github.com/vllm-project/vllm/issues/57087)|GLM-5.3 并发批处理破坏非 ASCII 输出|0|—|
|39|2026-09-15 23:35:51|[#57031](https://github.com/vllm-project/vllm/issues/57031)|ROCm 上 MRV2 百万上下文模型预热后卡死|1|—|
|40|2026-09-09 13:03:56|[#56009](https://github.com/vllm-project/vllm/issues/56009)|不同请求和响应疑似错配|0|—|
|41|2026-09-07 10:08:26|[#55625](https://github.com/vllm-project/vllm/issues/55625)|GLM-5.3 NVFP4 使用 DFlash 时输出异常|0|—|
|42|2026-09-02 19:35:54|[#54947](https://github.com/vllm-project/vllm/issues/54947)|请求结束后仍继续生成 token|2|—|
|43|2026-09-01 16:16:45|[#54732](https://github.com/vllm-project/vllm/issues/54732)|ROCm AITER topK 元数据缓冲区忽略 pcp_size|2|stale|
|44|2026-09-01 09:51:06|[#54664](https://github.com/vllm-project/vllm/issues/54664)|DeepSeek V4 Flash 流式响应的 usage 设置|1|评论建议尝试新版|
|45|2026-08-28 20:33:14|[#54207](https://github.com/vllm-project/vllm/issues/54207)|为可复用多模态和推理状态增加显式缓存 ID|0|—|
|46|2026-08-27 22:16:26|[#54060](https://github.com/vllm-project/vllm/issues/54060)|Qwen3 Omni 输入 token 数翻倍|1|—|
|47|2026-08-26 20:31:04|[#53890](https://github.com/vllm-project/vllm/issues/53890)|Jetson AGX Orin 上构建 0.28.0 失败|1|stale|
|48|2026-08-22 02:20:33|[#53305](https://github.com/vllm-project/vllm/issues/53305)|Qwen3.5 长会话中无限输出感叹号|3|—|
|49|2026-08-20 10:22:10|[#53032](https://github.com/vllm-project/vllm/issues/53032)|Python 流式请求未到达推理服务|1|stale|
|50|2026-08-19 00:15:13|[#52793](https://github.com/vllm-project/vllm/issues/52793)|ROCm 混合模型按层类型校准 KV 缩放因子|2|stale|
|51|2026-08-17 15:00:52|[#52586](https://github.com/vllm-project/vllm/issues/52586)|DP=2 时控制台和监控缺少运行中请求指标|1|stale|
|52|2026-08-14 19:16:12|[#52319](https://github.com/vllm-project/vllm/issues/52319)|生成吞吐量静默降为零|1|stale|
|53|2026-08-11 21:14:20|[#51822](https://github.com/vllm-project/vllm/issues/51822)|DeepSeek V4 Flash 0731 在 0.27.0 运行失败|1|stale|
|54|2026-08-11 18:02:08|[#51799](https://github.com/vllm-project/vllm/issues/51799)|B300 上 DeepSeek V4 Flash 0731 长上下文并发能力下降|2|stale|
|55|2026-08-10 17:41:18|[#51651](https://github.com/vllm-project/vllm/issues/51651)|多轮工具调用缺少 reasoning 字段|1|stale|
|56|2026-08-09 12:13:27|[#51533](https://github.com/vllm-project/vllm/issues/51533)|加载 DeepSeek V4 Flash 时 NCCL 初始化后工作进程空转|1|stale|
|57|2026-08-09 05:33:00|[#51522](https://github.com/vllm-project/vllm/issues/51522)|DeepSeek V4 解码未能融合执行|1|stale|
|58|2026-08-07 09:05:48|[#51340](https://github.com/vllm-project/vllm/issues/51340)|内核预热各阶段之间缺少跨进程同步|1|stale|
|59|2026-08-03 22:45:21|[#50880](https://github.com/vllm-project/vllm/issues/50880)|单卡 B300 并发时 GPU 满载但吞吐为零|1|—|
|60|2026-08-03 05:31:56|[#50772](https://github.com/vllm-project/vllm/issues/50772)|fastsafetensors 加载后 DeepSeek V4 Flash 生成异常|1|—|
|61|2026-08-03 03:58:11|[#50765](https://github.com/vllm-project/vllm/issues/50765)|P/D 分离且 TP 不对称时 NIXL 握手失败|1|stale|
|62|2026-07-04 18:47:51|[#47602](https://github.com/vllm-project/vllm/issues/47602)|Qwen3.6 原生 MTP 草稿接受率随上下文增长下降|2|stale|
|63|2026-07-01 13:51:00|[#47244](https://github.com/vllm-project/vllm/issues/47244)|支持 Keye-VL-2.0-30B-A3B|4|—|
|64|2026-07-01 10:23:22|[#47236](https://github.com/vllm-project/vllm/issues/47236)|Transformers 和 MindFormers 配置冲突导致 AISBench 报错|2|—|
|65|2026-06-24 23:30:34|[#46633](https://github.com/vllm-project/vllm/issues/46633)|Qwen3.5 397B NVFP4 在 B300 上启动崩溃|3|stale，有临时方案，另一用户未复现|
|66|2026-06-12 04:12:25|[#45315](https://github.com/vllm-project/vllm/issues/45315)|简化 ROCm 安装并移除 libmpi_cxx 依赖|3|stale|
|67|2026-05-13 13:42:18|[#42487](https://github.com/vllm-project/vllm/issues/42487)|按文本模式中断推理|2|stale，项目成员仅引用现有文档|
|68|2026-04-04 18:25:39|[#38976](https://github.com/vllm-project/vllm/issues/38976)|XPU 流水线并行时 sample_tokens 超时|4|stale，项目成员建议复测新版|
|69|2025-02-27 11:37:20|[#13941](https://github.com/vllm-project/vllm/issues/13941)|72B 模型在 8 张 A800 上唤醒时显存不足|27|stale|
