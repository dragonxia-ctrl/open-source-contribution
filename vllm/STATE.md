# vLLM 开源贡献 — 状态快照

> 快照时间：2026-12-08T12:17:13Z（CST 2026-12-08 20:17）
> 工作目录：`/workspace/open-source-contribution/vllm`
> 会话记录：`/home/joshua/.claude/projects/-workspace-open-source-contribution-vllm/b0c5a69d-7044-4fdb-8bc4-4c410a6b01aa.jsonl`
> 恢复命令：`bash restore_state.sh --check`；需要重建环境时：`bash restore_state.sh --rebuild`

## 1. 目标

为 vLLM 上游做贡献：从 open、无 assignee、评论中无人认领且无关联 PR 的 issue 中筛选候选，生成报告，并为前 5 个 issue 准备补丁、PR 描述、分支和 draft PR。

当前状态：5 个 draft PR 已创建，3 个代码补丁已在 CPU 环境跑过 pytest，2 个基础设施/文档补丁只做了静态校验。**尚未标记 ready for review。**

## 2. 交付物

| 文件 | 内容 |
| --- | --- |
| `vllm_open_issues_report.md` | issue 筛选报告：扫描 1553 个唯一 issue，最终 286 个符合条件 |
| `patch_<issue>.patch` | 相对 upstream `dc0702a0459636bc09e243e5212f67c8cc707939` 的 unified diff |
| `pr_description_<issue>.md` | 5 个 PR 的描述（vLLM 模板） |
| `README.md` | 索引、分支/PR、补丁应用说明、验证结果 |
| `STATE.md` | 本文件，当前状态快照 |
| `state.json` | 机器可读快照 |
| `restore_state.sh` | 环境检查/重建脚本 |
| `CLAUDE.md` | 下次 Claude 会话启动时读取的说明 |

## 3. 仓库与提交

- 索引仓库：`https://github.com/dragonxia-ctrl/open-source-contribution`
  - 本地根目录：`/workspace/open-source-contribution`
  - 分支：`main`
  - 验证基线提交：`381e3ccbc510054b1f6deeca1fa0a1690e159b09`（本状态文件在基线之后提交；脚本只要求该提交是 HEAD 的祖先）
- vLLM fork：`https://github.com/dragonxia-ctrl/vllm`
  - 本地路径：`/tmp/vllm_fork`（shallow clone，`/tmp` 可能在重启后清空）
  - upstream base：`dc0702a0459636bc09e243e5212f67c8cc707939`
- Git 身份：`dragonxia-ctrl <dragon.xia@hotmail.com>`
- GitHub token：保存在 `~/.git-credentials`；**不要打印、复制到仓库或写入日志**。

### 分支与 PR

| Issue | 分支 | 提交（完整） | PR | 状态 |
| ---: | --- | --- | ---: | --- |
| #72735 | `fix/72735-cohere-embed-billing` | `5f0fe02442eab08c5ca9af45a17150b6a9d0359e` | [#72800](https://github.com/vllm-project/vllm/pull/72800) | draft |
| #70055 | `fix/70055-hisparse-late-ack` | `136ebe3999b228990a72fd7709900f6684c3fac7` | [#72801](https://github.com/vllm-project/vllm/pull/72801) | draft |
| #72686 | `feat/72686-request-body-decompression` | `1800d52ca7138c6e39c6e8288721f46198f6a41e` | [#72802](https://github.com/vllm-project/vllm/pull/72802) | draft |
| #49973 | `feat/49973-ubuntu-2604-image` | `4db9987c593ab1d4fb3e65f0aba1bbe2cb340c99` | [#72803](https://github.com/vllm-project/vllm/pull/72803) | draft |
| #66301 | `docs/66301-slurm-ray-deployment` | `e3062ab4d8b9416f9e168334632b6a2dad5ab49c` | [#72804](https://github.com/vllm-project/vllm/pull/72804) | draft |

五个补丁都在 `dc0702a` 上做过 `git apply --check`，全部通过。

## 4. 验证结果

测试环境：

- Python `3.11.7`
- PyTorch `2.14.0+cpu`（CPU-only）
- pytest `9.2.0`
- vLLM editable install，`VLLM_TARGET_DEVICE=empty`；运行时 `VLLM_TARGET_DEVICE=cpu`
- venv：`/tmp/vllm_test_venv`
- fork：`/tmp/vllm_fork`

