# vLLM 指派申请记录

2026-12-15 · GitHub 账号 dragonxia-ctrl · 时间为北京时间

从 [候选快照](awaiting_permission.md) 中选取三项。发布前均开放、无指派，未发现关联 PR 或其他认领。前两项只有机器人通知，#74215 无评论。下文是已发布的原文。三条均已从 GitHub 回读确认，回读时尚未指派。当前环境无可用 GPU，尚未执行内核测试。

## [#74395](https://github.com/vllm-project/vllm/issues/74395) · MHC RMSNorm 行偏移

[已发布的评论](https://github.com/vllm-project/vllm/issues/74395#issuecomment-7720340333) · 09:47:29 · 等待指派

> I'd be interested in working on this. In `_rmsnorm_nw_kernel`, both the input load and the output store use the same `row` index. I'd widen it to `tl.int64` before either multiplication and add a regression test for offsets crossing the 2³¹-element boundary. Could you assign this issue to me if it's still available?

## [#74426](https://github.com/vllm-project/vllm/issues/74426) · MiniMax-M3 SwiGLU 行偏移

[已发布的评论](https://github.com/vllm-project/vllm/issues/74426#issuecomment-7720368072) · 09:48:56 · 等待指派

> Thanks for the detailed repro! I'd like to take this on if it's still available. My plan is to use a 64-bit row index in `_swiglu_oai_kernel` and compare the fused output with the PyTorch reference for rows on both sides of the overflow boundary. Could you assign this to me?

## [#74215](https://github.com/vllm-project/vllm/issues/74215) · GPTQ 参数校验

[已发布的评论](https://github.com/vllm-project/vllm/issues/74215#issuecomment-7720418877) · 09:51:36 · 等待指派

> I'd like to work on this if it's still available. I plan to add input validation to `gptq_shuffle` and a regression test that checks that an invalid bit width raises a clear error. Could you assign this issue to me?

