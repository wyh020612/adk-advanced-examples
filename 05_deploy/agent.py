"""Chapter 05 — 要部署的 Agent(一个简单的搜索助手)

部署后会通过 HTTP/gRPC 暴露接口, 可以被任何客户端调用。
"""
from __future__ import annotations

import os

from dotenv import load_dotenv
from google.adk.agents import LlmAgent
from google.adk.tools import google_search

load_dotenv()

# ADK 会寻找名为 root_agent 的导出
root_agent = LlmAgent(
    name="search_assistant",
    model="gemini-2.5-flash",
    instruction=(
        "你是一个搜索助手。用户提问时, 用 google_search 查找最新信息, "
        "然后用清晰简洁的中文回答, 附上 1-2 个来源链接。"
    ),
    tools=[google_search],
)
