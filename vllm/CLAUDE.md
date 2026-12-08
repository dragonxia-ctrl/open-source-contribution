# Claude 会话启动说明

本目录是 vLLM 开源贡献工作的状态快照（2026-12-08）。开始新会话时：

1. 先读 `STATE.md`，它包含 5 个 draft PR、分支 SHA、测试结果、CI 状态和下一步。
2. 运行环境检查：

   ```bash
   bash restore_state.sh --check
   ```

   如果 `/tmp/vllm_fork` 或 `/tmp/vllm_test_venv` 不存在（机器重启后 `/tmp` 会被清空），运行：

   ```bash
   bash restore_state.sh --rebuild
   ```

3. 如需查询 PR 最新状态：

   ```bash
   bash restore_state.sh --check --online
   ```

## 当前工作约束

- 五个 PR（#72800–#72804）仍是 **draft**。不要自动标记 ready；vLLM 要求人类提交者逐行复核、复现测试并能为其辩护。
- 测试只覆盖 CPU 路径：#72735、#70055、#72686 已跑 pytest；#49973 的 Docker 构建和 #66301 的 `mkdocs build --strict` 尚未运行。
- 不要打印、复制或提交 `~/.git-credentials` 中的 GitHub token。
- 不要在这个目录直接运行 `python -c 'import vllm'`：本目录是文档/补丁目录，不是 vLLM 源码树。所有测试从 `/tmp/vllm_fork` 运行。
- 修改 PR 前先检查是否有新的 reviewer 评论、CI 失败或合并冲突；不要 force-push 已有人审查的分支。

## 参考

- `STATE.md` — 完整状态
- `state.json` — 机器可读快照
- `README.md` — 补丁索引与应用说明
- `vllm_open_issues_report.md` — issue 筛选报告
