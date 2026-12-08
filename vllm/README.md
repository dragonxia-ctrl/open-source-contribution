# vLLM 贡献材料索引

本目录包含：

| 文件 | 内容 |
| --- | --- |
| `vllm_open_issues_report.md` | vLLM open issue 筛选报告（含完整 286 条列表与 Top 5） |
| `patch_<issue>.patch` | 相对 `vllm-project/vllm` main `d81a40fe` 的 unified diff |
| `pr_description_<issue>.md` | 对应 issue 的 PR 描述（vLLM 模板格式） |

## Top 5

| Issue | 主题 | Patch | PR 描述 |
| ---: | --- | --- | --- |
| [#72735](https://github.com/vllm-project/vllm/issues/72735) | Cohere `/v2/embed` 混合批次计费 | `patch_72735.patch` | `pr_description_72735.md` |
| [#70055](https://github.com/vllm-project/vllm/issues/70055) | HiSparse 中止后的迟到 ACK | `patch_70055.patch` | `pr_description_70055.md` |
| [#72686](https://github.com/vllm-project/vllm/issues/72686) | zstd/Brotli 请求体解压 | `patch_72686.patch` | `pr_description_72686.md` |
| [#49973](https://github.com/vllm-project/vllm/issues/49973) | Ubuntu 26.04 运行时镜像 | `patch_49973.patch` | `pr_description_49973.md` |
| [#66301](https://github.com/vllm-project/vllm/issues/66301) | SLURM + Ray 部署文档 | `patch_66301.patch` | `pr_description_66301.md` |

已排除：`#64972`、`#53030`、`#65440`（用户确认已有 PR/修改）；`#57853`（open PR #57854）；`#61169`（open PR #61512）。

## 已推送分支

Fork `dragonxia-ctrl/vllm` 已同步到 upstream `main` @ `dc0702a`，每个补丁对应一个分支：

| Issue | 分支 | 提交 |
| ---: | --- | --- |
| #72735 | `fix/72735-cohere-embed-billing` | `5f0fe02` |
| #70055 | `fix/70055-hisparse-late-ack` | `d0e380b` |
| #72686 | `feat/72686-request-body-decompression` | `1800d52` |
| #49973 | `feat/49973-ubuntu-2604-image` | `4db9987` |
| #66301 | `docs/66301-slurm-ray-deployment` | `e3062ab` |

向 upstream 创建 PR 的 compare 链接：

- #72735: https://github.com/vllm-project/vllm/compare/main...dragonxia-ctrl:vllm:fix/72735-cohere-embed-billing?expand=1
- #70055: https://github.com/vllm-project/vllm/compare/main...dragonxia-ctrl:vllm:fix/70055-hisparse-late-ack?expand=1
- #72686: https://github.com/vllm-project/vllm/compare/main...dragonxia-ctrl:vllm:feat/72686-request-body-decompression?expand=1
- #49973: https://github.com/vllm-project/vllm/compare/main...dragonxia-ctrl:vllm:feat/49973-ubuntu-2604-image?expand=1
- #66301: https://github.com/vllm-project/vllm/compare/main...dragonxia-ctrl:vllm:docs/66301-slurm-ray-deployment?expand=1

## 应用补丁

```bash
git clone https://github.com/vllm-project/vllm.git
cd vllm
git checkout d81a40fe7403d8d8a04dc5d1d08df4c6c5e1eb24

git apply /path/to/patch_72735.patch
# 或者先检查：
git apply --check /path/to/patch_72735.patch
```

每个补丁相互独立，请分别从干净的 `main` 应用。

## 提交前必须完成

vLLM 贡献政策要求 **人类提交者理解并逐行审查改动**，亲自运行测试，并能为其辩护。纯 agent PR 会被拒绝。

1. 重新搜索 open issue / PR，确认没有重复（GitHub 状态会变化）。
2. 按 `pr_description_<issue>.md` 中的命令运行测试，把真实的 pytest 输出粘贴到 PR 的 Result 部分。
3. 使用 DCO sign-off 提交：

   ```bash
   git commit -s -m "Fix ..."
   ```

4. 运行 `pre-commit run`。
5. 对于 #72686，新增了 `zstandard`/`brotli` 依赖，建议先在 issue 中询问 maintainer 是否接受，再提交 PR。

> 说明：本次补丁在缺少 PyTorch/GPU 的环境中生成，只做了 Python 语法检查和 `git apply --check`，未执行 pytest。请以你本机/CI 的真实结果为准。
