# AGENTS.md — open-source-contribution

## 项目定位

- 仓库：`/workspace/open-source-contribution`
- 远程：`https://github.com/dragonxia-ctrl/open-source-contribution.git`
- 用途：用户的开源 PR 工作区。记忆中只记录了 PR 提交规范。

## 当前进度

- 记忆中没有记录当前 PR 编号、分支或待办；**待确认**。
- 磁盘核对（2026-12-13）：当前分支 `main`，工作区干净（`git status --porcelain` 无输出）。
- 子目录 `vllm/` 中已有 `vllm/CLAUDE.md`；不要覆盖或删除它。

## 关键路径

- 仓库根：`/workspace/open-source-contribution`
- 目录：`pytorch/`、`tensorflow/`、`transformers/`、`vllm/`、`semantica/`（记忆未说明各自当前状态）。
- 记忆索引：`~/.claude/projects/-workspace-open-source-contribution/memory/MEMORY.md`
- 记忆文件：`~/.claude/projects/-workspace-open-source-contribution/memory/git-commits-only-user-author.md`

## 提交规则（必须遵守）

- 在用户的 GitHub PR 分支上，author 和 committer 只能是 `dragonxia-ctrl <dragon.xia@hotmail.com>`。
- 不要添加任何 AI/Claude/Anthropic 的 author、co-author、`Co-Authored-By` 或生成署名行。
- 提交前在该 clone 设置：
  - `git config user.name dragonxia-ctrl`
  - `git config user.email dragon.xia@hotmail.com`
- 提交后用 `git log --format=full` 检查 author / committer。
- 原因：用户明确要求所有 PR 提交只显示其本人，不能出现 Claude 署名。

## 下一步

- 记忆未记录具体下一步；**待确认**。开始工作前先问用户当前 PR / 分支目标，不要自行假设。
