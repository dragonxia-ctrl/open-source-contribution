# vLLM #72804 跟进记录

2026-12-15（北京时间） · [PR](https://github.com/vllm-project/vllm/pull/72804) · [提交 b545c63](https://github.com/vllm-project/vllm/pull/72804/commits/b545c63fac1df992fc639e79359eefcc91163821)

[审阅者](https://github.com/vllm-project/vllm/pull/72804#discussion_r4902930712) 指出 Ray 头节点的阻塞步骤占用资源。最新文档已在启动 vLLM 的 srun 中加入 --overlap，与 [Slurm 官方说明](https://slurm.schedmd.com/srun.html#OPT_overlap) 一致。[作者已回复](https://github.com/vllm-project/vllm/pull/72804#discussion_r4903724001)。

本次从当前提交的文档提取示例，重新通过 bash -n 和模拟双节点命令参数测试。去掉 --overlap 的对照脚本如预期未通过。模拟测试只校验命令构造，没有运行真实 Slurm、Ray 或 GPU 服务，也未验证端口可达性。

已通过 GitHub 将该线程标为已解决。回查 1 个线程已解决、0 个未解决，PR 开放，检查汇总 SUCCESS，无合并冲突，仍需审阅批准。未另发评论、推送或合并。下一步等待维护者审阅。本次未设置后台定时任务。
