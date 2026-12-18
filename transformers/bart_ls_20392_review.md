# BART-LS #20392 审阅更新

[Issue 讨论](https://github.com/huggingface/transformers/issues/20392#issuecomment-6297476290) · [分支](https://github.com/dragonxia-ctrl/transformers/tree/feat/bart-ls-20392) · [Hub 模型](https://huggingface.co/joshuaxia/bart-ls) · [完整补丁](bart_ls_20392_review.patch)

完整补丁从基线 `bf24d72` 依次包含以下三个提交，已用独立 Git 索引验证应用结果与分支文件树一致。没有创建 PR。

| 提交 | 变更 | 单独补丁 |
| --- | --- | --- |
| [9c3c03a](https://github.com/dragonxia-ctrl/transformers/commit/9c3c03af08b98769b22376ba6e22fd92cc98db06) | 新增 BART-LS、转换脚本、自动映射、文档及测试 | [初版](bart_ls_20392.patch) |
| [4132302](https://github.com/dragonxia-ctrl/transformers/commit/4132302c8a448941ee386fd0203001dbdb507bc5) | 加入模块级 logger、MemoryCleanupMixin、GovReport 生成测试和摘要示例。转换时用内存映射避免载入优化器状态 | [P1](bart_ls_20392_p1.patch) |
| [3c89363](https://github.com/dragonxia-ctrl/transformers/commit/3c89363b134688ad40b0813eab5166bea571a229) | 配置和文档改用公开 Hub 模型 ID | [P0](bart_ls_20392_p0.patch) |

## 权重和验证范围

- [Hub 版本 db531c8](https://huggingface.co/joshuaxia/bart-ls/tree/db531c837bcf9e3fa33a0a2d3a6fccee19ed5535) 包含 Meta 去噪预训练权重的社区转换、分词器、配置、模型卡及原项目的 CC BY-NC 4.0 许可文本。GovReport 微调权重未发布。加载模型需使用包含 BART-LS 实现的 Transformers 版本。
- 匿名访问核对了全部 7 个上传文件。配置检查 `python utils/check_config_defaults.py --models-to-check bart_ls` 返回 `MATCH`，没有字段差异。分词器词表大小为 50,606。
- `make check-code-quality` 的 7 项检查、配置文档、目录和模块化重新生成检查通过。CPU 快测 138 通过、164 跳过。另用本地缓存的 Meta 原始文件及 SHA-256 校验运行慢测，两项通过。
- GovReport 的 1,182 个 token 合成输入按原长和补齐到 2,048 分别测试。参考计算使用 Meta 原始权重、其分块和池化注意力函数，以及 PyTorch 重建的其余层。两种长度下，28 个位置的最高分 token 全部一致，logits 最大绝对误差小于 3.76e-5。生成测试只断言前 12 个 token，不能据此判定摘要是否忠实。
- 没有运行完整旧版 fairseq、GPU 验证或完整数据集评测。初版审阅记录中的额外 ty 诊断仍待单独处理。

## 真实长文抽查

在 CPU 上使用 Meta 的 [GovReport 微调权重](https://dl.fbaipublicfiles.com/lsbart/model_gov.pt) 和 [GovReport 测试集](https://huggingface.co/datasets/ccdv/govreport-summarization) 的 `document` 配置第 2 条报告（索引 1）。原文 11,223 个 token，未截断。四束搜索、长度惩罚 3.0、禁止重复三元组，最少生成 60 个 token，上限 1,023 个。生成耗时 1,003.74 秒，新增 697 个 token，正常结束。

将摘要与参考摘要转为小写，用正则表达式 `[a-z0-9]+` 提取词和数字，不做词干化。按出现次数计算重合度，单词 F1 为 68.33%，相邻词对 F1 为 34.61%。这是一条样本的描述性结果。原文的东北地区成员占比下降超过 14 个百分点，生成摘要将该数据误用于委员离任情况。使用摘要前需复核数字和指代。

## 公开模型复验

在空缓存下匿名下载了 `joshuaxia/bart-ls`，完整权重的 SHA-256 为 `fe59dfe41829cff770d6075bf358cef0846ed9242e68fb572319793eaf2dab48`，与本地一致。执行文档中的加载示例，编码器输出形状为 `[1, 10, 1024]`。预训练模型的 4 个解码位置均与预期最高分 token 一致。
