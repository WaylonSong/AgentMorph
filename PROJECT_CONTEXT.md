# AgentMorph 项目上下文

版本：0.1（2026-12-14）；依据当前讨论与已生成的 README / CODEX_HANDOFF。用途：将普通 Chat 会话中的可执行项目知识迁移给 Work 与 Codex。不是历史聊天逐字稿。

## 已达成的方向

- 项目代号 AgentMorph；目标是建设长期维护、最终开源到 GitHub 的工程项目。
- 从传统 Service 的源代码、文档、测试及未来可用的运行轨迹中，识别适合智能化的业务函数与模块。重点是大量语义匹配、经验规则、动态策略和上下文依赖的逻辑，而非所有复杂代码。
- 区别于 Coding Agent（辅助编写代码）、MCP（暴露能力）、Agent SDK（实现新 Agent）以及一般传统软件迁移工具：核心关注“哪里值得 Agent 化、为什么、如何验证”。
- 核心原则：Keep deterministic logic deterministic. Make semantic logic intelligent.
- 目标链条：Discovery → Assessment → Transformation → Validation → Evolution。
- 优先实现 MorphScan；其后才逐步推进自动改造与持续优化。Benchmark 从第一阶段开始建设。

## 提议的工程决策（仍需维护者确认）

| 决策 | 原因 | 状态 |
|---|---|---|
| Python 3.11+、CLI、模块化单体 | 低成本验证机会发现的核心价值 | 建议采纳 |
| M0/M1 使用标准 AST，离线只读 | 可复现、避免模型及网络干扰 | 建议采纳 |
| M2 可选 LLM + 证据核验 | 静态规则无法理解完整业务语义 | 规划 |
| 报告 JSON + Markdown | 自动化处理及人工评审共用 | 建议采纳 |
| L0–L4 分类 | 采用足够而非最大的自主性 | 项目自定义 |
| 7 个 Morph 模块 | 逻辑职责，不要求七服务或七 Agent | 规划 |
| Apache-2.0 | 开源候选许可 | 待确认 |

## 尚待决定

- 最终项目名与商标/包名可用性、许可证、GitHub 仓库及所有者。
- MVP 标签定义与独立标注方案、评估样本数量及验收阈值。
- 模型提供方、远程源码传输授权、多语言优先级。
- 现有本地工程状态未知；接手时先核对 Git 状态、已有文件和测试，不默认空仓库。

## 协作

Work 与 Codex 以同一 Git 仓库中的文档为事实源；聊天不作为工程状态的权威依据。设计和研究沉淀到 docs/，实施及测试进展进入 PROJECT_STATE.md，重要改变记录 ADR。未确认方案不视为承诺。正式发布前先检查名称、许可、敏感信息及实测结果。
