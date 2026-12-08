# vLLM Open Issues 筛选报告

- **生成日期**：2026-12-08
- **仓库**：`vllm-project/vllm`
- **数据源**：GitHub Search / GraphQL API
- **基准代码**：`main` @ `d81a40fe7403d8d8a04dc5d1d08df4c6c5e1eb24` (2026-12-08)

## 1. 筛选范围与方法

目标：找出同时满足以下条件的 issue：

1. 状态为 **open**；
2. **没有 assignee**；
3. 没有仍处于 **open** 状态的已关联 PR（搜索限定 `-linked:pr`，并额外检查 timeline 中的 cross-referenced PR）；
4. issue 正文和评论中**没有 PR 链接**、没有“已提/准备提 PR”的表述；
5. 评论中**没有**“我来修 / 正在修 / assign me / I will fix / working on this”等认领信号。

执行步骤：

- 使用搜索查询 `repo:vllm-project/vllm is:issue is:open no:assignee -linked:pr`，共 **1556** 条。GitHub 搜索最多返回 1000 条，因此按 `created:<2026-08-28` 补取剩余 **553** 条，去重后实际扫描 **1553** 个 issue。
- 其中 **1347** 个 issue 有评论；通过 GraphQL 批量拉取每个 issue 最多 100 条评论（共 1347 条记录），其余 **206** 个 issue 无评论。
- 对正文和评论做认领/PR 检测：PR 链接、`pull request`、`PR #...`、`fixes #...`、`branch`、`I will open/submit`、`working on this`、`assign me`、`patch attached`、`diff --git` 等。
- 正文/评论筛选后剩余 **402** 个未发现认领/PR 信号的 issue；再对这 402 个 issue 的 timeline 做一次 `cross-referenced` open PR 检查，排除搜索 `-linked:pr` 漏掉的 PR（例如 #57853、#61169）。
- timeline 过滤后剩余 **286** 个 issue，构成本报告的主列表。
- 最终 Top 5 为：**#72735、#70055、#72686、#49973、#66301**。其中 #72735、#70055 是代码修复，#72686 是 API 功能，#49973 是构建目标，#66301 是文档。

> 说明：`-linked:pr` 只能排除 GitHub 已识别的关联 PR；如果 PR 只在评论中被提到、但没有 closing keyword，搜索可能漏掉。因此我又扫描了正文与评论，但仍建议在真正动手前重新搜索一次 open PR。GitHub 状态随时变化，本报告是 2026-12-08 的快照。

## 2. 统计结果

- 扫描 issue：**1553**
- 无评论：**206**
- 有评论：**1347**
- 通过筛选：**286**

按 issue 类型分布：

| 类型 | 数量 |
| --- | ---: |
| bug | 160 |
| feature | 42 |
| rfc | 16 |
| performance | 14 |
| perf | 3 |
| other | 23 |
| usage | 12 |
| installation | 7 |
| ci | 3 |
| tracking | 1 |
| test | 1 |
| security | 1 |
| docs | 1 |
| benchmark | 1 |
| build | 1 |
| **合计** | **286** |

## 3. 推荐的 Top 5

排序综合考虑：缺陷确定性、代码改动面、是否可用 CPU 测试验证、对用户的影响、以及是否仍存在于当前 `main`。

