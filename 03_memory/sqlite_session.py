"""Chapter 03 — SQLite Session 后端(小规模生产)

跨会话持久化: 开同一个 user_id 第二次跑, Agent 能记住你上次说过什么。

切换后端 = 换一行 Session Service 初始化, 业务代码完全不变。

运行:
  python sqlite_session.py  "我叫小明, 我的项目用 PostgreSQL"
  python sqlite_session.py  "我的数据库是什么?"   # 记住上次!
"""
from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import DatabaseSessionService
from google.genai import types

load_dotenv()

DB_PATH = Path(__file__).parent / "sessions.db"
DB_URL = f"sqlite:///{DB_PATH}"
APP_NAME = "memory_demo"
USER_ID = "demo_user"  # 固定 user_id, 多次运行共享记忆

agent = LlmAgent(
    name="personal_assistant",
    model="gemini-2.5-flash",
    instruction=(
        "你是一名个人助手。记住用户告诉你的所有信息(项目、偏好、技术栈等)。"
        "如果用户之前说过的信息能帮助回答当前问题, 就主动引用。"
        "不需要用户重复已经说过的事情。"
    ),
)


async def main() -> None:
    message = sys.argv[1] if len(sys.argv) > 1 else "你好"

    # 🔑 唯一要改的地方: Session 后端
    # 开发时: InMemorySessionService()         — 重启丢失
    # 小规模: DatabaseSessionService(db_url)    — 本地文件持久化 ✓ 当前
    # 大规模: VertexAiSessionService(project)   — 云端多实例
    session_service = DatabaseSessionService(db_url=DB_URL)

    # 尝试获取已有 session, 没有就新建(保持连续对话)
    sessions = await session_service.list_sessions(app_name=APP_NAME, user_id=USER_ID)
    if sessions.sessions:
        session = sessions.sessions[0]
        print(f"📂 恢复已有 session: {session.id}")
    else:
        session = await session_service.create_session(
            app_name=APP_NAME, user_id=USER_ID
        )
        print(f"🆕 新建 session: {session.id}")

    runner = Runner(
        agent=agent, app_name=APP_NAME, session_service=session_service
    )

    print(f"👤 你: {message}\n")
    content = types.Content(role="user", parts=[types.Part(text=message)])

    async for event in runner.run_async(
        user_id=USER_ID, session_id=session.id, new_message=content
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    print(part.text, end="", flush=True)
    print("\n")
    print(f"💾 已持久化到 {DB_PATH}")


if __name__ == "__main__":
    if not os.getenv("GOOGLE_API_KEY"):
        print("❌ 请先配置 GOOGLE_API_KEY")
        sys.exit(1)
    asyncio.run(main())
