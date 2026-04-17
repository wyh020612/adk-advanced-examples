# Chapter 01 — 多 Agent 编排

## 四种 Agent 类型

| 类型 | 用途 |
|------|------|
| `LlmAgent` | 大模型驱动,最基础 |
| `SequentialAgent` | 按顺序依次执行 |
| `ParallelAgent` | 并行执行,独立上下文 |
| `LoopAgent` | 循环执行直到满足条件 |

四种可以自由嵌套组合。

## 示例

### [`research_pipeline.py`](./research_pipeline.py) — 顺序流水线

```
研究员 → 批评家 → 整合者
```

三个专职 Agent 用 `SequentialAgent` 串起来。前一个的 `output_key` 被下一个 `instruction` 里的 `{var}` 引用。

```bash
python research_pipeline.py "Agentic RAG 的最新进展"
```

### [`parallel_search.py`](./parallel_search.py) — 并行加速

三个研究员同时从不同角度查资料,`ParallelAgent` 让它们并发跑,耗时砍到 1/3。

```bash
python parallel_search.py "2025 年 AI Agent 框架对比"
```

## 关键知识点

- **`output_key`**: 子 Agent 的最终输出写入 `session.state[key]`,后续 Agent 可以通过 `{key}` 引用
- **嵌套组合**: `Sequential` 里可以放 `Parallel`, `Parallel` 里也可以放 `Sequential`
- **描述清晰**: 每个 sub-agent 的 `description` 在委派场景里很重要
