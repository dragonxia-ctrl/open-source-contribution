# BART-LS 本地审阅说明

[Issue #20392](https://github.com/huggingface/transformers/issues/20392) · [补丁](bart_ls_20392.patch) · [CPU 对照脚本](validate_bart_ls_cpu.py)

本地工作树为 `transformers/.work/bart-ls`，分支为 `feat/bart-ls-20392`。基于 [bf24d72](https://github.com/huggingface/transformers/commit/bf24d72bac06bfc853f12117e27c45e99627cec6) 的提交为 `9c3c03af08b98769b22376ba6e22fd92cc98db06`。在独立 Git 索引从基线应用补丁，得到的文件树与提交完全一致。未推送、发布权重或提交 PR。

## 建议审阅顺序

[ArthurZucker 于北京时间 2026-10-21 的评论](https://github.com/huggingface/transformers/issues/20392#issuecomment-6297476290)指出原始权重来源，并链接[模块化指南](https://huggingface.co/docs/transformers/main/en/modular_transformers)与[设计原则](https://transformers-community-transformers-tenets.hf.space/)。本次以 [Meta 源码 386262d](https://github.com/facebookresearch/bart_ls/tree/386262dd40d601d65d3156dd724ee78078b84d64) 和预训练权重为依据。

1. [模块化源文件](.work/bart-ls/src/transformers/models/bart_ls/modular_bart_ls.py)复用 BART 解码器和生成接口。编码器使用 1,024 个 token 的独立块，最上四层对局部输出投影后的键和值做平均池化，窗口为 18，步长为 12。重点检查部分块、完全被遮蔽的窗口及位置编号。配置和模型文件由工具生成。
2. [权重与词典转换](.work/bart-ls/src/transformers/models/bart_ls/convert_bart_ls_original_checkpoint_to_pytorch.py)严格加载模型，检查三个共享权重，按原词典重排 GPT-2 字节对编码词表，保留 341 个哨兵标记。只验证了去噪预训练权重，未验证 GovReport、SummScreen 或 BookSum 微调权重及摘要质量。
3. [测试](.work/bart-ls/tests/models/bart_ls/test_modeling_bart_ls.py)覆盖块间信息传递、补齐、梯度、缓存、存取、原始权重。[使用文档](.work/bart-ls/docs/source/en/model_doc/bart_ls.md)给出本地转换步骤。

## 验证结果与限制

- CPU 快速测试 138 项通过、163 项跳过。单独启用慢测，使用本地缓存的原始文件并校验 SHA-256，1 项通过。未测试 GPU。
- 原始字典 50,602 行与分词 ID 逐项一致。另有 4 个基础特殊标记。14 个配置字段与 fairseq 权重元数据一致。
- CPU 对照脚本直接调用原项目的分块注意力和池化注意力函数，配合原始权重和 PyTorch 算子重建前向过程。未安装完整旧版 fairseq 训练环境。1,093 个 token 原长和补齐至 2,048 的输入，非填充位置编码器最大绝对误差为 1.91e-6，logits 最大绝对误差为 1.63e-5 以内，4 个解码位置的最高分 token 均一致。
- SDPA 完成 16,384 个 token 的前向计算，logits 有限。1,093 个 token 输入上使用和禁用缓存的贪心生成完全一致。
- 仓库类型、模型结构、风格、模块化再生成、自动映射、文档及配置属性检查通过。单独对整个新模型目录执行 ty 时，生成文件有 8 条属性诊断，在上游 BART 的相同代码也能复现。未为消除这些诊断改写上游 BART。
- 配置检查器仅能用 Hub 模型 ID 自动对比配置。Meta 的原权重 URL 返回 `FETCH_ERROR`。调用相同的配置差异函数对比本地转换后的配置，差异为零。正式 PR 前需确认上游接受的权重托管方式。原项目 README 标注 CC-BY-NC 4.0，补丁不含权重或词典。

## 本机复核

从工作区根目录运行，使用已下载的原项目及本地转换结果。

```bash
cd transformers/.work/bart-ls
source ../env.sh
export PYTHONPATH="$PWD/src:$PWD:$ROOT/testdeps:$ROOT/localdeps:$ROOT/deps:$ROOT/checkdeps"
git show --stat HEAD
python -m pytest -p no:rerunfailures tests/models/bart_ls -q --tb=short
OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 python -u ../../validate_bart_ls_cpu.py
```
