# Semantica 新手贡献 Issue 调研报告

**调研日期：** 2026-10-27  
**目标仓库：** [semantica-agi/semantica](https://github.com/semantica-agi/semantica)  
**调研目标：** 找出当前无人认领、无 PR、且适合新手参与并成为 contributor 的 issue  
**数据来源：** GitHub Search API、issue 页面、open PR 页面、当前 main 分支源码核查

## 一、结论摘要

本次调研的核心结论是：**Semantica 的入门标签池目前基本已被占满；形式上有两个 issue 同时满足「无 assignee + 无 PR + 入门标签」（#1519、#1518），但两者都已经有人留言愿意做。如果把「无人 take look」也定义为评论中无人认领，那么当前没有干净的入门机会。**

截至 2026-10-27，仓库共有 **75 个 open issue**，其中 **60 个已有 assignee**，只有 **15 个未分配**。在入门相关标签中：

- `good first issue` 共 4 个：2 个已分配，1 个已有 open PR，1 个已在 main 实现。
- `starter-friendly` 共 10 个：6 个已分配；未分配的 4 个中，2 个已有 open PR，2 个已有多人留言愿意做。
- `easy-fix` 共 8 个：全部已分配。
- `ready-to-code` 共 6 个：4 个已分配，2 个已有 open PR。
- `documentation` 共 2 个：全部已分配。
- `mentor-available` 共 1 个：已分配。

因此，真正还能切入的机会主要来自两类：一是已有志愿者留言、但尚未正式分配的 #1519 和 #1518（需要先协调）；二是没有入门标签、但 scope 较窄的未分配 issue。当前最值得关注的是：

1. **#1817 Explorer `POST /api/import` 增加 replace 模式。** 未分配、无 PR、有一人留言愿意做但还在等 maintainer 分配；难度低到中等，是目前最适合作为 Semantica 第一个代码 PR 的任务。
2. **#1519 AutoGen 集成。** 带 `starter-friendly`，未分配、无 PR，但已有两人留言愿意做；需要先协调。
3. **#1518 CrewAI 文档与 awesome-list 收录。** 带 `starter-friendly`，未分配、无 PR，有一人留言；工作主要在 CrewAI 的仓库，不是 Semantica 代码，但门槛最低。
4. **#1766 Agno 提取工具 schema 对齐。** 未分配、无 PR、0 条评论，但 issue 描述较模糊，需要 maintainer 补充复现和文件指针。

需要避开的 issue 包括：#1799（已有 PR #2052）、#1796（已有 PR #2057）、#1732（已在 main 实现）、#1667（已有人口头认领并声称有现成实现）、#1383（已有人认领）等。

## 二、仓库概况与筛选方法

### 2.1 基本数据

| 指标 | 数量 |
|---|---|
| Open issue 总数 | 75 |
| 已有 assignee | 60 |
| 未分配 | 15 |
| `bug` 标签 | 42 |
| `enhancement` 标签 | 18 |
| `help wanted` 标签 | 22 |
| `integration` 标签 | 12 |

### 2.2 入门相关标签

| 标签 | 总数 | 含义 |
|---|---|---|
| `good first issue` | 4 | 官方推荐的新手入口 |
| `starter-friendly` | 10 | 适合起步的任务 |
| `ready-to-code` | 6 | 需求已经足够清楚，可以直接写代码 |
| `easy-fix` | 8 | 小修复 |
| `help wanted` | 22 | 维护者希望外部贡献 |
| `documentation` | 2 | 文档任务 |
| `mentor-available` | 1 | 有 mentor 可指导 |
| `medium-scope` | 9 | 中等范围 |
| `deep-work` | 4 | 深度任务 |
| `core` | 5 | 核心模块 |

### 2.3 筛选方法

主查询：

`repo:semantica-agi/semantica is:issue is:open`

在此基础上，对每个候选 issue 额外核查：

- 是否有 assignee。
- 是否有 open PR，包括未通过 `Fixes` 关键字关联的 PR。
- 评论中是否有人明确表示「我来做」。
- 当前 main 分支的代码是否已经实现了该修复。
- 相关测试是否已经覆盖。
- issue 是否带有 `good first issue`、`starter-friendly`、`ready-to-code`、`easy-fix` 等标签。

### 2.4 局限性

GitHub 的 `-linked:pr` 只能排除通过关键字关联的 PR，无法排除仅在正文中提到 issue 的 PR。本报告额外检查了 issue 页面中的 Development 区域和 PR 页面。Semantica 的维护者分配 issue 非常积极，状态变化较快，动手前应重新确认。

## 三、严格筛选结果：入门标签池已被占满

### 3.1 `good first issue` 的 4 个

| Issue | 标题 | 当前状态 | 结论 |
|---|---|---|---|
| [#2044](https://github.com/semantica-agi/semantica/issues/2044) | Add Cheaper Inference as an LLM provider | 已有 assignee | 已认领 |
| [#1799](https://github.com/semantica-agi/semantica/issues/1799) | ConflictResolver 返回首个值却记录 credibility-weighted | 未分配，但已有 open PR #2052，作者已 assign | 已有 PR |
| [#1732](https://github.com/semantica-agi/semantica/issues/1732) | FileIngestor.ingest_directory 静默丢弃失败文件 | 未分配，无 PR；但 main 已实现 `PartialIngestionWarning` 和测试 | 已修复 |
| [#1425](https://github.com/semantica-agi/semantica/issues/1425) | 收紧 integrations、graph_stores、vector_stores 文档 | 已有 assignee | 已认领 |

### 3.2 `starter-friendly` 的 10 个

| 状态 | Issue | 说明 |
|---|---|---|
| 已分配 | #2107、#1522、#1524、#1517、#1515、#1514 | 6 个已有 assignee |
| 未分配但有 PR | #1799、#1796 | #1799 有 PR #2052；#1796 有 PR #2057 |
| 未分配且无 PR | #1519、#1518 | 分别有 2 人和 1 人留言愿意做，尚无 PR |

### 3.3 `easy-fix`、`ready-to-code`、`documentation`

| 标签 | 总数 | 状态 |
|---|---|---|
| `easy-fix` | 8 | 全部已有 assignee： #2122、#2107、#2076、#2032、#2030、#2025、#1943、#1942 |
| `ready-to-code` | 6 | #2107、#2050、#2022、#2018 已分配；#1799、#1796 已有 open PR |
| `documentation` | 2 | #2050、#1425 均已分配 |
| `mentor-available` | 1 | #2022 已分配 |

**结论：** 形式上有 #1519 和 #1518 两个「未分配 + 无 PR + starter-friendly」的 issue，但两者都已有志愿者留言。若把「无人 take look」定义为评论中也无人认领，则当前没有干净的入门机会。要继续寻找，只能看没有入门标签但 scope 较窄的未分配 issue，或者在新 issue 出现时第一时间留言。

## 四、当前可做的 issue

以下 issue 在 2026-10-27 核查时均未被 assign，且没有 open PR。按推荐优先级排列。

### 4.1 #1817 Explorer 导入增加 replace 模式（最推荐）

- **Issue：** [#1817 Explorer POST /api/import is additive-only; source removals stay in the session and UI edits are never persisted](https://github.com/semantica-agi/semantica/issues/1817)
- **类型：** Python 后端与 API
- **难度：** 低到中等
- **状态：** 未分配、无 PR；有一条评论来自 `SiyuanChenToDo`，表示愿意帮忙，并提出先从 `?mode=replace` 入手，但在等待 maintainer 分配和 scope 确认，尚未开始
- **为什么适合：** scope 清晰，改动集中在一个路由和少量 session 状态；不涉及前端重写，也不需要大规模架构调整
- **建议的第一个 PR scope：** 只实现 `?mode=replace` 和对应测试，暂不处理「UI 编辑持久化」；后者是更大的独立问题
- **起步文件：** `semantica/explorer/routes/export_import.py`（`import_file`）、`semantica/explorer/session.py`（如需新增 `GraphSession.clear()`）、`tests/explorer/test_explorer_api.py`
- **实现思路：** 给 `import_file` 增加查询参数 `mode: str = Query("add")`，校验取值只能是 `add` 或 `replace`；当 `mode=replace` 时，在导入前清空 session 的图状态、annotations 和搜索索引，再走现有解析与 `add_nodes_and_edges` 流程；默认 `add` 保持向后兼容
- **测试思路：** 先导入包含节点 A 的文件，再导入只包含节点 B 的文件并指定 `mode=replace`，断言 A 被移除、B 存在；另加默认 `add` 模式下 A 和 B 共存的测试
- **注意：** 评论者已经在等 assignment，动手前先在该 issue 下协调，避免重复

### 4.2 #1519 AutoGen 集成（备选，需协调）

- **Issue：** [#1519 Integration: build and upstream an AutoGen integration](https://github.com/semantica-agi/semantica/issues/1519)
- **类型：** Python 集成
- **难度：** 中等
- **状态：** 未分配、无 PR；`starter-friendly`；已有 2 人留言愿意做（AaronProbha18、sharmis-tp），维护者尚未回复或分配
- **内容：** 在仓库内新增 `integrations/autogen/`，模仿 `integrations/langchain/` 的结构，为 AutoGen 提供 knowledge/memory backend；在 `pyproject.toml` 中增加 `autogen` extra；补测试和可运行示例
- **起步文件：** `integrations/autogen/`、`pyproject.toml`、`tests/integrations/autogen/`、`examples/` 或 `cookbook/`
- **注意：** 已有两人排队；先留言协调，确认由谁负责哪一部分，否则容易重复劳动

### 4.3 #1518 CrewAI 文档与 awesome-list 收录（最低摩擦的外部贡献）

- **Issue：** [#1518 Integration: upstream the CrewAI integration to CrewAI's own docs](https://github.com/semantica-agi/semantica/issues/1518)
- **类型：** 外部仓库文档与示例
- **难度：** 低到中等
- **状态：** 未分配、无 PR；`starter-friendly`；有一人留言（krisnaparahita）表示想接手，尚未分配
- **内容：** 把 Semantica 加入 `crewAIInc/awesome-crewai`，或在 `crewAIInc/crewAI-tools` / `crewAIInc/crewAI-examples` 中提交一个使用 `SemanticaMemory` / `SemanticaKnowledgeTool` 的示例
- **最低门槛：** 只提交 `awesome-crewai` 列表项
- **注意：** 这是对 CrewAI 仓库的贡献，不是 Semantica 代码贡献；CVE-2026-45829 的 heads-up 要单独开 issue，不要混进集成 PR

### 4.4 #1766 Agno 提取工具 schema 对齐（需要 maintainer 补充信息）

- **Issue：** [#1766 fix(agno): align extraction tools with Entity/Relation schema](https://github.com/semantica-agi/semantica/issues/1766)
- **类型：** Python 集成 bug
- **难度：** 中等，但 issue 描述不足
- **状态：** 未分配、无 PR、0 条评论，是唯一完全没人碰的 bug 候选
- **内容：** Agno 的提取工具把 `Entity` / `Relation` 映射到图 schema 时字段不一致，可能导致数据丢失或处理错误；相关文件可能在 `integrations/agno/kg_toolkit.py`、`knowledge_graph.py`、`shared_context.py`
- **注意：** issue 没有复现步骤、期望字段映射或具体文件指针。建议先留言请 maintainer 补充，再决定是否动手

### 4.5 其他未分配但不适合新手

| Issue | 标题 | 原因 |
|---|---|---|
| [#1906](https://github.com/semantica-agi/semantica/issues/1906) | VectorStore.save() 与并发 mutation/erasure 的一致性 | 复杂并发与持久化竞态，不适合新手 |
| [#1667](https://github.com/semantica-agi/semantica/issues/1667) | graph_store 幂等 MERGE/upsert 写入 | 已有人（keeponlight）口头认领并声称有现成实现 |
| [#1383](https://github.com/semantica-agi/semantica/issues/1383) | 摄入内容完整性筛查 | 已有人（csy20）认领，维护者曾表示已分配 |
| [#1672](https://github.com/semantica-agi/semantica/issues/1672) | 增加 NeuG 嵌入式后端 | 大型后端集成 |
| [#1663](https://github.com/semantica-agi/semantica/issues/1663) | Neo4j-backed ContextGraph | 大型架构任务 |
| [#1644](https://github.com/semantica-agi/semantica/issues/1644) | 时序过滤下推到存储层 | 性能与存储层大改 |
| [#1582](https://github.com/semantica-agi/semantica/issues/1582) | 内容哈希驱动的增量再提取 | 大型 feature |
| [#1386](https://github.com/semantica-agi/semantica/issues/1386) | ERP-to-Knowledge-Graph 语义层 | `deep-work`，跨模块 |

## 五、避坑清单

### 5.1 已有 open PR

| Issue | 标题 | PR 状态 |
|---|---|---|
| [#1799](https://github.com/semantica-agi/semantica/issues/1799) | ConflictResolver 的 credibility-weighted 假象 | PR #2052 open；作者已 assign；review 仍要求修改 |
| [#1796](https://github.com/semantica-agi/semantica/issues/1796) | Graph/CSV/Arrow exporter 只读顶层 confidence | PR #2057 open；review 要求补 `isinstance(dict)` 保护 |

### 5.2 已在 main 实现

| Issue | 标题 | 证据 |
|---|---|---|
| [#1732](https://github.com/semantica-agi/semantica/issues/1732) | FileIngestor.ingest_directory 静默丢弃失败文件 | main 已有 `PartialIngestionWarning`、`failed_paths_list` 和 `tests/ingest/test_file_ingestor.py` 覆盖 |

### 5.3 已有口头认领

| Issue | 标题 | 认领情况 |
|---|---|---|
| [#1667](https://github.com/semantica-agi/semantica/issues/1667) | graph_store 幂等 MERGE/upsert | keeponlight 留言表示已有实现，等分配后开 PR |
| [#1383](https://github.com/semantica-agi/semantica/issues/1383) | 内容完整性筛查 | csy20 已提出缩小版方案；维护者称已分配，但页面元数据未同步 |
| [#1519](https://github.com/semantica-agi/semantica/issues/1519) | AutoGen 集成 | 2 人留言愿意做，尚未分配 |
| [#1518](https://github.com/semantica-agi/semantica/issues/1518) | CrewAI 文档收录 | 1 人留言愿意做，尚未分配 |

### 5.4 所有入门标签 issue 的分配情况

- `easy-fix` 8 个全部已分配。
- `documentation` 2 个全部已分配。
- `mentor-available` 1 个已分配。
- `ready-to-code` 6 个中，4 个已分配，2 个已有 open PR。
- `good first issue` 4 个中，2 个已分配，1 个已有 PR，1 个已修复。
- `starter-friendly` 10 个中，6 个已分配，2 个已有 PR，2 个已有多人留言。

因此，**不要只盯着标签**；标签池已经被占满，应该关注新开的、scope 较窄的未分配 issue，或者主动在 Discord 询问 maintainer 当前最需要什么。

## 六、Semantica 贡献流程

Semantica 的流程与 PyTorch 不同，核心是「先留言、等分配、再写代码」。根据 `CONTRIBUTING.md`：

1. **先检查 issue 的 assignee 和最近评论。** 如果已经有人在积极处理，换一个 issue，或在评论中询问是否欢迎协助。
2. **留言表示愿意做。** 例如 `I'd like to take this on`。维护者也可能主动 assign，而不需要留言。
3. **等待 assignment。** 在真正投入实现前，等待维护者分配。`CONTRIBUTING.md` 明确要求这一点。
4. **创建分支。** 分配后 fork 仓库，使用 `fix/short-description` 或 `feature/short-description` 分支。
5. **提交聚焦的 PR 并关联 issue。** PR 描述中使用 `Closes #123` 或 `Fixes #123`，保持 PR 只覆盖 issue 描述的范围。
6. **不要抢跑。** Semantica 有明确的重复 PR 优先级规则：未分配就开 PR 不会获得优先权，反而可能在别人被分配后被关闭为 duplicate。
7. **运行测试与格式检查。** 常用命令：
   - `pytest tests/`
   - `pytest tests/explorer/test_explorer_api.py`（针对 #1817）
   - `black semantica/ tests/`
   - `isort semantica/ tests/`
   - `flake8 semantica/ tests/`
   - `mypy semantica/`
8. **注意 known-failures 文件。** `.github/full-suite-known-failures.txt` 中的测试在 CI 中以 `xfail` 运行；如果你的改动让某个已知失败测试通过，CI 会报 `XPASS(strict)` 并失败，需要在该 PR 中删除对应行。
9. **PR 模板要求。** 勾选测试、文档、构建等检查项；必要时运行 `python -m build`。
10. **沟通渠道。** 可以在 issue 评论、GitHub Discussions 或 Discord 中询问。

## 七、推荐顺序与投入估计

| 优先级 | Issue | 类型 | 预计投入 | 适合人群 |
|---|---|---|---|---|
| 1 | [#1817](https://github.com/semantica-agi/semantica/issues/1817) | Python API | 3 到 5 天 | 想做 Semantica 第一个代码 PR、愿意先协调 |
| 2 | [#1518](https://github.com/semantica-agi/semantica/issues/1518) | 外部文档 | 半天到 1 天 | 想先拿一个低摩擦 OSS 贡献 |
| 3 | [#1519](https://github.com/semantica-agi/semantica/issues/1519) | Python 集成 | 1 到 2 周 | 有 AutoGen 经验、愿意和两位志愿者分工 |
| 4 | [#1766](https://github.com/semantica-agi/semantica/issues/1766) | Python 集成 bug | 3 到 7 天 | 愿意先做调查、请 maintainer 补信息 |
| 5 | [#1906](https://github.com/semantica-agi/semantica/issues/1906) | 并发出 bug | 1 到 2 周 | 有并发与持久化经验，不适合第一次贡献 |

**如果目标是「最快拿到一个 merged PR」：** 选 #1518 的 `awesome-crewai` 列表项，或者 #1817 的 replace 模式。
**如果目标是「成为 Semantica 代码 contributor」：** 选 #1817，并先与 `SiyuanChenToDo` 协调。
**如果目标是「做一个完整的集成」：** 选 #1519，但必须先解决两位志愿者的分工。

## 八、搜索入口

| 目的 | 查询链接 |
|---|---|
| 全部 open issue | [打开](https://github.com/semantica-agi/semantica/issues?q=is%3Aissue+is%3Aopen) |
| good first issue | [打开](https://github.com/semantica-agi/semantica/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22) |
| starter-friendly | [打开](https://github.com/semantica-agi/semantica/issues?q=is%3Aissue+is%3Aopen+label%3Astarter-friendly) |
| ready-to-code | [打开](https://github.com/semantica-agi/semantica/issues?q=is%3Aissue+is%3Aopen+label%3Aready-to-code) |
| easy-fix | [打开](https://github.com/semantica-agi/semantica/issues?q=is%3Aissue+is%3Aopen+label%3Aeasy-fix) |
| 未分配 | [打开](https://github.com/semantica-agi/semantica/issues?q=is%3Aissue+is%3Aopen+no%3Aassignee) |
| 未分配且无 linked PR | [打开](https://github.com/semantica-agi/semantica/issues?q=is%3Aissue+is%3Aopen+no%3Aassignee+-linked%3Apr) |

## 九、数据说明

- 本报告的数据采集时间为 2026-10-27；open issue 总数、assignee 数量和标签数量均以该时间点为准。
- 「无人认领」是根据 assignee、open PR 和评论内容推断的，并不等同于 GitHub 上存在正式的认领记录。
- `-linked:pr` 只能排除通过关键字关联的 PR，不能排除仅在正文中提到 issue 的 PR；本报告已额外检查 issue 页面中的 Development 区域。
- Semantica 维护者分配 issue 较快，标签池状态可能在几天内变化；动手前请重新打开 issue 确认。
- 报告中的「已修复」判断基于当前 main 分支源码或测试，不保证最新 release wheel 与 main 完全一致。
