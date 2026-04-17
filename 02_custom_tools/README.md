# Chapter 02 — 自定义工具

ADK 用一个 `@tool` 装饰器让普通 Python 函数变成 Agent 工具。

## 三个关键点

### 1. 类型注解 → 自动生成 Schema

```python
def get_weather(city: str, units: Literal["metric", "imperial"]) -> dict:
```

ADK 读你的类型标注,自动生成 JSON Schema 给 LLM。

### 2. Docstring → LLM 决策依据

LLM 判断什么时候调用这个工具,**完全靠 docstring**。

- 开头一句话说明**做什么**
- `Args:` 段说明**每个参数的意义**
- `Returns:` 段说明**返回什么**

### 3. 参数名要直白

`query` 比 `q` 好,`city` 比 `location_id` 好。LLM 也会看参数名推断用途。

## 示例

### [`github_trending.py`](./github_trending.py)

两个工具:
- `get_github_trending(language, since, limit)` — 获取 trending 列表
- `get_repo_readme(owner, repo)` — 读取某个仓库的 README

```bash
python github_trending.py "找最近火的 Rust CLI 工具"
```

### [`weather_tool.py`](./weather_tool.py)

带错误处理的工具,返回 `{ok, data, error}` 结构而不是抛异常 — Agent 能更优雅地处理失败。

```bash
python weather_tool.py "北京今天天气"
```
