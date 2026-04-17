"""Chapter 01 — ParallelAgent 并行加速

场景: 同一个问题,让 3 个研究员从不同角度并行查找,耗时从 3x 砍到 1x。

运行:
  python parallel_search.py "2025 年 AI Agent 框架对比"
"""
from __future__ import annotations

import asyncio
import os
import sys
import time

from dotenv import load_dotenv
from google.adk.agents import LlmAgent, ParallelAgent, SequentialAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.tools import google_search
from google.genai import types

load_dotenv()

MODEL = "gemini-2.5-flash"


def make_researcher(name: str, angle: str, output_key: str) -> LlmAgent:
    """创建一个聚焦特定角度的研究员 Agent。"""
    return LlmAgent(
        name=name,
        model=MODEL,
        instruction=(
            f"你是一名研究员, 专注于【{angle}】的视角。"
            f"用 google_search 查找资料, 只输出和【{angle}】相关的内容。"
            "列出 3-5 个核心要点 + 来源链接。"
        ),
        tools=[google_search],
        output_key=output_key,
    )


# 三个专职研究员,各自关注不同维度
tech_researcher = make_researcher(
    "tech_researcher", "技术架构与实现原理", "tech_notes"
)
market_researcher = make_researcher(
    "market_researcher", "市场采用与商业案例", "market_notes"
)
critique_researcher = make_researcher(
    "critique_researcher", "局限与争议", "critique_notes"
)

# 并行阶段 — 3 个 Agent 同时跑
parallel_research = ParallelAgent(
    name="ParallelResearch",
    sub_agents=[tech_researcher, market_researcher, critique_researcher],
)

# 整合阶段 — 等并行全部完成后再跑
synthesizer = LlmAgent(
    name="synthesizer",
    model=MODEL,
    instruction=(
        "综合三位研究员的报告,生成最终分析:\n"
        "技术角度:\n{tech_notes}\n\n"
        "市场角度:\n{market_notes}\n\n"
        "争议角度:\n{critique_notes}\n\n"
        "请整合成一份全面的分析报告,"
        "分三节呈现,每节保留来源引用。"
    ),
)

# 完整流程: 并行研究 → 串行整合
full_pipeline = SequentialAgent(
    name="ParallelThenSynthesize",
    sub_agents=[parallel_research, synthesizer],
)


async def main() -> None:
    topic = sys.argv[1] if len(sys.argv) > 1 else "2025 年 AI Agent 框架对比"

    session_service = InMemorySessionService()
    session = await session_service.create_session(
        app_name="parallel_search", user_id="demo_user"
    )
    runner = Runner(
        agent=full_pipeline,
        app_name="parallel_search",
        session_service=session_service,
    )

    start = time.time()
    print(f"🔍 话题: {topic}")
    print("⚡ 3 个研究员并行启动...\n")
    print("─" * 60)

    content = types.Content(role="user", parts=[types.Part(text=topic)])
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

    elapsed = time.time() - start
    print("\n" + "─" * 60)
    print(f"✓ 完成 · 耗时 {elapsed:.1f}s")
    print("  (顺序执行估算需要 3x 时间)")


if __name__ == "__main__":
    if not os.getenv("GOOGLE_API_KEY"):
        print("❌ 请先配置 GOOGLE_API_KEY")
        sys.exit(1)
    asyncio.run(main())
