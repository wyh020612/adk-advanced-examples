"""Chapter 01 — 多 Agent 编排(SequentialAgent 流水线)

实战例子: 深度研究系统
  研究员 Agent → 批评家 Agent → 整合者 Agent

用 SequentialAgent 把三个专职 Agent 串起来, 一行代码就搞定。

运行:
  python research_pipeline.py "Agentic RAG 的最新进展"
"""
from __future__ import annotations

import asyncio
import os
import sys

from dotenv import load_dotenv
from google.adk.agents import LlmAgent, SequentialAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.tools import google_search
from google.genai import types

load_dotenv()

MODEL = "gemini-2.5-flash"

# 研究员 — 负责去查资料
researcher = LlmAgent(
    name="researcher",
    model=MODEL,
    instruction=(
        "你是一名严谨的研究员。用户给你一个话题,你需要:\n"
        "1. 用 google_search 查找最新、权威的资料\n"
        "2. 整理出 5-8 个关键要点\n"
        "3. 对每个要点给出来源链接\n"
        "输出格式: 要点列表 + 来源引用。"
    ),
    tools=[google_search],
    output_key="research_notes",  # 输出写入 session.state['research_notes']
)

# 批评家 — 负责找研究员的逻辑漏洞
critic = LlmAgent(
    name="critic",
    model=MODEL,
    instruction=(
        "你是一名挑剔的批评家。前一个 Agent 刚刚完成了一份研究报告:\n"
        "---\n"
        "{research_notes}\n"
        "---\n"
        "你的任务:找出报告中的问题,包括:\n"
        "- 事实性错误或过时信息\n"
        "- 逻辑漏洞、跳跃\n"
        "- 缺失的关键视角\n"
        "- 不严谨的断言\n"
        "输出 3-5 条尖锐的批评, 每条都给出具体例证。"
    ),
    output_key="critique",
)

# 整合者 — 负责合并成最终报告
synthesizer = LlmAgent(
    name="synthesizer",
    model=MODEL,
    instruction=(
        "你是一名总编辑。现有:\n"
        "研究报告:\n{research_notes}\n\n"
        "批评意见:\n{critique}\n\n"
        "请综合两者,输出一份最终报告:\n"
        "- 吸收研究的核心内容\n"
        "- 根据批评意见修正不严谨之处\n"
        "- 保留所有来源引用\n"
        "- 结构化呈现(标题 + 分点)"
    ),
)

# 流水线 — 三个 Agent 顺序执行
pipeline = SequentialAgent(
    name="ResearchPipeline",
    sub_agents=[researcher, critic, synthesizer],
    description="三阶段研究流水线:查资料 → 找漏洞 → 整合成报告",
)


async def main() -> None:
    topic = sys.argv[1] if len(sys.argv) > 1 else "Agentic RAG 的最新进展"

    session_service = InMemorySessionService()
    session = await session_service.create_session(
        app_name="research_pipeline",
        user_id="demo_user",
    )

    runner = Runner(
        agent=pipeline,
        app_name="research_pipeline",
        session_service=session_service,
    )

    content = types.Content(role="user", parts=[types.Part(text=topic)])

    print(f"📚 研究话题: {topic}\n")
    print("─" * 60)

    async for event in runner.run_async(
        user_id="demo_user",
        session_id=session.id,
        new_message=content,
    ):
        if event.author:
            print(f"\n[{event.author}]")
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    print(part.text)

    print("\n" + "─" * 60)
    print("✓ 流水线完成")


if __name__ == "__main__":
    if not os.getenv("GOOGLE_API_KEY"):
        print("❌ 请先配置 GOOGLE_API_KEY (复制 .env.example → .env)")
        sys.exit(1)
    asyncio.run(main())
