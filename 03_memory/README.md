# Chapter 03 — Session + Memory

## 两个核心概念

- **Session** = 单次对话的上下文(当前这一轮 chat)
- **Memory** = 跨会话的长期记忆(你上周告诉它的事)

## 三种后端

| 后端 | 适用 | 特点 |
|------|------|------|
| `InMemorySessionService` | 开发调试 | 快,但重启就丢 |
| `DatabaseSessionService(SQLite)` | 小规模生产 | 本地文件,单机几千用户 |
| `VertexAiSessionService` | 大规模生产 | 云端,多实例,自动扩缩容 |

**切换后端 = 换一行初始化代码,业务代码完全不变。**

## 示例

### [`sqlite_session.py`](./sqlite_session.py) — SQLite 持久化

第二次跑,Agent 还记得你之前说过什么。

```bash
# 第一次 - 告诉它一些信息
python sqlite_session.py "我叫小明,我的项目用 PostgreSQL"

# 第二次 - 它记得
python sqlite_session.py "我的数据库是什么?"
```

### [`backend_comparison.py`](./backend_comparison.py) — 三种后端对比

同一个 Agent 代码,换 `USE_BACKEND` 环境变量切换存储。

```bash
USE_BACKEND=memory python backend_comparison.py    # 开发
USE_BACKEND=sqlite python backend_comparison.py    # 小规模
USE_BACKEND=vertex python backend_comparison.py    # 大规模(需 GCP)
```
