# Google ADK 进阶实战示例

> 配套 B 站视频《Google ADK 高级教程:5 个技巧从入门到生产》的完整源码
>
> 上期入门教程:[BV1iKdvBhEWA](https://www.bilibili.com/video/BV1iKdvBhEWA)

从玩具 Demo 到生产级系统,六个可运行的示例。

---

## 目录

| 章节 | 内容 | 目录 |
|------|------|------|
| 01 | 多 Agent 编排(Sequential/Parallel/Loop) | [`01_multi_agent/`](./01_multi_agent/) |
| 02 | 自定义工具(`@tool` 装饰器) | [`02_custom_tools/`](./02_custom_tools/) |
| 03 | Session + Memory 三种后端 | [`03_memory/`](./03_memory/) |
| 04 | MCP 协议集成 | [`04_mcp/`](./04_mcp/) |
| 05 | 一键部署到 Cloud Run | [`05_deploy/`](./05_deploy/) |
| 06 | YAML 零代码 Agent | [`06_yaml/`](./06_yaml/) |

---

## 快速开始

```bash
# 克隆仓库
git clone https://github.com/YOUR_USER/adk-advanced-examples.git
cd adk-advanced-examples

# 安装依赖(推荐 uv)
uv venv
uv pip install -r requirements.txt

# 配置 API Key
cp .env.example .env
# 编辑 .env,填入 GOOGLE_API_KEY 或 ANTHROPIC_API_KEY 等

# 跑任意示例
cd 01_multi_agent
python research_pipeline.py
```

---

## 环境要求

- Python ≥ 3.11
- Google ADK ≥ 1.30
- 任意一个 LLM API Key(Gemini 免费层即可)

### 依赖安装

```bash
pip install google-adk>=1.30.0 python-dotenv requests
```

### API Key 配置

创建 `.env` 文件:

```bash
# 选一个或多个
GOOGLE_API_KEY=your_gemini_api_key
ANTHROPIC_API_KEY=your_claude_key
OPENAI_API_KEY=your_openai_key
```

或使用 Google AI Studio 免费 Gemini:<https://aistudio.google.com/apikey>

---

## 章节详解

### 01. 多 Agent 编排

学会用 `SequentialAgent` / `ParallelAgent` / `LoopAgent` 嵌套组合,
构建"研究员 → 批评家 → 整合者"这类真实流水线。

**运行**: `python 01_multi_agent/research_pipeline.py`

### 02. 自定义工具

掌握 `@tool` 装饰器的三个关键点:**类型注解、docstring、参数命名**。
示例是获取 GitHub Trending 仓库的工具。

**运行**: `python 02_custom_tools/github_trending.py`

### 03. Session + Memory

三种后端切换零成本:
- `InMemory` — 开发调试
- `DatabaseSessionService(SQLite)` — 小规模生产  
- `VertexAiSessionService` — 大规模生产

**运行**: `python 03_memory/sqlite_session.py`

### 04. MCP 协议集成

用一行代码接入整个 MCP 生态。示例连接文件系统 MCP server,
让 Agent 直接读写本地文件。

**运行**: `python 04_mcp/filesystem_agent.py`

### 05. 一键部署

Dockerfile + `adk deploy` 部署脚本,两分钟上线 Cloud Run。

**运行**: `bash 05_deploy/cloud_run.sh my-agent`

### 06. YAML 零代码

不写 Python,一个 YAML 文件定义 Agent。

**运行**: `adk run 06_yaml/agent.yaml`

---

## 许可证

MIT — 随便用。

## 相关

- [Google ADK 官方文档](https://google.github.io/adk-docs/)
- [ADK GitHub 仓库](https://github.com/google/adk-python)
- [MCP 协议规范](https://modelcontextprotocol.io/)
