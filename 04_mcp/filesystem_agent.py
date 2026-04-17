"""Chapter 04 — MCP 协议集成

接入官方 Filesystem MCP server, Agent 直接读写本地文件。

前置条件: 安装 Node.js (npx 需要), 其他零配置。

运行:
  python filesystem_agent.py "列出当前目录下的 Python 文件"
  python filesystem_agent.py "读一下 ../README.md 的内容"
"""
from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.tools.mcp_tool import MCPToolset, StdioConnectionParams, StdioServerParameters
from google.genai import types

load_dotenv()

# 允许 Agent 访问的目录 — 安全边界
ALLOWED_DIR = Path(__file__).resolve().parent.parent

# 🔑 MCP 接入 — 就这一段
# 用 npx 启动官方 Filesystem MCP server, 把它的工具全部变成 ADK 工具
filesystem_tools = MCPToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command="npx",
            args=[
                "-y",
                "@modelcontextprotocol/server-filesystem",
                str(ALLOWED_DIR),
            ],
        )
    )
)


async def main() -> None:
    question = sys.argv[1] if len(sys.argv) > 1 else "列出当前目录下的 Python 文件"

    # Agent 用 MCP 工具 — 使用时和普通工具一样
    agent = LlmAgent(
        name="file_agent",
        model="gemini-2.5-flash",
        instruction=(
            f"你可以访问本地目录 {ALLOWED_DIR} 及其子目录的所有文件。"
            "用户问文件相关问题时, 用 MCP 工具去读取或列举。"
            "输出时给出文件完整路径和关键信息。"
        ),
        tools=[filesystem_tools],
    )

    session_service = InMemorySessionService()
    session = await session_service.create_session(
        app_name="mcp_demo", user_id="demo_user"
    )
    runner = Runner(
        agent=agent, app_name="mcp_demo", session_service=session_service
    )

    print(f"📁 允许访问: {ALLOWED_DIR}")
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
                    print(f"\n🔧 {part.function_call.name}({part.function_call.args})")
    print()


if __name__ == "__main__":
    if not os.getenv("GOOGLE_API_KEY"):
        print("❌ 请先配置 GOOGLE_API_KEY")
        sys.exit(1)
    asyncio.run(main())
