"""Chapter 04 — MCP 进阶: 连接 GitHub 官方 MCP server

需要:
  1. Node.js (npx)
  2. GitHub Personal Access Token: https://github.com/settings/tokens
     设置到环境变量 GITHUB_PERSONAL_ACCESS_TOKEN

运行:
  GITHUB_PERSONAL_ACCESS_TOKEN=ghp_xxx python github_mcp.py \\
    "给 google/adk-python 找 3 个最新的 open issue"
"""
from __future__ import annotations

import asyncio
import os
import sys

from dotenv import load_dotenv
from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.tools.mcp_tool import MCPToolset, StdioConnectionParams, StdioServerParameters
from google.genai import types

load_dotenv()


async def main() -> None:
    token = os.getenv("GITHUB_PERSONAL_ACCESS_TOKEN")
    if not token:
        print("❌ 需要环境变量 GITHUB_PERSONAL_ACCESS_TOKEN")
        print("   从这里创建: https://github.com/settings/tokens")
        sys.exit(1)

    question = sys.argv[1] if len(sys.argv) > 1 else "列出 google/adk-python 最近的 3 个 open issue"

    # GitHub 官方 MCP server
    github_tools = MCPToolset(
        connection_params=StdioConnectionParams(
            server_params=StdioServerParameters(
                command="npx",
                args=["-y", "@modelcontextprotocol/server-github"],
                env={"GITHUB_PERSONAL_ACCESS_TOKEN": token},
            )
        )
    )

    agent = LlmAgent(
        name="github_agent",
        model="gemini-2.5-flash",
        instruction=(
            "你是 GitHub 助手, 可以通过 MCP 工具操作 GitHub: "
            "搜索仓库、查询 issue、读取 PR、甚至创建 issue。"
            "回答时给出具体链接。"
        ),
        tools=[github_tools],
    )

    session_service = InMemorySessionService()
    session = await session_service.create_session(
        app_name="github_mcp", user_id="demo_user"
    )
    runner = Runner(
        agent=agent, app_name="github_mcp", session_service=session_service
    )

    print(f"👤 {question}\n")
    content = types.Content(role="user", parts=[types.Part(text=question)])
    async for event in runner.run_async(
        user_id="demo_user", session_id=session.id, new_message=content
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    print(part.text, end="", flush=True)
                elif part.function_call:
                    print(f"\n🔧 {part.function_call.name}")
    print()


if __name__ == "__main__":
    if not os.getenv("GOOGLE_API_KEY"):
        print("❌ 请先配置 GOOGLE_API_KEY")
        sys.exit(1)
    asyncio.run(main())
