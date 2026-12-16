# SWE-bench 可贡献议题筛选

2026-12-16 北京时间。优先讨论 [#701](https://github.com/SWE-bench/SWE-bench/issues/701) 的评分边界。如果希望先做小改动，可以询问 [#665](https://github.com/SWE-bench/SWE-bench/issues/665) 是否需要补一段报告字段示例。两项均开放、未分配、零评论，未发现同范围开放 PR。维护者尚未明确同意这两项方案。

## #701 评测已记录其他失败，结果仍为已解决

只讨论第一部分。用 [本地脚本](repro_701.py) 在 [main 02e7a74](https://github.com/SWE-bench/SWE-bench/commit/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e) 构造 Jasmine 日志，走 `parse_log_marked`、`get_logs_eval` 和 `get_eval_report`。固定 `FAIL_TO_PASS = ["target"]`，采用 `fail_only`。

| 日志中解析到的失败 | PASS_TO_PASS | 当前 resolved |
|---|---|---|
| 无 | 空 | true |
| target | 空 | false |
| other | other | false |
| other | 空 | true |

后两行使用相同日志和退出码 1。[评分逻辑](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/swebench/harness/grading.py#L221-L247) 只遍历已列出的测试。由于无法从一次失败推断它是否为新增回归，建议先询问是否有可用的基线失败列表，或是否接受在报告中单列未匹配的失败并保留原分数。

[PR #718](https://github.com/SWE-bench/SWE-bench/pull/718) 提到了本议题，但明确排除了已解析出失败名称的场景。[#690](https://github.com/SWE-bench/SWE-bench/pull/690) 也处理空结果。此处未验证图片、数据集覆盖率或真实任务分数。

## #665 为评测报告补充 JSON 示例

[现有指南](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/docs/guides/evaluation.md#L153-L170) 已解释环境问题和原因不明的失败都会计入原有统计。[报告代码](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/swebench/harness/reporting.py#L145-L157) 还输出 `infra_failure_ids`、`ambiguous_failure_ids` 和 `failure_reasons`。可用浏览器启动失败和缺少模块各举一例，展示如何按实例 ID 查询。原帖是咨询，直接提供已有指南也可能满足需求。

## 排除示例

| 议题 | 排除理由 |
|---|---|
| [#738](https://github.com/SWE-bench/SWE-bench/issues/738) 补丁末尾换行 | 已有 [#739](https://github.com/SWE-bench/SWE-bench/pull/739) |
| [#660](https://github.com/SWE-bench/SWE-bench/issues/660) pytest 进度标记 | 评论中已有贡献者完成本地方案 |
| [#681](https://github.com/SWE-bench/SWE-bench/issues/681) pvlib 环境 | 另一个仓库已有 [swe-bench-tasks #30](https://github.com/SWE-bench/swe-bench-tasks/pull/30) |
| [#732](https://github.com/SWE-bench/SWE-bench/issues/732) 旧镜像 | 主要需要官方重新构建和发布镜像 |

## 复核

[筛选快照](issues.csv) 收录 [42 个开放未分配议题](https://github.com/SWE-bench/SWE-bench/issues?q=is%3Aissue+is%3Aopen+no%3Aassignee)。在 47 个开放 PR 的标题和正文中查找编号，21 个议题有提及。CSV 的 `open_pr_number_mentions` 仅表示文本匹配。对入选项另查了正文、评论、关联状态、同题关键词和历史 PR。未逐条人工审查全部议题，认领状态可能变化。

以下命令从工作区根目录运行。Python 3.12.16，复用本机 datasets。未安装 Modal，离线检查仅跳过云端运行器导入。实际解析器和评分函数均来自本地克隆。4 组对照符合上表，评分和环境归因测试 21 项通过。未调用 Docker 或云服务。

```bash
cd SWE-bench/.work/source
export PYTHONPATH="$PWD:$PWD/../deps:$PWD/../../../transformers/.work/checkdeps"
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 HF_HUB_OFFLINE=1
PY=/devtools/anaconda3/envs/yunlong-env/bin/python
"$PY" -B ../../triage_20261216/repro_701.py
"$PY" -B - <<'PY'
import sys, types, pytest
sys.modules["swebench.harness.modal_eval"] = types.ModuleType("swebench.harness.modal_eval")
raise SystemExit(pytest.main(["-q", "-p", "no:cacheprovider", "tests/test_grading_marker_fallback.py",
                              "tests/test_grading_skipped.py", "tests/test_infra_failure.py"]))
PY
```
