# vLLM 贡献材料索引

本目录包含：

| 文件 | 内容 |
| --- | --- |
| `vllm_open_issues_report.md` | vLLM open issue 筛选报告（含完整 286 条列表与 Top 5） |
| `patch_<issue>.patch` | 相对 `vllm-project/vllm` main `dc0702a` 的 unified diff |
| `pr_description_<issue>.md` | 对应 issue 的 PR 描述（vLLM 模板格式） |
| `STATE.md` | 2026-12-08 状态快照、验证结果与下一步 |
| `state.json` | 机器可读状态快照 |
| `restore_state.sh` | 检查/重建 fork、venv 和 PR 状态 |
| `CLAUDE.md` | 下次 Claude 会话的启动说明 |

## Top 5

| Issue | 主题 | Patch | PR 描述 |
| ---: | --- | --- | --- |
| [#72735](https://github.com/vllm-project/vllm/issues/72735) | Cohere `/v2/embed` 混合批次计费 | `patch_72735.patch` | `pr_description_72735.md` |
| [#70055](https://github.com/vllm-project/vllm/issues/70055) | HiSparse 中止后的迟到 ACK | `patch_70055.patch` | `pr_description_70055.md` |
| [#72686](https://github.com/vllm-project/vllm/issues/72686) | zstd/Brotli 请求体解压 | `patch_72686.patch` | `pr_description_72686.md` |
| [#49973](https://github.com/vllm-project/vllm/issues/49973) | Ubuntu 26.04 运行时镜像 | `patch_49973.patch` | `pr_description_49973.md` |
| [#66301](https://github.com/vllm-project/vllm/issues/66301) | SLURM + Ray 部署文档 | `patch_66301.patch` | `pr_description_66301.md` |

已排除：`#64972`、`#53030`、`#65440`（用户确认已有 PR/修改）；`#57853`（open PR #57854）；`#61169`（open PR #61512）。

## 已推送分支与 PR

Fork `dragonxia-ctrl/vllm` 已同步到 upstream `main` @ `dc0702a`，每个补丁对应一个分支，并已创建 draft PR：

| Issue | 分支 | 提交 | PR |
| ---: | --- | --- | --- |
| #72735 | `fix/72735-cohere-embed-billing` | `5f0fe02` | [#72800](https://github.com/vllm-project/vllm/pull/72800) |
| #70055 | `fix/70055-hisparse-late-ack` | `136ebe3` | [#72801](https://github.com/vllm-project/vllm/pull/72801) |
| #72686 | `feat/72686-request-body-decompression` | `1800d52` | [#72802](https://github.com/vllm-project/vllm/pull/72802) |
| #49973 | `feat/49973-ubuntu-2604-image` | `4db9987` | [#72803](https://github.com/vllm-project/vllm/pull/72803) |
| #66301 | `docs/66301-slurm-ray-deployment` | `e3062ab` | [#72804](https://github.com/vllm-project/vllm/pull/72804) |

PR 目前均为 **draft**。测试已在 CPU-only 环境运行，真实输出写入各 PR 描述；人工复核 diff、在本机复现测试并确认 CI 通过后，再点 “Ready for review”。

## 恢复工作状态

`STATE.md` 记录了 2026-12-08 的完整状态。重启后 `/tmp` 下的 fork 和 venv 可能被清空：

```bash
cd /workspace/open-source-contribution/vllm

# 只检查，不做修改
bash restore_state.sh --check

# 重建 /tmp/vllm_fork 和 /tmp/vllm_test_venv（需要网络）
bash restore_state.sh --rebuild

# 额外查询五个 PR 的最新状态
bash restore_state.sh --check --online
```

## 应用补丁

```bash
git clone https://github.com/vllm-project/vllm.git
cd vllm
git checkout dc0702a0459636bc09e243e5212f67c8cc707939

git apply /path/to/patch_72735.patch
# 或者先检查：
git apply --check /path/to/patch_72735.patch
```

每个补丁相互独立，请分别从干净的 `main` 应用。

## 提交前必须完成

vLLM 贡献政策要求 **人类提交者理解并逐行审查改动**，亲自运行测试，并能为其辩护。纯 agent PR 会被拒绝。

1. 重新搜索 open issue / PR，确认没有重复（GitHub 状态会变化）。
2. 重新运行 `pr_description_<issue>.md` 中的测试命令，确认 Result 部分记录的真实输出可在你本机复现。
3. 使用 DCO sign-off 提交：

   ```bash
   git commit -s -m "Fix ..."
   ```

4. 运行 `pre-commit run`。
5. 对于 #72686，新增了 `zstandard`/`brotli` 依赖，建议先在 issue 中询问 maintainer 是否接受，再提交 PR。

> 说明：补丁已在 CPU-only 环境（Python 3.11.7、PyTorch 2.14.0+cpu、`VLLM_TARGET_DEVICE=cpu`）完成验证：
> #72735 `77 passed`（新增 3 项全部通过）；#70055 `15 passed, 2 xfailed`（新增 1 项通过）；
> #72686 `9 passed`。#49973 仅做静态校验（`generate_versions_json.py` 无 diff、bake 配置可解析，
> 当前环境无 Docker）；#66301 仅做 Markdown 渲染校验（当前环境未安装 mkdocs）。
> GPU/多卡相关行为仍以 CI 为准。