| Issue | 命令 | 结果 |
| ---: | --- | --- |
| #72735 | `pytest tests/entrypoints/pooling/embed/test_io_processor.py -q` | `77 passed in 33.37s` |
| #72735 | 同上 `-k CohereBilledUnits -v` | `3 passed, 74 deselected in 1.95s` |
| #70055 | `pytest tests/v1/kv_connector/unit/test_hisparse_connector.py -q` | `15 passed, 2 xfailed in 7.47s`（xfail 为原有） |
| #70055 | 同上 `-k late_import_ack -v` | `1 passed, 16 deselected in 1.05s` |
| #72686 | `pytest tests/entrypoints/serve/middleware/test_request_decompression.py -q` | `9 passed in 4.16s` |

静态校验：

- **#49973**：`python tools/generate_versions_json.py` 退出码 0 且无 diff；`docker/docker-bake.hcl` 可解析，包含 `test-ubuntu2604` 和 `openai-ubuntu2604`；当前环境没有 Docker，**未执行镜像构建**。
- **#66301**：`docs/deployment/slurm.md` 可被 Python-Markdown 渲染，5 个 fenced code block，无内部相对链接；当前环境未安装 mkdocs，**未执行 `mkdocs build --strict`**。
- 没有 GPU/多卡环境，NCCL、Ray、CUDA 路径以 CI/实际集群为准。

## 5. CI 与评论（快照时）

| PR | DCO | Meta Internal-Only | Summary | CodeRabbit | 人工评论 |
| ---: | --- | --- | --- | --- | --- |
| #72800 | success | success | success | skipped | 0 |
| #72801 | success | success | success | skipped | 0 |
| #72802 | success | success | success | skipped | 0 |
| #72803 | success | success | success | skipped | 0（仅 mergify 文档预览） |
| #72804 | success | success | success | skipped | 0（仅 mergify 文档预览） |

`mergify[bot]` 在 #72803/#72804 留言的是 Read the Docs 预览链接：
`https://vllm--72803.org.readthedocs.build/en/72803/` 和 `https://vllm--72804.org.readthedocs.build/en/72804/`。

## 6. Issue 筛选与排除

- 扫描：1553 个唯一 issue，1347 条评论记录，402 个通过正文/评论认领过滤；其中 116 个有 open linked PR，最终 **286 个**符合条件。
- 用户确认排除：
  - `#64972`：已有人提 PR
  - `#53030`：已有修改
  - `#65440`：已有人提 PR
- 时间线复查排除：
  - `#57853`：已有 open PR #57854
  - `#61169`：已有 open PR #61512

## 7. 下一步

1. **人工逐行复核 5 个 diff**，并在自己机器上重新运行测试；vLLM 要求人类提交者理解并能辩护每一行改动。
2. **#49973**：在有 Docker 的机器上运行
   ```bash
   docker buildx bake -f docker/docker-bake.hcl test-ubuntu2604
   docker buildx bake -f docker/docker-bake.hcl openai-ubuntu2604
   ```
3. **#66301**：用 Python 3.12 的 docs 工具链运行
   ```bash
   pip install -r requirements/docs.txt
   mkdocs build --strict
   ```
   `requirements/docs.txt` 由 `uv` 按 Python 3.12 生成，当前 3.11 venv 不适合直接安装。
4. 检查五个 PR 是否有新评论、CI 失败或合并冲突。
5. 确认以上都通过后，**再逐个**把 draft 转为 Ready for review；不要批量操作。
6. **#72686** 新增了 `zstandard`/`brotli` 运行时依赖。正式推进前建议先在 issue #72686 询问 maintainer 是否接受依赖和 always-on middleware。
7. 关注 PR 审查节奏；vLLM maintainer 通常不会立即回复 draft PR。

## 8. 约束与提醒

- 不要自动点 “Ready for review”；这是人类提交者的责任。
- 不要 force-push 已有人审查的分支；如需修改，先确认 PR 时间线。
- 不要提交 `~/.git-credentials`、token、`.env` 或任何凭据。
- 不要在 `/workspace/open-source-contribution/vllm` 目录直接 `python -c 'import vllm'`：该目录曾经的空 `__init__.py` 会遮蔽已安装的 vLLM。脚本内的检查会先 `cd /tmp/vllm_fork`。
- `/tmp/vllm_fork` 和 `/tmp/vllm_test_venv` 不是持久存储；重启后运行 `restore_state.sh --rebuild`。
- 本快照之后 GitHub 状态可能变化；以 `restore_state.sh --online` 和 PR 页面为准。

## 9. 恢复

```bash
cd /workspace/open-source-contribution/vllm

# 只检查，不做修改
bash restore_state.sh --check

# 重建 /tmp 下的 fork 和 venv（需要网络；venv 安装耗时较长）
bash restore_state.sh --rebuild

# 额外查询五个 PR 的 GitHub 状态（需要 ~/.git-credentials）
bash restore_state.sh --online
```

`CLAUDE.md` 已写明：下次在本目录启动 Claude 时，先读本文件并运行 `bash restore_state.sh --check`。
