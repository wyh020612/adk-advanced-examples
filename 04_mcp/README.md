# Chapter 04 — MCP 协议集成

## MCP 是什么

**Model Context Protocol** — Anthropic 推出、Google 跟进、现在是行业标准的 Agent 工具互通协议。

**解决的问题:**
- 以前:每个框架的工具各写各的,不能互通
- 现在:统一协议,一次写好到处能用

## 在 ADK 里怎么用

就一行代码:

```python
from google.adk.tools.mcp_tool import MCPToolset, StdioConnectionParams, StdioServerParameters

tools = MCPToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command="npx",
            args=["-y", "@modelcontextprotocol/server-filesystem", "/tmp"]
        )
    )
)

agent = LlmAgent(tools=[tools])
```

## 示例

### [`filesystem_agent.py`](./filesystem_agent.py) — 文件系统 MCP

让 Agent 读写本地文件。

```bash
python filesystem_agent.py "列出当前目录下的 Python 文件"
python filesystem_agent.py "读一下 README.md 前 500 字"
```

### [`github_mcp.py`](./github_mcp.py) — GitHub MCP

需要 `GITHUB_PERSONAL_ACCESS_TOKEN` 环境变量。

```bash
export GITHUB_PERSONAL_ACCESS_TOKEN=ghp_xxx
python github_mcp.py "列出 google/adk-python 最近的 3 个 open issue"
```

## 官方 MCP Server 生态

- [GitHub](https://github.com/modelcontextprotocol/servers/tree/main/src/github)
- [Filesystem](https://github.com/modelcontextprotocol/servers/tree/main/src/filesystem)
- [Postgres](https://github.com/modelcontextprotocol/servers/tree/main/src/postgres)
- [Slack](https://github.com/modelcontextprotocol/servers/tree/main/src/slack)
- [完整列表](https://github.com/modelcontextprotocol/servers)

飞书 / 钉钉 / Notion / Figma 都有官方或社区实现。
