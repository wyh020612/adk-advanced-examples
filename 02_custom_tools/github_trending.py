"""Chapter 02 — 自定义工具(@tool 装饰器)

三个关键点演示:
1. 类型注解 → ADK 自动生成 JSON Schema
2. Docstring → LLM 判断何时调用的依据
3. 参数名直白 → LLM 也会看参数名

运行:
  python github_trending.py "找一下最近火的 AI Agent 项目"
"""
from __future__ import annotations

import asyncio
import os
import sys

import requests
from dotenv import load_dotenv
from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

load_dotenv()

MODEL = "gemini-2.5-flash"


# ============================================================
# 自定义工具 — 普通 Python 函数, 注意三个要点
# ============================================================

def get_github_trending(
    language: str = "python",
    since: str = "daily",
    limit: int = 10,
) -> dict:
    """获取 GitHub Trending 仓库列表。

    当用户询问"最近火的项目"、"GitHub 上流行的"、"trending"等,
    调用这个工具查询实时排行榜。

    Args:
        language: 编程语言, 如 python / rust / go / typescript / all。
        since: 时间范围, daily / weekly / monthly。
        limit: 返回的仓库数量, 默认 10, 最多 25。

    Returns:
        包含 repositories 列表的字典, 每项有 full_name / description / stars / url。
    """
    # 用 GitHub Search API 近似实现 trending(GitHub 官方 trending 没公开 API)
    since_map = {"daily": 1, "weekly": 7, "monthly": 30}
    days = since_map.get(since, 1)

    import datetime
    cutoff = (datetime.datetime.utcnow() - datetime.timedelta(days=days)).strftime("%Y-%m-%d")

    query = f"created:>{cutoff}"
    if language != "all":
        query += f" language:{language}"

    try:
        resp = requests.get(
            "https://api.github.com/search/repositories",
            params={
                "q": query,
                "sort": "stars",
                "order": "desc",
                "per_page": min(limit, 25),
            },
            headers={"Accept": "application/vnd.github.v3+json"},
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()

        repos = [
            {
                "full_name": r["full_name"],
                "description": r.get("description", ""),
                "stars": r["stargazers_count"],
                "url": r["html_url"],
                "language": r.get("language"),
            }
            for r in data.get("items", [])
        ]
        return {"repositories": repos, "count": len(repos)}

    except Exception as e:
        return {"error": str(e), "repositories": []}


def get_repo_readme(owner: str, repo: str) -> dict:
    """读取一个 GitHub 仓库的 README 内容。

    当用户说"看看这个项目具体讲啥"、"简介"、"介绍一下 xx/yy"时调用。

    Args:
        owner: 仓库所有者用户名。
        repo: 仓库名。

    Returns:
        包含 content(字符串, 前 3000 字符)的字典。
    """
    try:
        resp = requests.get(
            f"https://api.github.com/repos/{owner}/{repo}/readme",
            headers={"Accept": "application/vnd.github.v3.raw"},
            timeout=15,
        )
        resp.raise_for_status()
        return {"content": resp.text[:3000], "full_length": len(resp.text)}
    except Exception as e:
        return {"error": str(e)}


# ============================================================
# Agent — 装上自定义工具
# ============================================================

agent = LlmAgent(
    name="github_explorer",
    model=MODEL,
    instruction=(
        "你是一个 GitHub 探索助手。用户问项目、趋势、仓库相关问题时, "
        "使用 get_github_trending 查最新数据, 用 get_repo_readme 读具体项目。"
        "\n回答要带上仓库链接和 star 数, 让用户能直接跳转过去。"
    ),
    tools=[get_github_trending, get_repo_readme],
)


async def main() -> None:
    question = sys.argv[1] if len(sys.argv) > 1 else "找一下最近火的 AI Agent 项目,挑一个讲讲"

    session_service = InMemorySessionService()
    session = await session_service.create_session(
        app_name="github_explorer", user_id="demo_user"
    )
    runner = Runner(
        agent=agent, app_name="github_explorer", session_service=session_service
    )

    print(f"👤 {question}\n")

    content = types.Content(role="user", parts=[types.Part(text=question)])
    async for event in runner.run_async(
        user_id="demo_user",
        session_id=session.id,
        new_message=content,
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    print(part.text, end="", flush=True)
                elif part.function_call:
                    print(f"\n🔧 调用工具: {part.function_call.name}({part.function_call.args})")
                elif part.function_response:
                    print(f"✓ 工具返回")
    print()


if __name__ == "__main__":
    if not os.getenv("GOOGLE_API_KEY"):
        print("❌ 请先配置 GOOGLE_API_KEY")
        sys.exit(1)
    asyncio.run(main())
