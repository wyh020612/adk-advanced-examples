# Chapter 06 — YAML 零代码 Agent

两个典型使用场景:

## 场景 1: 非程序员也能改 Agent

把 Agent 的配置抽到 YAML,运维/PM/产品都能调整行为:

```yaml
name: customer_support
instruction: 你是客服...
tools: [knowledge_base_search]
```

改行为 = 改文本,不用 rebuild / redeploy。

## 场景 2: 快速原型 + A/B 测试

想试不同的模型组合?换 `model` 字段就行:

```yaml
# variant_a.yaml — 试 Gemini
model: gemini-2.5-flash

# variant_b.yaml — 试 Claude
model: claude-opus-4-5
```

并行跑两个 variant,对比效果。

## 运行方式

```bash
# 终端运行
adk run agent.yaml

# Web UI(推荐)
adk web agent.yaml
```

## 当前文件

- [`agent.yaml`](./agent.yaml) — 旅行顾问 Agent,带子 Agent(研究员)