| 排名 | Issue | 类型 | 难度 | Patch | PR Description |
| ---: | --- | --- | --- | --- | --- |
| 1 | [#72735](https://github.com/vllm-project/vllm/issues/72735) Cohere embed 混合图像批次计费错误 | Bug / API | 低 | `patch_72735.patch` | `pr_description_72735.md` |
| 2 | [#70055](https://github.com/vllm-project/vllm/issues/70055) 请求中止后 HiSparse 仍完成一次无用的 host import | Bug / 效率 | 低 | `patch_70055.patch` | `pr_description_70055.md` |
| 3 | [#72686](https://github.com/vllm-project/vllm/issues/72686) 支持 zstd/Brotli 压缩的 JSON 请求体 | Feature / API | 中 | `patch_72686.patch` | `pr_description_72686.md` |
| 4 | [#49973](https://github.com/vllm-project/vllm/issues/49973) 支持 Ubuntu 26.04 运行时镜像 | Feature / Build | 中 | `patch_49973.patch` | `pr_description_49973.md` |
| 5 | [#66301](https://github.com/vllm-project/vllm/issues/66301) SLURM 上的 Ray 部署文档 | Docs | 低 | `patch_66301.patch` | `pr_description_66301.md` |

### 3.1 #72735 Cohere `/v2/embed` 混合批次计费

- **问题**：`ServingEmbedding._build_cohere_response_from_ctx()` 用请求级的 `has_image_input` 判断，只要批次里有一个 image item，就把所有 prompt token 都算作 `image_tokens`。混合文本+图像请求的计费元数据因此错误。
- **修复**：按 item 分类：`inputs` 逐项检查是否包含 `image_url`；`images` 全为图像；`texts` 全为文本。然后按每个 output 的 `prompt_token_ids` 汇总 `image_tokens`，`input_tokens = total - image_tokens`。
- **测试**：在 `tests/entrypoints/pooling/embed/test_io_processor.py` 新增 3 个纯 CPU 用例（混合、纯文本、纯图像）。

### 3.2 #70055 HiSparse 中止后的迟到 ACK

- **问题**：请求在外部 KV load 进行中被中止后，`request_finished_all_groups()` 只从 scheduler 的 `requests` 表移除。之后 worker 的 `finished_recving` ACK 到达时，`update_connector_output()` 仍以 `failed=False` 调用 `finish_host_import()`，触发一次无用的 `complete_host_import` 并短暂占用 page。
- **修复**：ACK 到达时若请求已不在 `self.requests`，按失败处理并设置 `restore=False`，跳过 completion。
- **测试**：在 `tests/v1/kv_connector/unit/test_hisparse_connector.py` 新增单测：请求完成后收到迟到 ACK，`complete_host_import` 不得被调用，pending import 被清理。

### 3.3 #72686 zstd/Brotli 请求体解压

- **问题**：大 JSON 请求（base64 图像、批量 embedding）上传成本高，Python OpenAI 兼容前端不支持 `Content-Encoding: zstd/br`。
- **修复**：新增 ASGI 中间件 `RequestDecompressionMiddleware`，对带 `Content-Encoding: zstd` 或 `br` 的请求做有界解压：压缩输入和解压输出都受 `VLLM_HTTP_MAX_REQUEST_BODY_SIZE`（默认 32 MiB）限制；非法数据返回 400，超限返回 413，不支持的编码返回 415；解压后重写 `Content-Encoding`/`Content-Length`。新增依赖 `zstandard` 与 `brotli`。
- **测试**：新增 zstd/br 往返、无编码透传、header 重写、415/400/413 的 CPU 测试。

### 3.4 #49973 Ubuntu 26.04 镜像

- **问题**：Dockerfile 已参数化 `UBUNTU_VERSION`，但没有 26.04 的构建目标；下游需要 26.04 时只能自己 fork Dockerfile。
- **修复**：新增 `INSTALL_GDRCOPY` 开关（默认 true，保持现有行为）；新增 `test-ubuntu2604` / `openai-ubuntu2604` bake 目标，设置 `UBUNTU_VERSION=26.04` 并跳过 gdrcopy（NVIDIA 尚无 26.04 包）；补充安装文档。默认镜像保持不变。
- **测试**：`docker buildx bake --print openai-ubuntu2604` 检查参数解析；在 26.04 基镜像可用时构建并做一次 server 冒烟测试。

### 3.5 #66301 SLURM + Ray 部署文档

- **问题**：文档没有覆盖 SLURM 分配的 HPC 集群；计算节点通常无外网，用户需要自己拼 Ray + vLLM 的启动脚本。
- **修复**：新增 `docs/deployment/slurm.md`，给出可直接改写的 `sbatch` 示例（Ray head/worker、`--distributed-executor-backend ray`、多节点 TP），以及离线模型、NCCL/Gloo 网卡、端口和 `ray status` 排障说明。
- **测试**：`pre-commit run --files docs/deployment/slurm.md` 与 `mkdocs build --strict`；最好在真实 SLURM 集群上跑一次示例。

## 4. 已排除的典型 issue

以下 issue 看起来合适，但在核对当前 `main` 或 GitHub 状态后排除（用户也指出了其中几个已有 PR）：

| Issue | 原因 |
| --- | --- |
| #64972 | 已有 PR（用户确认） |
| #53030 | 已有修改（用户确认） |
| #65440 | 已有 PR（用户确认） |
| #57853 | 已有 open PR #57854，直接实现同一 guard |
| #61169 | 已有 open PR #61512，直接在启动时映射该 buffer |
| #57998 | 已有 open linked PR；当前 `main` 也已按 `finish_reason` 设置 item status |
| #54224 | 已有 open linked PR；当前 `main` 的 `_normalize_openresponses_input_item` 也已处理 `id=None/""` |
| #60347 | `lora_dir` 路径已随 tensorizer LoRA 支持移除而消失 |
| #56283 | 已有 open PR；0.29.0 也已通过 #51413 修复 |
| #45439 | 新 Qwen3 parser 已修复并有回归测试 |
| #67953 | 已有 open PR #59804 覆盖该场景 |
| #48753 | 当前 `main` 已改为只删除首尾各一个换行 |
| #72367 / #71392 / #69227 / #66939 / #70367 | issue 正文明确提到已有 PR/分支/补丁 |
| #72375 / #72619 / #72549 / #72314 / #69855 / #63573 / #57997 / #69643 / #58029 / #71929 / #53393 / #50889 / #38488 / #49460 | 评论中已有人认领或已有 PR |

## 5. 完整筛选列表

下面按类型分组列出全部 286 个通过筛选的 issue。列表是 2026-12-08 的快照；动手前请再次确认 open PR、assignee 与评论。

### bug（160）

| # | 标题 | 创建日期 | 评论 | 标签 |
| ---: | --- | --- | ---: | --- |
| [72735](https://github.com/vllm-project/vllm/issues/72735) | [Bug]: Cohere `/v2/embed` misclassifies text tokens in a mixed image batch | 2026-12-08 | 1 | bug, cohere |
| [72714](https://github.com/vllm-project/vllm/issues/72714) | [Bug]: NCCL error: unhandled cuda error when serving Qwen4-35B-A3B-FP8 with TP=4 on A100 (vllm/vllm-openai:qwen4) | 2026-12-08 | 0 | qwen |
| [72375](https://github.com/vllm-project/vllm/issues/72375) | [Bug]: Missing MoE experts load silently: weights tracking only sees module parameters | 2026-12-07 | 1 | bug, quantization |
| [72351](https://github.com/vllm-project/vllm/issues/72351) | [Bug]: vllm-ascend PD disaggregation (4P4D TP1, MooncakeConnectorV1): decoder API server crashes silently (C-level, no traceback) while handling decode on 910B4 | 2026-12-07 | 1 | kv-connector, quantization |
| [72303](https://github.com/vllm-project/vllm/issues/72303) | [Bug]: Security issues in inter-process communication | 2026-12-07 | 0 | bug |
| [72133](https://github.com/vllm-project/vllm/issues/72133) | [Bug]: LFM2-8B-A1B fails to start with a CUDA scatter/gather assertion during graph capture | 2026-12-06 | 1 | bug, structured-output |
| [71952](https://github.com/vllm-project/vllm/issues/71952) | [Bug]: Qwen4-35B-A3B-NVFP4 on Ampere sm_86 (2x RTX 3090 TP=2): Triton fp8e4nv crash on indexer_kv_dtype=fp8 & deterministic math regression with mamba shared prefix checkpoint / compile mode 3 | 2026-12-04 | 1 | qwen |
| [71610](https://github.com/vllm-project/vllm/issues/71610) | [Bug]: Qwen3.5 next-token logprobs vary with prefill chunking when FlashInfer GDN CP is enabled | 2026-12-03 | 1 | bug, qwen |
| [71499](https://github.com/vllm-project/vllm/issues/71499) | [Bug]:  Greedy output diverges when a batch mixes `repetition_penalty` and `n>1` and a later request joins | 2026-12-03 | 2 | bug |
| [71440](https://github.com/vllm-project/vllm/issues/71440) | [Bug]: Garbage output after the GPU sits idle on RTX PRO 4500 Blackwell (sm_120), with enforce_eager; only a process restart recovers | 2026-12-03 | 1 | — |
| [71186](https://github.com/vllm-project/vllm/issues/71186) | [Bug] Pooling model hangs forever at startup on GB10 (sm_121): engine core blocked in futex_do_wait, GPU utilization 0% | 2026-12-02 | 2 | pooling |
| [70943](https://github.com/vllm-project/vllm/issues/70943) | [Bug]: deepseek-v4-w8a8,vllm,0.23.0,1P1D，服务接收多模态请求导致服务卡死 | 2026-12-01 | 0 | bug, deepseek, quantization |
| [70767](https://github.com/vllm-project/vllm/issues/70767) | [Bug]: Deepseek-v4.1-flash model experiences single-step distribution collapse under specific request conditions. | 2026-11-30 | 0 | bug, deepseek |
| [70730](https://github.com/vllm-project/vllm/issues/70730) | [Bug]: Qwen3.8-Flash-Next-FP4-Local: EngineCore segfaults in cudaGraphLaunch with MTP and 2 requests in flight (0.34.0, sm120) | 2026-11-30 | 3 | — |
| [70718](https://github.com/vllm-project/vllm/issues/70718) | [Bug][SM120] Xid 31 (FAULT_PDE ACCESS_TYPE_VIRT_READ) during long prefill on DeepSeek-V4.1-Flash sparse MLA — wild bulk gather, memcheck-silent | 2026-11-30 | 3 | deepseek |
| [70573](https://github.com/vllm-project/vllm/issues/70573) | [Bug]: | 2026-11-29 | 1 | bug, quantization |
| [70127](https://github.com/vllm-project/vllm/issues/70127) | [Bug][XPU] Qwen3.6-35B-A3B MXFP4: more dropped items in long json_schema outputs after #64687 | 2026-11-26 | 2 | structured-output, intel-gpu, quantization |
| [70055](https://github.com/vllm-project/vllm/issues/70055) | [Bug]: HiSparse completes a wasted host import after the request is aborted | 2026-11-26 | 0 | — |
| [69902](https://github.com/vllm-project/vllm/issues/69902) | [Bug]: I'm using the CPU version of vLLM, and the memory usage keeps growing continuously. Has anyone else encountered this issue | 2026-11-25 | 1 | bug |
| [69715](https://github.com/vllm-project/vllm/issues/69715) | [Bug]: Inkling 2 Mini: conv-state KV groups reserve window + max_in_flight_tokens, so reported/admission KV capacity is ~4x below real usage | 2026-11-24 | 3 | inkling |
| [69682](https://github.com/vllm-project/vllm/issues/69682) | [Bug][ROCm][NemotronH] FillFunctor<int> kernel consumes 32.7% of decode kernel time on MI350 (120B-A12B-FP8, TP=1) | 2026-11-24 | 2 | rocm |
| [69012](https://github.com/vllm-project/vllm/issues/69012) | [Bug]: Inkling 2 Small on SM12x (GB10 / DGX Spark): serves at TP8/EP8 over 8 nodes on the Hopper path, but the router's `k_group_partials` needs 196,868 B of shared memory from 2,048 tokens a step and the vision encoder calls FA3 | 2026-11-20 | 1 | inkling |
| [68003](https://github.com/vllm-project/vllm/issues/68003) | [Bug]:  #67755 — Mistral tokenizer corrupts emoji/multibyte characters | 2026-11-16 | 3 | bug, mistral |
| [68002](https://github.com/vllm-project/vllm/issues/68002) | [Bug]:  #67772 — ALiBi models silently lose ALiBi with FlashInfer + FP8 KV cache | 2026-11-16 | 1 | bug |
| [67988](https://github.com/vllm-project/vllm/issues/67988) | [Bug]: Non-streaming parse() re-converts DeepSeek DSML tool arguments per chunk (O(n²)), blocking the API server event loop for minutes | 2026-11-16 | 2 | tool-calling, deepseek |
| [67953](https://github.com/vllm-project/vllm/issues/67953) | [Bug]: Triton top-k/top-p keeps more than k tokens when the top-k cutoff is tied and top-p is active | 2026-11-16 | 2 | — |
| [66293](https://github.com/vllm-project/vllm/issues/66293) | [Bug]: vllm/vllm-openai:muse-spark-open needs to be rebuilt with the issue fixed in #62374 | 2026-11-07 | 1 | bug |
| [65807](https://github.com/vllm-project/vllm/issues/65807) | [Bug]: cyankiwi/Qwen3.8-27B-AWQ-INT4输出混乱 | 2026-11-05 | 2 | bug, quantization |
| [65793](https://github.com/vllm-project/vllm/issues/65793) | [Bug]: DeepSeek-V4.1-Flash: some DP ranks of a multi-node DP/EP decode engine produce degenerate output (rank-sticky, reproduces without P/D transfer) | 2026-11-05 | 0 | deepseek, DSv4.1 |
| [65564](https://github.com/vllm-project/vllm/issues/65564) | [Bug]: Qwen3.5-9B forced named tool choice is ~11x slower on A100 with v0.27.1 than v0.31.0 | 2026-11-04 | 5 | bug, tool-calling |
| [65430](https://github.com/vllm-project/vllm/issues/65430) | [Bug][Spec Decode][Structured Output] Reverting #54442 reopens grammar-invalid proposal acceptance in async scheduling | 2026-11-03 | 1 | structured-output |
| [65387](https://github.com/vllm-project/vllm/issues/65387) | [Bug]: TP workers wedge permanently in Triton kernel launch (GDN layer_norm_fwd) with idle GPUs; Qwen3.5 + MTP, v0.29.0 | 2026-11-03 | 4 | — |
| [64005](https://github.com/vllm-project/vllm/issues/64005) | [Bug][MRV2] Qwen3-32B BF16 TP=2 emits only token ID 0 on v0.28.0; MRV1 works | 2026-10-27 | 1 | bug |
| [63794](https://github.com/vllm-project/vllm/issues/63794) | [Bug]: Persian half-spaces (U+200C) are removed from DeepSeek-V4.1-Flash-1017 responses when using tools | 2026-10-26 | 4 | bug, tool-calling, deepseek, DSv4.1 |
| [63693](https://github.com/vllm-project/vllm/issues/63693) | [Bug]: P/D disaggregation (NixlConnector): decode output differs from a non-disaggregated run whenever repetition_penalty != 1.0 | 2026-10-26 | 3 | kv-connector |
| [63646](https://github.com/vllm-project/vllm/issues/63646) | [Bug]: Encountered an inference error when performing a single LLM API request with Qwen 3.6-27B on a server equipped with 8 A100 GPUs with latest vllm docker images | 2026-10-26 | 0 | bug, qwen |
| [63276](https://github.com/vllm-project/vllm/issues/63276) | [Bug]: DS V4.1 Flash1017 outputs incorrect numbers | 2026-10-23 | 3 | bug |
| [62935](https://github.com/vllm-project/vllm/issues/62935) | [Bug]: DeepSeek-V4.1-Flash-1017 on GB300: long agent replies fall into repetition loops that another provider never shows on identical requests (persists with DSpark off, fp8 KV, FlashMLA, no decoder replay) | 2026-10-21 | 3 | deepseek, quantization, DSv4.1 |
| [62803](https://github.com/vllm-project/vllm/issues/62803) | [Bug]: Investigate uniform decision scores for a D3 checkpoint loaded as Qwen3.5 | 2026-10-21 | 2 | bug, quantization |
| [62149](https://github.com/vllm-project/vllm/issues/62149) | [Bug]: Qwen3.6-35B-A3B NVFP4 on Jetson AGX Thor (sm_110): illegal memory access in GDN `_warmup_prefill_kernels` on cold-cache boots (3 of 4); warm caches 0 of 3 | 2026-10-17 | 2 | quantization |
| [61905](https://github.com/vllm-project/vllm/issues/61905) | [Bug][KV Connector] Late load-failure reports affect unrelated requests after block-ID reuse | 2026-10-15 | 0 | — |
| [61702](https://github.com/vllm-project/vllm/issues/61702) | [Bug]:  v0.25.0 picks FlashInfer mnnvl allreduce when multicast bind fails, then crashes with illegal memory access (2x H100) | 2026-10-14 | 1 | bug |
| [61330](https://github.com/vllm-project/vllm/issues/61330) | [Bug]: DFlash speculative decoding with gpt-oss target crashes with FA3 illegal memory access | 2026-10-13 | 4 | bug, speculative-decoding, gpt-oss |
| [61300](https://github.com/vllm-project/vllm/issues/61300) | [Bug]: Intel Arc Pro B70 XPU checkpoint-loading hang before readiness with Xe BCS faults on v0.31.0 | 2026-10-13 | 4 | intel-gpu, quantization |
| [61157](https://github.com/vllm-project/vllm/issues/61157) | [Bug] GLM hybrid-SSM + MTP: deep-ctx agent session sharply degrades (fabricated tool args, self-amnesia) exactly when a concurrent request arrives — persists after #58454/#58368 | 2026-10-12 | 2 | tool-calling, quantization, glm |
| [61144](https://github.com/vllm-project/vllm/issues/61144) | [Bug][ROCm][MoRIIO] On MI300X (SR-IOV VF), READ mode over XGMI crashes the decode with a GPU memory access fault on its first request | 2026-10-12 | 1 | rocm |
| [61113](https://github.com/vllm-project/vllm/issues/61113) | [Bug]: V1 rejection sampler reads draft_probs with the target's vocab width when the draft head is narrower (out-of-bounds reads, stray token ids) | 2026-10-11 | 0 | — |
| [61100](https://github.com/vllm-project/vllm/issues/61100) | [Bug]: Severe output degeneration on SM120 with Apertus-70B FP8 in vLLM 0.25.1; v0.22.1 works after rollback | 2026-10-11 | 4 | bug, quantization |
| [61069](https://github.com/vllm-project/vllm/issues/61069) | [Bug]: GB10 (sm_121), NVFP4 + Marlin MoE + MTP: engine dies daily ~2k sequential short requests into a batch job (Xid 13+31 write to VA 0x0; Xid 13+43 at a fixed address on all SMs) | 2026-10-11 | 2 | quantization |
| [60905](https://github.com/vllm-project/vllm/issues/60905) | [Bug]: DeepSeek-V4-Pro returns wrong answers on long prompts (>~380k tokens) when --long-prefill-token-threshold=256 is set (v0.30.0) | 2026-10-09 | 1 | deepseek, DSv4 |
| [60771](https://github.com/vllm-project/vllm/issues/60771) | [Bug]: deepseek-v4-flash-0731 repeat and Garbled characters | 2026-10-09 | 2 | bug, deepseek, DSv4 |
| [60474](https://github.com/vllm-project/vllm/issues/60474) | [Bug][ROCm][MoRIIO] In READ mode, a TP1 decode paired with a TP2 prefill shuts down on its first request (NotImplementedError) instead of refusing the unsupported pairing | 2026-10-07 | 1 | rocm |
| [60425](https://github.com/vllm-project/vllm/issues/60425) | [Bug][ROCm][MoRIIO] In READ mode, a stopped prefill's KV cache stays allocated until the decode that read it exits, so the prefill cannot restart on the same GPU (in WRITE mode, the same happens to a stopped decode) | 2026-10-07 | 1 | rocm |
| [60370](https://github.com/vllm-project/vllm/issues/60370) | [Bug]: CPU arm64 image fails to start on Apple M4: "no support for 'sme' without 'sve2'" (PyTorch Inductor + GCC 15) | 2026-10-07 | 2 | — |
| [60347](https://github.com/vllm-project/vllm/issues/60347) | [Bug]: `TensorizerConfig(lora_dir=...)` leaves `tensorizer_dir=None` and breaks serialization round trips | 2026-10-07 | 2 | bug |
| [60119](https://github.com/vllm-project/vllm/issues/60119) | [Bug]: GLM-5.3-Flash NVFP4 on B300: CUDA illegal access persists with MTP disabled; blocking/eager reports persistent_topk | 2026-10-05 | 1 | glm |
| [59946](https://github.com/vllm-project/vllm/issues/59946) | [Bug]: gemma4 loader requires k_proj/v_proj/k_norm for KV-shared layers that transformers 5.5.4 never saves; any transformers-saved gemma4 checkpoint is refused | 2026-10-04 | 1 | quantization |
| [59724](https://github.com/vllm-project/vllm/issues/59724) | [Bug][SM120] MTP speculative decoding acceptance rate drops to 0% on nightly with native FLASHINFER_MLA_SPARSE_SM120 backend (GLM-5.3-Flash) | 2026-10-02 | 8 | speculative-decoding, quantization, glm |
| [59606](https://github.com/vllm-project/vllm/issues/59606) | [Bug]: --moe-backend b12x on SM121 (DGX Spark): illegal memory access in CUDA-graph capture with padded rows, worker crash on prefill | 2026-10-01 | 2 | — |
| [58973](https://github.com/vllm-project/vllm/issues/58973) | [Bug]: V2 speculative prefill can change Qwen3-4B's first greedy token through RMSNorm autotune configuration | 2026-09-28 | 1 | bug, batch-invariance |
| [58937](https://github.com/vllm-project/vllm/issues/58937) | [Bug][ROCm]: ROCm nightly images not published since 2026-09-25 | 2026-09-27 | 2 | rocm |
| [58850](https://github.com/vllm-project/vllm/issues/58850) | [Bug]: Intermittent Xid 31 MMU fault in pynccl all_reduce during CUDA graph | 2026-09-26 | 4 | bug |
| [58290](https://github.com/vllm-project/vllm/issues/58290) | [Bug]: Multi-node TP=8 (2 nodes x 4 H200) hangs in ncclCommInitRank during startup — even local_rank ranks complete Init COMPLETE, odd ranks block in graph-connect phase | 2026-09-23 | 0 | bug |
| [58236](https://github.com/vllm-project/vllm/issues/58236) | [Bug]: An error preventing the compilation of certain code about CUDA kernels soccurred with FlashInfer version 0.6.18, which was automatically installed alongside the precompiled vLLM version 0.29.0 | 2026-09-23 | 2 | bug |
| [58035](https://github.com/vllm-project/vllm/issues/58035) | [Bug]: DiffusionGemma: tensor shape mismatch in post_norm under concurrent decode (inputs_embeds vs silently-clamped sc_embeds) | 2026-09-21 | 7 | quantization |
| [57932](https://github.com/vllm-project/vllm/issues/57932) | [Bug]: SM120 / RTX PRO 6000 Blackwell: GLM-5.3-Flash fails with FlashInfer attention backend | 2026-09-21 | 3 | bug, glm |
| [57822](https://github.com/vllm-project/vllm/issues/57822) | [Bug]: v0.28.0 — repeated illegal memory access / illegal instruction under production traffic with compressed-tensors per-tensor static FP8 (W8A8) on SM120 (RTX PRO 6000 Blackwell); v0.24.0 stable on the same host and checkpoint | 2026-09-20 | 4 | quantization |
| [57748](https://github.com/vllm-project/vllm/issues/57748) | [Bug]: Running GLM-5.3-Flash-NVFP4 on Hopper GPUs | 2026-09-20 | 1 | bug, quantization, glm |
| [57716](https://github.com/vllm-project/vllm/issues/57716) | [Bug] Kimi-K3 TP8xPP2 + DSpark spec-on: mid-decode target-forward NaN detonates MLA decode under concurrency (fp8 latent-cache bytes carry the corruption) | 2026-09-19 | 3 | nvidia, quantization, kimi, k3 |
| [57429](https://github.com/vllm-project/vllm/issues/57429) | [Bug][ROCm] Engine stops making progress inside an aiter fused MoE step on gfx942, then dies with no error (GLM-5.3, TP8, v0.29.0) | 2026-09-17 | 7 | rocm, glm |
| [57276](https://github.com/vllm-project/vllm/issues/57276) | [Bug]: MRV2不支持anthropic? | 2026-09-17 | 1 | bug |
| [57087](https://github.com/vllm-project/vllm/issues/57087) | [Bug] GLM-5.3 hybrid (nvfp4, GB10/sm121, TP2): concurrent batching corrupts non-ASCII generation — fragment-token state poisoning + silent DecodeStream FFFD flush | 2026-09-15 | 0 | glm |
| [56837](https://github.com/vllm-project/vllm/issues/56837) | [Bug] DeepSeek-V4.1 on sm_120 (RTX PRO 2000 Blackwell): no FlashInfer SM120 sparse-MLA kernel for (num_heads=64, topk=1152); FlashMLA sparse is SM90a/SM100f only | 2026-09-14 | 2 | deepseek, quantization, DSv4.1 |
| [55625](https://github.com/vllm-project/vllm/issues/55625) | [Bug]: incoai glm-5.3-nvfp4+ 5.3 dflash unknown code if sq>=80 | 2026-09-07 | 0 | bug, glm |
| [55526](https://github.com/vllm-project/vllm/issues/55526) | [Bug]: DeepSeek-V4-Flash TP=16 on SM120 (RTX 5090 x16, ray multi-node) fails: DSV4 sparse MLA decode specialization error for (num_q_heads=8, top_k=128) despite FlashInfer dispatch table containing that config | 2026-09-06 | 2 | deepseek, DSv4 |
| [55486](https://github.com/vllm-project/vllm/issues/55486) | [Bug]: vLLM 0.28.0 — DeepSeek V4 on B200 (TP8+EP, fp8 KV, FULL_AND_PIECEWISE) generates only BOS tokens with V2 model runner default | 2026-09-05 | 0 | deepseek |
| [54926](https://github.com/vllm-project/vllm/issues/54926) | [Bug]: Gemma 4 MTP + NIXL PD disaggregation — draft model KV not transferred, MTP ineffective | 2026-09-02 | 1 | speculative-decoding, stale, kv-connector |
| [54796](https://github.com/vllm-project/vllm/issues/54796) | [Bug][XPU] inductor-compiled decode pieces x speculative decode livelock both GPUs at >=32k ctx (graph capture alone clean; native stacks included) | 2026-09-01 | 1 | intel-gpu, speculative-decoding, stale |
| [54739](https://github.com/vllm-project/vllm/issues/54739) | [Bug]: Qwen3.8-Flash-Next generates corrupted Thai orthography under vLLM; the same model under llama.cpp at the same QSA budget is clean | 2026-09-01 | 4 | llama, quantization |
| [54732](https://github.com/vllm-project/vllm/issues/54732) | [Bug]: AITER topK meta buffer ignores pcp_size — every PCP start fails with fused shared experts on ROCm | 2026-09-01 | 2 | rocm, stale |
| [54664](https://github.com/vllm-project/vllm/issues/54664) | [Bug]: vllm 0.25.0 dsv4 flash PD混部流式输出，无参数可设置，默认输出usage，非流式输出默认带usage | 2026-09-01 | 1 | bug, DSv4 |
| [54626](https://github.com/vllm-project/vllm/issues/54626) | [Bug]: NCCL symmetric memory registers comm windows during CUDA graph capture; VLLM_USE_NCCL_SYMM_MEM=1 fails at engine init | 2026-08-31 | 2 | — |
| [54591](https://github.com/vllm-project/vllm/issues/54591) | [Bug][Core] --enable-dbo forces the V1 model runner, making dual batch overlap unreachable for every DEFAULT_V2_MODEL_RUNNER_ARCHITECTURES model (and killing startup for GLM-5.3-Flash) | 2026-08-31 | 2 | rocm, stale, quantization, glm |
| [54559](https://github.com/vllm-project/vllm/issues/54559) | [Bug]: qwen3.8-flash-next-fp8: No available shared memory broadcast block found in 60 seconds. | 2026-08-31 | 3 | bug, quantization |
| [54547](https://github.com/vllm-project/vllm/issues/54547) | [Bug][Quantization] Quark MXFP4 checkpoints are unloadable for multimodal models: exclude list is in checkpoint naming while vLLM matches module naming (plus 4 related name-granularity mismatches) | 2026-08-31 | 3 | rocm, stale, multi-modality, quantization |
| [54385](https://github.com/vllm-project/vllm/issues/54385) | [Bug]: DeepSeek V4 DSpark TP=2 on 2× GB10 hits dual-rank Xid 31 at the inferred T=16 PIECEWISE warmup | 2026-08-30 | 1 | stale, deepseek |
| [54237](https://github.com/vllm-project/vllm/issues/54237) | [Bug]: 0.28.0 and 0.29.0 consume all host memory at start and freeze (OK with 0.27.1) | 2026-08-28 | 9 | bug, quantization |
| [54225](https://github.com/vllm-project/vllm/issues/54225) | [Bug]: FlashInfer attention backend causes CUDA illegal memory access on sm_120 with NVFP4 + fp8 KV cache; crashes on a 16-token request; TRITON_ATTN unaffected | 2026-08-28 | 11 | quantization |
| [54011](https://github.com/vllm-project/vllm/issues/54011) | [Bug][Spec Decode] DSpark adaptive verification on SM90 (H20): draft acceptance collapse + hang during batch drain (sample_tokens RPC timeout) | 2026-08-27 | 2 | bug |
| [53968](https://github.com/vllm-project/vllm/issues/53968) | [Bug]:ling-3.0-flash-fp8 gibberish  | 2026-08-27 | 3 | bug, stale |
| [53717](https://github.com/vllm-project/vllm/issues/53717) | [Bug]: MedGemma 27B model:  Repetitive newline-token generation loop | 2026-08-25 | 4 | bug, stale |
| [53434](https://github.com/vllm-project/vllm/issues/53434) | [Bug]: Long term continuous operation leads to an increase in model output illusion | 2026-08-23 | 2 | bug, stale |
| [53411](https://github.com/vllm-project/vllm/issues/53411) | [Bug]: DeepSeek v4 Pro Base - The default MoE backend selection produces incorrect output and inflated logprobs (FlashInfer TRTLLM vs deep_gemm) | 2026-08-22 | 2 | bug, stale, deepseek, kimi |
| [53305](https://github.com/vllm-project/vllm/issues/53305) | [Bug]: Qwen3.5 generates infinite exclamation marks (!!!!...) in specific rounds of long sessions | 2026-08-21 | 3 | bug |
| [53032](https://github.com/vllm-project/vllm/issues/53032) | [Bug]: In a Python environment, when requesting a model deployed with vLLM and the output mode is streaming, there is a low probability that the connection is established but the model does not receive the request. | 2026-08-20 | 1 | bug, stale |
| [52938](https://github.com/vllm-project/vllm/issues/52938) | [Bug]: DeepSeek-V4-Flash on RTX PRO 6000 Blackwell (SM120) emits degenerate output — identical argmax token + identical logprob at every decode position, TP and DP+EP alike, confirmed independent of environment/install history (FLASHINFER_MLA_SPARSE_DSV4) | 2026-08-19 | 2 | — |
| [52877](https://github.com/vllm-project/vllm/issues/52877) | [Bug]: Recurring EngineCore fatal errors on DGX Spark (GB10 / sm_121): CUDA kernel launch failures after 1.5–3 days of uptime (Triton JIT + FlashInfer cuDNN FP8 GEMM) | 2026-08-19 | 1 | bug |
| [52617](https://github.com/vllm-project/vllm/issues/52617) | [Bug]: vLLM 0.26.0 LMCache P/D receiver reports a full KV-cache hit but decoding diverges from the monolithic baseline at token 0 | 2026-08-17 | 4 | bug, stale |
| [52589](https://github.com/vllm-project/vllm/issues/52589) | [Bug]:Is it possible to install vllm >= 0.18.0 on Ubuntu 20, CUDA 12.6, and Torch 2.11? | 2026-08-17 | 2 | bug |
| [52586](https://github.com/vllm-project/vllm/issues/52586) | [Bug]: when setting dp=2 dsv4f0731 ,console log and metric running-request can not see both grafana and console log | 2026-08-17 | 1 | bug, stale |
| [52511](https://github.com/vllm-project/vllm/issues/52511) | [Bug]: FlashInfer TRT-LLM bf16 MoE weight-conversion OOM recurs post-#45589 at TP2 (120B MoE, GB200) — cumem MemPool still doesn't reclaim under pressure | 2026-08-16 | 1 | stale |
| [52339](https://github.com/vllm-project/vllm/issues/52339) | [Bug]: DeepSeek-V4 FlashMLA sparse prefill phase1.cuh:614 on H20-3e TP8 at ~161K context | 2026-08-14 | 6 | stale |
| [52319](https://github.com/vllm-project/vllm/issues/52319) | [Bug]: Silent generation stall (Avg generation throughput drops to 0.0, no errors, /health and /v1/chat/completions still return 200) on Qwen3.5-397B-A17B / Qwen3.5-397B-A17B-FP8 / Qwen3.5-122B-A10B across v0.18.0, v0.19.0, v0.25.1 | 2026-08-14 | 1 | bug, stale, quantization |
| [52280](https://github.com/vllm-project/vllm/issues/52280) | [Bug]: Muse-glimmer flawed on formatting (qwen3.6-35b also affected): so many Latex escape errors? | 2026-08-14 | 4 | bug, stale |
| [52262](https://github.com/vllm-project/vllm/issues/52262) | [Bug]: Error while trying Speculative Decoding on Intel XPU for Qwen/Qwen3.6-35B-A3B | 2026-08-14 | 6 | bug, intel-gpu |
| [51884](https://github.com/vllm-project/vllm/issues/51884) | [Bug]: FP8 block-scaled weights fail on sm120 (RTX 5090) — DeepGEMM "Unknown SF transformation" during process_weights_after_loading | 2026-08-11 | 7 | quantization |
| [51822](https://github.com/vllm-project/vllm/issues/51822) | [Bug]: deepseek-v4-flash-0731 use vllm 0.27.0 run error | 2026-08-11 | 1 | bug, stale |
| [51799](https://github.com/vllm-project/vllm/issues/51799) | [Bug]: DeepSeek-V4-Flash-0731 shows severe 1M KV concurrency regression on B300 (27.08x preview vs 7.73x 0731 + DSpark) | 2026-08-11 | 2 | stale |
| [51663](https://github.com/vllm-project/vllm/issues/51663) | [Bug]: Massive output-token throughput regression since v0.24.0 with Qwen3.6-35B-A3B-FP8 | 2026-08-10 | 4 | bug |
| [51651](https://github.com/vllm-project/vllm/issues/51651) | [Bug]: Missing `reasoning` on Some Turns in Multi-Turn Tool-Calling (DeepSeek-V4-Flash-0731) | 2026-08-10 | 1 | bug, stale, tool-calling |
| [51340](https://github.com/vllm-project/vllm/issues/51340) | [Bug]: kernel_warmup() has no inter-rank synchronization between stages that issue real TP/EP collectives, causing startup hangs on multi-node deployments | 2026-08-07 | 1 | stale |
| [51187](https://github.com/vllm-project/vllm/issues/51187) | [Bug]: VLLM_BATCH_INVARIANT=1 returns non-identical logprobs across repeats of a byte-identical concurrent workload at ~44 co-resident sequences | 2026-08-05 | 4 | batch-invariance |
| [50889](https://github.com/vllm-project/vllm/issues/50889) | [Bug]: Gemma4 tool parser (non-streaming): finish_reason=tool_calls with empty tool_calls array — model's move silently lost under concurrent load | 2026-08-03 | 2 | stale, tool-calling |
| [50880](https://github.com/vllm-project/vllm/issues/50880) | [Bug]: Single-GPU B300 intermittently hard-hangs under concurrency with SM at 100% and throughput at 0 (v0.25.1) | 2026-08-03 | 1 | — |
| [50772](https://github.com/vllm-project/vllm/issues/50772) | [Bug]: --load_format fastsafetensors produces corrupted/incoherent generation for DeepSeek-V4-Flash-0731 with TP+EP (works with default loader) | 2026-08-02 | 1 | quantization |
| [50765](https://github.com/vllm-project/vllm/issues/50765) | [Bug][P/D]: NIXL handshake failure with asymmetric TP in PD disaggregation (pTP2 + dTP4) | 2026-08-02 | 1 | stale |
| [50722](https://github.com/vllm-project/vllm/issues/50722) | [Bug]: With qwen3.5-35b-a3b, the performance is relatively poor both when using dflash and when not using it, but the accepted length of dflash is around 5–6. | 2026-08-02 | 8 | bug, stale |
| [50399](https://github.com/vllm-project/vllm/issues/50399) | [Bug]: tool_choice: "required" causes tool_calls to continuously output until the maximum token is reached with GLM-5.2 on vLLM 0.26.0 | 2026-07-30 | 1 | bug, stale, tool-calling |
| [50394](https://github.com/vllm-project/vllm/issues/50394) | [Bug]: [Kimi K3] Warm up does not cover enough kernels | 2026-07-30 | 4 | bug, unstale, kimi, k3 |
| [50249](https://github.com/vllm-project/vllm/issues/50249) | [Bug]: CUDA error: no kernel image is available for execution on the device when running Kimi-K3 on Ampere (A100) with vllm/vllm-openai:kimi-k3 | 2026-07-29 | 2 | bug, kimi, k3 |
| [50203](https://github.com/vllm-project/vllm/issues/50203) | [Bug]: vllm-k3-toolcall repeat and repeat error | 2026-07-29 | 5 | bug, stale, tool-calling, kimi, k3 |
| [49844](https://github.com/vllm-project/vllm/issues/49844) | [Bug]: PP=2 + GlmMoeDsa: inductor compile combined with CUDA-graph capture produces garbage output; either alone is clean (v0.24 & v0.26) | 2026-07-25 | 2 | unstale |
| [49559](https://github.com/vllm-project/vllm/issues/49559) | [Bug]: QWEN 3.6-35Ba3B+DFlash (Train by Speculator) when vllm0.25.1 use V2, the acceptance rate is 0%. | 2026-07-23 | 1 | bug, stale |
| [49475](https://github.com/vllm-project/vllm/issues/49475) | [Bug]: Failed to run RedHatAI/gemma-4-31B-it-speculator.dspark | 2026-07-22 | 2 | bug, stale |
| [49463](https://github.com/vllm-project/vllm/issues/49463) | [Bug]: BatchPrefillWithPagedKVCache failed with error invalid argument | 2026-07-22 | 1 | bug, stale |
| [49031](https://github.com/vllm-project/vllm/issues/49031) | [Bug]:  FlashInfer B12x W4A16 runtime repacking retains original and packed MoE weights, causing startup OOM | 2026-07-18 | 3 | bug, stale |
| [48946](https://github.com/vllm-project/vllm/issues/48946) | [Bug][XPU]: gpt-oss-120b (MXFP4 MoE, TP=2) corrupt under piecewise XPU graph capture on Data Center GPU Max 1100 (PVC); compile-mode correct | 2026-07-17 | 1 | intel-gpu |
| [48752](https://github.com/vllm-project/vllm/issues/48752) | [Bug]: sample_tokens RPC timeout with GLM-5.2-FP8 + DSpark speculative decoding, TP=8 across 2 nodes (Blackwell GB200) | 2026-07-15 | 11 | stale |
| [48477](https://github.com/vllm-project/vllm/issues/48477) | [Bug]: Qwen3.5-122B-A10B-FP8 serve crashes on nightly/0.25 (CUBLAS_STATUS_EXECUTION_FAILED at profile_run); no version serves FP8 hybrid GDN + DFlash together | 2026-07-13 | 5 | stale |
| [47236](https://github.com/vllm-project/vllm/issues/47236) | [Bug]: 较高版本 Transformers 与已知 Mindformers YAML 配置冲突，导致 AISBench 测试报错 TypeError: Can't instantiate abstract class MindformersTokenizer | 2026-07-01 | 2 | bug, unstale |
| [47127](https://github.com/vllm-project/vllm/issues/47127) | [Bug] OOM during profile_run with GLM-5.2 PD disaggregation + FlashInfer CUTLASS MoE on H100 | 2026-06-30 | 2 | unstale |
| [46669](https://github.com/vllm-project/vllm/issues/46669) | [Bug]: MiMo V2.5-Pro Bad Outputs with specdec and async scheduling | 2026-06-25 | 1 | bug |
| [46633](https://github.com/vllm-project/vllm/issues/46633) | [Bug]: Qwen3.5 397B NVFP4 Crashes on B300 | 2026-06-24 | 2 | bug |
| [46611](https://github.com/vllm-project/vllm/issues/46611) | [Bug]: No available shared memory broadcast block found in 60 seconds. This typically happens when some processes are hanging or doing some time-consuming work (e.g. compilation, weight/kv cache quantization). | 2026-06-24 | 3 | bug, stale |
| [46097](https://github.com/vllm-project/vllm/issues/46097) | [Bug] MiniMax-M2.7 multi-node TP=4: NCCL collective deadlock (all ranks spin at SM~96%/mem=0%/~15W) | 2026-06-18 | 8 | — |
| [45670](https://github.com/vllm-project/vllm/issues/45670) | [Bug]: CUDA error: an illegal memory access was encountered when using turboquant and cuda graph on GB200 | 2026-06-15 | 2 | bug, unstale |
| [45604](https://github.com/vllm-project/vllm/issues/45604) | [Bug]: CUDA invalid argument in FlashInfer AllReduce norm fusion on MiniMax-M3 MXFP8, 4x H200 | 2026-06-14 | 5 | bug, unstale |
| [45439](https://github.com/vllm-project/vllm/issues/45439) | [Bug] Qwen3CoderToolParser emits no tool calls when the complete call arrives in a single delta | 2026-06-12 | 1 | tool-calling |
| [45372](https://github.com/vllm-project/vllm/issues/45372) | [Bug]: Performance Regression since 0.22 on RDNA2 | 2026-06-12 | 4 | bug, rocm, stale |
| [44843](https://github.com/vllm-project/vllm/issues/44843) | [Bug]: cc with vllm glm-5-fp8 function call error | 2026-06-08 | 4 | bug, tool-calling |
| [44181](https://github.com/vllm-project/vllm/issues/44181) | [Bug]: [Bug] Severe GPU Memory Leak and OOM with Native KV Offloading in Multi-Node PP=2 TP=8 Setup (v0.22.0) | 2026-06-01 | 2 | bug |
| [42354](https://github.com/vllm-project/vllm/issues/42354) | [Bug]: Distributed inference hanging on a 2 node DGX spark cluster with Mistral 3.5 Medium 128B with TP=2 | 2026-05-11 | 2 | bug, stale |
| [42063](https://github.com/vllm-project/vllm/issues/42063) | [Bug]: Engine hangs indefinitely during model weight loading for nvidia/Qwen3.5-397B-A17B-NVFP4 on Blackwell GPUs (RTX PRO 6000) with TP=4 | 2026-05-08 | 4 | bug, stale |
| [42021](https://github.com/vllm-project/vllm/issues/42021) | [Bug]:Qwen3.5 with reasoning-parser returns non-standard tool call format when enable_thinking=true | 2026-05-08 | 3 | bug, tool-calling |
| [41331](https://github.com/vllm-project/vllm/issues/41331) | [Bug]: Garbled Output in DeepSeek-V4 with CUDA Graph Enabled Under Concurrent Identical Input Requests | 2026-04-30 | 6 | bug, stale |
| [40952](https://github.com/vllm-project/vllm/issues/40952) | [Bug]: Running DeepSeek-V4 fails with  CUDA error: unspecified launch failure  in  synchronize_input_prep | 2026-04-27 | 4 | bug, stale, DSv4 |
| [40604](https://github.com/vllm-project/vllm/issues/40604) | [Bug]: DeepSeek-R1 hang on 8xB200 after NCCL Initialization | 2026-04-22 | 7 | bug, stale |
| [40094](https://github.com/vllm-project/vllm/issues/40094) | [Bug]: Turbo Quant keep failing TRITON_ATTN 'kv_cache_dtype not supported' | 2026-04-17 | 9 | bug, stale |
| [39737](https://github.com/vllm-project/vllm/issues/39737) | [Bug]: max-num-partial-prefills failes on V1 engine start | 2026-04-13 | 2 | bug |
| [39595](https://github.com/vllm-project/vllm/issues/39595) | [Bug]: Gemma 4 26B MoE NVFP4 fails under tensor-parallel-size 2 across all available MoE backends | 2026-04-12 | 3 | bug, stale |
| [39389](https://github.com/vllm-project/vllm/issues/39389) | [Bug]: V1 engine prefix caching was causing non-deterministic outputs during greedy decoding T=0 | 2026-04-09 | 3 | bug, unstale, batch-invariance |
| [38999](https://github.com/vllm-project/vllm/issues/38999) | [Bug]: Gemma 4 MoE (26B-A4B) crashes with `--data-parallel-size > 1` — AssertionError in cuda_communicator all_gather | 2026-04-04 | 4 | bug, stale |
| [38976](https://github.com/vllm-project/vllm/issues/38976) | [Bug]:TimeoutError: RPC call to sample_tokens timed out. when pp is on under xpu env | 2026-04-04 | 4 | bug, intel-gpu, stale |
| [38967](https://github.com/vllm-project/vllm/issues/38967) | [Bug] vLLM >= 0.18.0 NCCL segfault (cuMemCreate) with TP>1 on RTX 4090 (SM 89) | 2026-04-04 | 10 | stale |
| [38643](https://github.com/vllm-project/vllm/issues/38643) | [Bug]: Qwen3.5 (Qwen3_5ForConditionalGeneration) FLA linear attention tensor format mismatch causes gibberish output | 2026-03-31 | 7 | stale |
| [38515](https://github.com/vllm-project/vllm/issues/38515) | [Bug]: vLLM crashed when working with CPU offloading | 2026-03-30 | 4 | bug, stale |
| [36589](https://github.com/vllm-project/vllm/issues/36589) | [Bug]: SM 7.5 extreme slowness hangs indefinitely on T4 (vllm 0.17.0 with Qwen3.5-27B) | 2026-03-10 | 9 | bug, stale |
| [36010](https://github.com/vllm-project/vllm/issues/36010) | [Bug]: Qwen/Qwen3.5-27B Batch Inference very slow / not working | 2026-03-04 | 24 | bug, unstale |
| [19668](https://github.com/vllm-project/vllm/issues/19668) | [Bug]: vllm, EngineCore encountered a fatal error TimeoutError | 2025-06-15 | 28 | bug, structured-output, stale |
| [13941](https://github.com/vllm-project/vllm/issues/13941) | [Bug]: wake up OOM (72B model in 8*A800(40G)) | 2025-02-27 | 27 | bug, stale |

### feature（42）

| # | 标题 | 创建日期 | 评论 | 标签 |
| ---: | --- | --- | ---: | --- |
| [72686](https://github.com/vllm-project/vllm/issues/72686) | [Feature]: Accept zstd- and Brotli-compressed JSON request bodies | 2026-12-08 | 0 | — |
| [72483](https://github.com/vllm-project/vllm/issues/72483) | [Feature]: One-shot RoCE collectives for tensor parallelism across DGX Spark (GB10) nodes | 2026-12-07 | 0 | feature request |
| [71297](https://github.com/vllm-project/vllm/issues/71297) | [Feature]: serve a LoRA adapter under several names, like the base model | 2026-12-02 | 1 | feature request |
| [70306](https://github.com/vllm-project/vllm/issues/70306) | [Feature]: Disk-backed Engram tables for HY4 Flash | 2026-11-27 | 0 | — |
| [70168](https://github.com/vllm-project/vllm/issues/70168) | [Feature]: Support greedy token parity for GLM-5.3-Flash DFlash2 on GB10 | 2026-11-26 | 0 | quantization, glm |
| [69281](https://github.com/vllm-project/vllm/issues/69281) | [Feature] Inkling 2 Mini on Ampere (A100 / RTX 3090) using NVFP4 + FP8 Marlin weight-only paths | 2026-11-22 | 0 | inkling |
| [68069](https://github.com/vllm-project/vllm/issues/68069) | [Feature]: vllm prefetch plugin hook independently to accelerate model loading, 2.x faster than none prefetch, 1.x faster than inside prefetch | 2026-11-17 | 1 | feature request |
| [67929](https://github.com/vllm-project/vllm/issues/67929) | [Feature]: EPLB and beyond | 2026-11-16 | 0 | feature request |
| [67478](https://github.com/vllm-project/vllm/issues/67478) | [Feature]: Bound the lifetime of per-name LoRA locks in serving | 2026-11-13 | 2 | feature request |
| [67231](https://github.com/vllm-project/vllm/issues/67231) | [Feature]:  Support Hugging Face Tokenizers v1 | 2026-11-12 | 0 | feature request |
| [66915](https://github.com/vllm-project/vllm/issues/66915) | [Feature]: AMD Ryzen AI Halo aka strix halo vLLM upstream CI | 2026-11-11 | 3 | feature request, rocm |
| [66727](https://github.com/vllm-project/vllm/issues/66727) | [Feature]: Release whl for torch 2.15.0 and cu134 | 2026-11-10 | 2 | feature request |
| [66301](https://github.com/vllm-project/vllm/issues/66301) | [Feature]: Deploying vLLM with Ray on SLURM-based university HPC clusters | 2026-11-07 | 0 | feature request |
| [66023](https://github.com/vllm-project/vllm/issues/66023) | [Feature]: Tighter integration with Compressed-Tensors by consolidating and converting targets to vLLM | 2026-11-06 | 1 | feature request |
| [65424](https://github.com/vllm-project/vllm/issues/65424) | [Feature]: Add opt-in in-flight request deduplication for chat completions | 2026-11-03 | 5 | feature request |
| [64713](https://github.com/vllm-project/vllm/issues/64713) | [Feature]: Add an NVIDIA RTX PRO 6000 Blackwell deployment recipe for DeepSeek-V4-Flash-Vision-Exp | 2026-10-30 | 0 | feature request, deepseek, nvidia, DSv4 |
| [64523](https://github.com/vllm-project/vllm/issues/64523) | [Feature]: Release-tagged ROCm 10 images for vllm/vllm-openai-rocm | 2026-10-29 | 2 | rocm |
| [64192](https://github.com/vllm-project/vllm/issues/64192) | [Feature]: Add an NVIDIA RTX PRO 6000 Blackwell  deployment recipe for DeepSeek-V4.1-Flash | 2026-10-28 | 0 | feature request, deepseek, nvidia, DSv4.1 |
| [63968](https://github.com/vllm-project/vllm/issues/63968) | [Feature] Per-request KV block visibility (deny list) for role-scoped RAG | 2026-10-27 | 2 | — |
| [61008](https://github.com/vllm-project/vllm/issues/61008) | [Feature]: Add built-in support for TriAttention | 2026-10-10 | 0 | feature request |
| [59498](https://github.com/vllm-project/vllm/issues/59498) | [Feature]: Route FlashInfer sparse-MLA decode autotune through the PP-aware tuning group and cache | 2026-09-30 | 0 | — |
| [58951](https://github.com/vllm-project/vllm/issues/58951) | [Feature]: Support /v1/systemone endpoint for models like convaiinnovations/laya | 2026-09-28 | 3 | feature request |
| [58171](https://github.com/vllm-project/vllm/issues/58171) | [Feature]: Add a built-in JSON logging formatter | 2026-09-22 | 1 | — |
| [57608](https://github.com/vllm-project/vllm/issues/57608) | [Feature][Spec Decode]: host-context hook between draft proposal and verify for out-of-graph per-layer caches | 2026-09-18 | 0 | — |
| [56847](https://github.com/vllm-project/vllm/issues/56847) | [Feature]: Add decode-priority prefill cadence for single-node decode ITL | 2026-09-14 | 0 | feature request |
| [54829](https://github.com/vllm-project/vllm/issues/54829) | [Feature][Frontend] Report time to first content token in per-request metrics | 2026-09-01 | 0 | tool-calling |
| [54536](https://github.com/vllm-project/vllm/issues/54536) | [Feature][KV-offloading]: Host-staged RDMA for MooncakeStoreConnector requester-only ranks | 2026-08-31 | 1 | stale |
| [54207](https://github.com/vllm-project/vllm/issues/54207) | [Feature]: Add explicit cache IDs for reusable multimodal and inference state | 2026-08-28 | 0 | feature request, multi-modality |
| [54082](https://github.com/vllm-project/vllm/issues/54082) | [Feature]: Entropy-Gated Dynamic Speculative Decoding (Dynamic k in {0, K}) via Real-Time Shannon Hysteresis | 2026-08-27 | 3 | feature request, speculative-decoding |
| [52793](https://github.com/vllm-project/vllm/issues/52793) | [Feature][ROCm] Per-layer-type KV-scale calibration for hybrid models — calibrate full-attention layers only, skip recurrent layers (unblocks fp8 KV on GDN/KimiLinear hybrids) | 2026-08-18 | 2 | rocm, stale, kimi |
| [52181](https://github.com/vllm-project/vllm/issues/52181) | [Feature]: FA2 is only supported on devices with compute capability >= 8 | 2026-08-13 | 6 | feature request, stale, quantization |
| [51929](https://github.com/vllm-project/vllm/issues/51929) | [Feature]: Built-in watermarking support for EU AI Act Article 50(2) | 2026-08-12 | 3 | stale |
| [49973](https://github.com/vllm-project/vllm/issues/49973) | [Feature]: Support ubuntu 26.04 runtime container | 2026-07-27 | 2 | feature request, unstale |
| [49630](https://github.com/vllm-project/vllm/issues/49630) | [Feature]: Integration of HieraSparse N:M Semi-Structured Sparse KV Cache Attention | 2026-07-23 | 1 | feature request, stale |
| [47244](https://github.com/vllm-project/vllm/issues/47244) | [Feature]: Support for Keye-VL-2.0-30B-A3B | 2026-07-01 | 4 | feature request, unstale |
| [45315](https://github.com/vllm-project/vllm/issues/45315) | [Feature]: Simplify ROCm whl installation by removing libmpi_cxx dependency | 2026-06-11 | 3 | feature request, rocm, stale |
| [42840](https://github.com/vllm-project/vllm/issues/42840) | [Feature]: shuffle safetensor weight files | 2026-05-16 | 1 | feature request, stale |
| [42487](https://github.com/vllm-project/vllm/issues/42487) | [Feature]: Interrupt Reasoning on Pattern | 2026-05-13 | 1 | feature request, tool-calling |
| [38923](https://github.com/vllm-project/vllm/issues/38923) | [Feature]: Built-in request multiplexer to let `vllm serve` use all available GPUs without external proxies | 2026-04-03 | 3 | feature request, stale |
| [33263](https://github.com/vllm-project/vllm/issues/33263) | [Feature]: Prevent overallocation of kv-cache | 2026-01-28 | 6 | feature request, stale |
| [33089](https://github.com/vllm-project/vllm/issues/33089) | [Feature]: Support multi-turn conversation for OpenAI Response API | 2026-01-26 | 16 | feature request, unstale |
| [4838](https://github.com/vllm-project/vllm/issues/4838) | [Feature]: Build and publish Neuron docker image | 2024-05-15 | 5 | feature request, keep-open |

### rfc（16）

| # | 标题 | 创建日期 | 评论 | 标签 |
| ---: | --- | --- | ---: | --- |
| [72414](https://github.com/vllm-project/vllm/issues/72414) | [RFC]: NixlConnector — bound prefiller KV pinning so one backed-up decoder cannot stall a shared prefiller | 2026-12-07 | 2 | — |
| [71430](https://github.com/vllm-project/vllm/issues/71430) | [RFC]: [CPU] Inkling 2 Mini on Xeon (AMX): is an inkling2/cpu/ backend wanted, and what first? | 2026-12-02 | 2 | quantization, inkling |
| [70013](https://github.com/vllm-project/vllm/issues/70013) | [RFC]: Extend automatic NUMA binding to additional accelerator platforms | 2026-11-26 | 0 | RFC |
| [68079](https://github.com/vllm-project/vllm/issues/68079) | [RFC]: Keep agent KV in the CPU offload tier across tool calls, using client hints | 2026-11-17 | 0 | RFC, tool-calling |
| [65813](https://github.com/vllm-project/vllm/issues/65813) | [RFC]: Add a Tree Speculative Decoding Framework | 2026-11-05 | 1 | speculative-decoding |
| [64508](https://github.com/vllm-project/vllm/issues/64508) | [RFC]: Checkpoint-internal paging for hybrid recurrent state | 2026-10-29 | 1 | RFC, quantization |
| [64380](https://github.com/vllm-project/vllm/issues/64380) | [RFC]: R3 delivery protocol: keys, sharing scope, write/read/release contract | 2026-10-28 | 0 | RFC |
| [64150](https://github.com/vllm-project/vllm/issues/64150) | [RFC]: Pluggable KV cache eviction policy for hybrid models | 2026-10-27 | 2 | — |
| [60932](https://github.com/vllm-project/vllm/issues/60932) | [RFC]: Peer-device expert tier: run a subset of routed experts on a second GPU in the same host (out-of-tree plugin first, then a small seam in RoutedExperts) | 2026-10-10 | 1 | — |
| [57566](https://github.com/vllm-project/vllm/issues/57566) | [RFC]: Stable, versioned plugin contract for out-of-tree attention backends + custom KV-cache specs | 2026-09-18 | 0 | RFC |
| [56123](https://github.com/vllm-project/vllm/issues/56123) | [RFC]: P/D transfer contract across different parallel layouts with cp interleave size | 2026-09-09 | 0 | kv-connector, quantization |
| [53703](https://github.com/vllm-project/vllm/issues/53703) | [RFC]: Progressive block handoff for NIXL Push | 2026-08-25 | 1 | RFC, stale, kv-connector |
| [53684](https://github.com/vllm-project/vllm/issues/53684) | [RFC]: Allow the DSA Indexer to Use Context Parallelism Independently | 2026-08-25 | 3 | RFC |
| [53371](https://github.com/vllm-project/vllm/issues/53371) | [RFC]: Optimization: Take over a partial-hit block instead of CoW copy when ref_cnt == 1 | 2026-08-22 | 2 | RFC, stale |
| [19038](https://github.com/vllm-project/vllm/issues/19038) | [RFC]: Prefill-only optimizations for PD disaggregation in vLLM | 2025-06-02 | 12 | RFC, keep-open |
| [8913](https://github.com/vllm-project/vllm/issues/8913) | [RFC]: QuantizationConfig and QuantizeMethodBase Refactor for Simplifying Kernel Integrations | 2024-09-27 | 9 | RFC, keep-open, unstale |

### performance（14）

| # | 标题 | 创建日期 | 评论 | 标签 |
| ---: | --- | --- | ---: | --- |
| [67462](https://github.com/vllm-project/vllm/issues/67462) | [Performance]: [V1] [Performance Benchmark] Find benchmark setups that can test the effectiveness of combining all different optimizations. | 2026-11-13 | 0 | performance |
| [67110](https://github.com/vllm-project/vllm/issues/67110) | [ROCm][Performance] `wvSplitK` skinny GEMM is 3 to 8x slower than hipBLASLt at 3 and 5 activation rows on gfx90a (MI250X); decode at 5 concurrent requests is 14% slower than with `VLLM_ROCM_USE_SKINNY_GEMM=0` | 2026-11-11 | 2 | rocm |
| [61289](https://github.com/vllm-project/vllm/issues/61289) | [Performance]: Cold start on a fresh H100: -42.5% TTFT with overlapped weight staging and AOT reuse (Qwen3-8B-AWQ) | 2026-10-12 | 0 | — |
| [58233](https://github.com/vllm-project/vllm/issues/58233) | [Performance]: 【求助】8卡H200跑DeepSeek-V4.1-Flash，并发才8就慢成狗，首字等好几分钟，有没有大佬遇到过？ | 2026-09-23 | 6 | performance, deepseek, DSv4.1 |
| [56975](https://github.com/vllm-project/vllm/issues/56975) | [Performance] GLM-5.3-Flash on 4x GB200 TP4: p99 ITL 15-20x SGLang's at c>=32; prefill-containing steps run outside CUDA graphs; raising --max-cudagraph-capture-size to the chunk size cuts the tail by about half (data) | 2026-09-15 | 1 | glm |
| [53472](https://github.com/vllm-project/vllm/issues/53472) | [Performance]: v0.23→v0.26: ~20% decode ITL regression on non-gated (relu2) BF16 MoE (SM100) — TRTLLM-gen backend swap (#43853) adds per-call host cost; --moe-backend flashinfer_cutlass recovers ~90% | 2026-08-23 | 2 | — |
| [53216](https://github.com/vllm-project/vllm/issues/53216) | [Performance]: Best practices for preventing GPU OOM in production | 2026-08-21 | 1 | performance |
| [51853](https://github.com/vllm-project/vllm/issues/51853) | [Performance]: Erratic/poor DeepSeek V4 Pro MTP results on MI325X (gfx942) — ROCm kernels untuned | 2026-08-11 | 6 | rocm, stale |
| [51197](https://github.com/vllm-project/vllm/issues/51197) | [Performance]: Qwen3.6-35B-A3B (Qwen3_5MoeForConditionalGeneration) BF16 GDN backbone isn't quantized — ~80% of per-step reads, caps decode | 2026-08-05 | 2 | stale, quantization |
| [47602](https://github.com/vllm-project/vllm/issues/47602) | [Performance]: Native MTP draft acceptance rate decays with total context length (Qwen3.6-27B, in-range context, no --hf-overrides) | 2026-07-04 | 2 | stale |
| [47425](https://github.com/vllm-project/vllm/issues/47425) | [Performance]: Logprob divergence between vLLM and transformers on a fine-tuned Qwen3.5-VL mobile-use model | 2026-07-02 | 2 | performance, stale |
| [45709](https://github.com/vllm-project/vllm/issues/45709) | [Performance]: TTFT of graph mode is about 25% worse than that of eager mode. | 2026-06-15 | 9 | performance |
| [42058](https://github.com/vllm-project/vllm/issues/42058) | [Performance]: Quantized KV Cache Throughput/TTFT/TPOT slower? | 2026-05-08 | 5 | performance, stale |
| [39680](https://github.com/vllm-project/vllm/issues/39680) | [Performance]: Qwen3.5 with mtp is slower than without | 2026-04-13 | 7 | performance, stale |

### perf（3）

| # | 标题 | 创建日期 | 评论 | 标签 |
| ---: | --- | --- | ---: | --- |
| [59560](https://github.com/vllm-project/vllm/issues/59560) | [ROCm][Perf]: Tune FP8 Gemma4 MLP gate-up and down projs for prefills on gfx942 | 2026-10-01 | 1 | feature request, rocm |
| [59022](https://github.com/vllm-project/vllm/issues/59022) | [ROCm][Perf] Fold Q fp8 quantization into QkNormRopeKvCacheFusionPass (drop per-layer scaled_quant) | 2026-09-28 | 2 | rocm, quantization |
| [54677](https://github.com/vllm-project/vllm/issues/54677) | [Perf]: DeepSeek-V4-Flash TP4 on 4xH800: v0.28.0 needs ~4 GiB/GPU more non-KV memory than v0.26.0; my earlier TTFT-regression claim was caused by VLLM_USE_BREAKABLE_CUDAGRAPH=0 on my side (retracted) | 2026-09-01 | 4 | deepseek, DSv4 |

### other（23）

| # | 标题 | 创建日期 | 评论 | 标签 |
| ---: | --- | --- | ---: | --- |
| [72580](https://github.com/vllm-project/vllm/issues/72580) | Zero-copy substrate for the Python↔C++ tensor seam (measured 27.5× on a 4MB handoff) | 2026-12-07 | 2 | — |
| [71905](https://github.com/vllm-project/vllm/issues/71905) | vLLM ROCm wheel path has no gfx1151: repo.amd.com 403, nightly no rocm flavor | 2026-12-04 | 1 | rocm |
| [71213](https://github.com/vllm-project/vllm/issues/71213) | [XPU] Track Ray release containing ray-project/ray#67732 (Level Zero GPU detection instead of dpctl) | 2026-12-02 | 0 | — |
| [68695](https://github.com/vllm-project/vllm/issues/68695) | DFlash/LiLiCorr speculator CUDA-graph capture segfault on GB10 (sm_121) | 2026-11-19 | 1 | — |
| [66515](https://github.com/vllm-project/vllm/issues/66515) | enable_gqa=True can be 2.59x slower than materializing the KV cache - silent MATH-backend fallback at decode | 2026-11-09 | 1 | performance |
| [65312](https://github.com/vllm-project/vllm/issues/65312) | High-concurrency MTP on GLM-5.3 (H20 x8, batch 256): static K loses 10x; per-batch-size K table recovers it | 2026-11-03 | 0 | glm |
| [64307](https://github.com/vllm-project/vllm/issues/64307) | Proposal: packed KV-cache block stride for unequal per-group page sizes (1.7366x planner, byte-identical tokens) | 2026-10-28 | 0 | kimi |
| [63000](https://github.com/vllm-project/vllm/issues/63000) | Question: long-context generation stops mid-sentence with finish_reason=stop (final token = <\|im_end\|>) on Qwen3.8-27B with fp8 KV cache | 2026-10-21 | 1 | quantization |
| [62083](https://github.com/vllm-project/vllm/issues/62083) | [RFC / Research Showcase] SPICY-KV: 28.6x–50x Pre-RoPE Algebraic Multigrid KV Compression + 4-Byte Subgrid Variance Calibration (91.7%–100% RULER Recall on DeepSeek-R1 7B & 1.5B) | 2026-10-16 | 0 | RFC, deepseek |
| [61233](https://github.com/vllm-project/vllm/issues/61233) | [MRV2][spec-decode] Full-graph replay with >=2 concurrent sequences kills the engine on SM75; logits also diverge from PIECEWISE | 2026-10-12 | 4 | — |
| [60551](https://github.com/vllm-project/vllm/issues/60551) | External speculators (DSpark Qwen3 draft, DFlash2) crash with kv_cache_dtype=nvfp4_ds_mla on GLM-5.3 NVFP4: draft-model code assumes split k/v | 2026-10-08 | 0 | glm |
| [58616](https://github.com/vllm-project/vllm/issues/58616) | vllm serve segfaults deterministically right after weight loading (single L4 GPU, V1 engine) — only avoided by VLLM_TRACE_FUNCTION=1 | 2026-09-24 | 2 | — |
| [57755](https://github.com/vllm-project/vllm/issues/57755) | Title | 2026-09-20 | 2 | — |
| [57031](https://github.com/vllm-project/vllm/issues/57031) | 1M-context models on MRV2: `warmup_kernels()` dummy-execute leaves the engine dead at startup/capture on ROCm — skipping that call is the only thing that fixed it for us | 2026-09-15 | 1 | rocm |
| [56180](https://github.com/vllm-project/vllm/issues/56180) | Failed: Cuda error /workspace/csrc/custom_all_reduce.cuh:164 'invalid argument' | 2026-09-10 | 2 | bug, quantization |
| [56064](https://github.com/vllm-project/vllm/issues/56064) | [SM121 / GB10 (DGX Spark)] `moe_wna16_marlin_gemm` no-split-K (data-parallel) path: CUDA illegal memory access at M=256 — clean for M≤128; default split-K path clean at M=256 | 2026-09-09 | 2 | — |
| [56009](https://github.com/vllm-project/vllm/issues/56009) | Possible response/request cross-talk: distinct non-overlapping requests return mismatched application binding values | 2026-09-09 | 0 | — |
| [53157](https://github.com/vllm-project/vllm/issues/53157) | vLLM v0.26.0 + Ray TP8: intermittent wedge, `RayWorkerProc rank=[0] died unexpectedly` after `shm_broadcast` block starvation; API stays up but generation is dead | 2026-08-20 | 5 | stale |
| [52820](https://github.com/vllm-project/vllm/issues/52820) | Scheduler.schedule() is the most complex function in the codebase (complexity 136, 841 lines) | 2026-08-18 | 1 | usage, stale |
| [52359](https://github.com/vllm-project/vllm/issues/52359) | [Refactor] Refactor EPD | 2026-08-14 | 2 | feature request, stale |
| [41902](https://github.com/vllm-project/vllm/issues/41902) | Bug report: vLLM gpt-oss-120b returns content=null, reasoning=null with completion_tokens > 0 | 2026-05-07 | 3 | bug, tool-calling |
| [37558](https://github.com/vllm-project/vllm/issues/37558) | “vLLM-deployed Qwen3.5 with Reasoning Parser Shows Empty reasoningContent in Spring AI OpenAI Model” | 2026-03-19 | 5 | bug, tool-calling |
| [34090](https://github.com/vllm-project/vllm/issues/34090) | what am I doing wrong ? libmpi_cxx.so.40: cannot open shared object file: No such file or directory | 2026-02-08 | 11 | usage |

### usage（12）

| # | 标题 | 创建日期 | 评论 | 标签 |
| ---: | --- | --- | ---: | --- |
| [67968](https://github.com/vllm-project/vllm/issues/67968) | [Usage]: Whisper large-v3, lower concurrent transcription throughput on H100 than A100 80GB | 2026-11-16 | 1 | usage |
| [62586](https://github.com/vllm-project/vllm/issues/62586) | [Usage]: cu129-nightly | 2026-10-20 | 0 | usage |
| [60884](https://github.com/vllm-project/vllm/issues/60884) | [Usage]: | 2026-10-09 | 1 | usage |
| [60599](https://github.com/vllm-project/vllm/issues/60599) | [Usage]: Recommended way to serve multiple models (e.g. embedding) on a single GPU | 2026-10-08 | 8 | usage |
| [54947](https://github.com/vllm-project/vllm/issues/54947) | [Usage]: vLLM did not stop generating tokens | 2026-09-02 | 2 | usage |
| [54060](https://github.com/vllm-project/vllm/issues/54060) | [Usage]: Qwen3-Omni-30B-A3B-Instruct input tokens doubled | 2026-08-27 | 1 | usage |
| [52029](https://github.com/vllm-project/vllm/issues/52029) | [Usage]: RuntimeError: Engine core initialization failed. See root cause above. Failed core proc(s): {} | 2026-08-12 | 1 | usage, quantization |
| [49370](https://github.com/vllm-project/vllm/issues/49370) | [Usage]: DeepSeek-V4-Flash on single B300 — auto-enabled VLLM_USE_BREAKABLE_CUDAGRAPH caps throughput (disabling gives ~1.6x); is it safe, and is torch.compile support planned? | 2026-07-21 | 3 | stale |
| [49369](https://github.com/vllm-project/vllm/issues/49369) | [Usage]: DSpark much slower than no-spec on single B300 (DeepSeek-V4-Flash) — config check, or not effective on a saturated batch yet? | 2026-07-21 | 1 | — |
| [48388](https://github.com/vllm-project/vllm/issues/48388) | [Usage]: Unevenly allocate gpu memory | 2026-07-12 | 3 | usage, unstale |
| [46929](https://github.com/vllm-project/vllm/issues/46929) | [Usage]: Serving the model opt Quantized W8A8 | 2026-06-27 | 4 | usage |
| [16722](https://github.com/vllm-project/vllm/issues/16722) | [Usage]: I want to learn a hack method to offload and load vllm internal weights between CPU and GPU | 2025-04-16 | 12 | usage, unstale |

### installation（7）

| # | 标题 | 创建日期 | 评论 | 标签 |
| ---: | --- | --- | ---: | --- |
| [72692](https://github.com/vllm-project/vllm/issues/72692) | [Installation]: vllm 0.34.0 fresh installs fail FlashInfer JIT since nvidia-cuda-nvcc 13.5.79 (humming-kernels 0.1.19 leaves nvcc unpinned) | 2026-12-08 | 1 | nvidia |
| [62844](https://github.com/vllm-project/vllm/issues/62844) | [Installation]: [ROCm] Gemma4 multimodal model fails to start on vLLM 0.32.0 due to excessive video encoder memory reservation (negative KV cache) | 2026-10-21 | 2 | installation, rocm, multi-modality |
| [62842](https://github.com/vllm-project/vllm/issues/62842) | [Installation]: cu129 | 2026-10-21 | 0 | installation |
| [60964](https://github.com/vllm-project/vllm/issues/60964) | [Installation]: | 2026-10-10 | 0 | installation |
| [53890](https://github.com/vllm-project/vllm/issues/53890) | [Installation]: 0.28.0 build error in jetson agx orin 64G jetpack 7.2.1 | 2026-08-26 | 1 | installation, stale |
| [51533](https://github.com/vllm-project/vllm/issues/51533) | [Installation]: Worker processes hang in CPU deadloop after NCCL initialization when loading DeepSeek-V4-Flash-0731 with vLLM V1 engine on H100 | 2026-08-09 | 1 | installation, stale |
| [46277](https://github.com/vllm-project/vllm/issues/46277) | [Installation]: Fans spinning at 100% if no request is being processed on dual ARC B60 XPU setup | 2026-06-21 | 4 | installation, intel-gpu |

### ci（3）

| # | 标题 | 创建日期 | 评论 | 标签 |
| ---: | --- | --- | ---: | --- |
| [58644](https://github.com/vllm-project/vllm/issues/58644) | [CI] test_mtp_sharded_sampling_equivalence diverges intermittently (2 failures on 2026-09-24) | 2026-09-25 | 0 | — |
| [50453](https://github.com/vllm-project/vllm/issues/50453) | [ROCm][CI] AITER MLA Kernel Test Coverage Tracker | 2026-07-30 | 3 | feature request, rocm, stale |
| [43345](https://github.com/vllm-project/vllm/issues/43345) | [CI Failure]: no logical_output_size in CutlassFP8ScaledMMLinearKernel | 2026-05-21 | 2 | unstale, ci-failure |

### tracking（1）

| # | 标题 | 创建日期 | 评论 | 标签 |
| ---: | --- | --- | ---: | --- |
| [72509](https://github.com/vllm-project/vllm/issues/72509) | [Tracking]: DeepSeek-V4.1 disaggregated serving (DEP/PCP Prefill + EP32 Decode) on SM120 with RDMA | 2026-12-07 | 0 | deepseek, kv-connector |

### test（1）

| # | 标题 | 创建日期 | 评论 | 标签 |
| ---: | --- | --- | ---: | --- |
| [72280](https://github.com/vllm-project/vllm/issues/72280) | [Test] Catch sparse MLA chunks sharing a metadata staging pair | 2026-12-06 | 0 | — |

### security（1）

| # | 标题 | 创建日期 | 评论 | 标签 |
| ---: | --- | --- | ---: | --- |
| [71600](https://github.com/vllm-project/vllm/issues/71600) | [Security] Request remediation and release timeline for 26 Snyk findings in vLLM 0.34.0 | 2026-12-03 | 0 | bug |

### docs（1）

| # | 标题 | 创建日期 | 评论 | 标签 |
| ---: | --- | --- | ---: | --- |
| [71465](https://github.com/vllm-project/vllm/issues/71465) | Ripple-65B-Preview [Docs] Feedback for `/en/latest/design/plugin_system/` | 2026-12-03 | 0 | documentation |

### benchmark（1）

| # | 标题 | 创建日期 | 评论 | 标签 |
| ---: | --- | --- | ---: | --- |
| [68877](https://github.com/vllm-project/vllm/issues/68877) | [Benchmark] Qwen3.8-27B-FP8 at 256K on one RTX 4090 48GB: 18-batch code review — vLLM 0.34.0 vs FastLLM 1.9.2 / SGLang 0.5.23 / llama.cpp b12498 | 2026-11-20 | 0 | llama |

### build（1）

| # | 标题 | 创建日期 | 评论 | 标签 |
| ---: | --- | --- | ---: | --- |
| [42431](https://github.com/vllm-project/vllm/issues/42431) | [Build] DeepGEMM wheel integration: planned cleanups | 2026-05-12 | 0 | feature request, keep-open |

## 6. 使用建议与合规提醒

- 每个 `patch_*.patch` 都是相对 `main` @ `d81a40fe` 的独立 unified diff，可用 `git apply` 应用。
- `pr_description_*.md` 已按 vllm 的 PR 模板（Motivation / Modifications / Result）编写，并包含 AI 使用声明与重复 PR 检查说明。
- vLLM 的贡献政策要求 **人类提交者理解并逐行审查改动**，并亲自运行相关测试；纯 agent PR 不被允许。请在提交前运行每个 PR 描述中列出的测试命令，并在 PR 中粘贴真实输出。
- 提交使用 DCO sign-off：`git commit -s -m "..."`；PR 描述中的测试结果需要替换为你本机/CI 的真实结果。
- 对于 #72686，新增了 `zstandard`/`brotli` 两个运行时依赖，建议先在 issue 中询问 maintainer 是否接受新增依赖，再提交 PR。
