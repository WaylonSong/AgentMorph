# MorphScan 首版边界

![扫描流程](diagrams/morphscan.svg)

仓库遍历器只读取目标目录下符合限制的 Python 文件。分析器只解析 AST，按符号生成信号。证据校验器检查相对路径、符号归属与行号，评估器依据校验后的信号提出建议。渲染器把 JSON 和 Markdown 写到目标目录外。

示例中的 classify_request 值得人工评估语义分类收益。can_dispatch 属于授权逻辑，必须保留确定性检查。本地扫描结果与这两个预期标签一致。

[总体架构](diagrams/architecture.svg) · [实施任务](M1-morphscan.md)
