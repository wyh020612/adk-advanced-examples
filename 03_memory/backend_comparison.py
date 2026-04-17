"""Chapter 03 — 三种 Session/Memory 后端对比

同一个 Agent, 三种存储后端, 业务代码零改动。

切换 USE_BACKEND 环境变量:
  USE_BACKEND=memory python backend_comparison.py   # 开发调试
  USE_BACKEND=sqlite python backend_comparison.py   # 小规模生产
  USE_BACKEND=vertex python backend_comparison.py   # 大规模生产(需 GCP)
"""
from __future__ import annotations

import asyncio
import os
from pathlib import Path

from dotenv import load_dotenv
from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from google.genai import types

load_dotenv()

APP_NAME = "backend_demo"
USER_ID = "demo_user"
BACKEND = os.getenv("USE_BACKEND", "memory")


def make_session_service():
    """根据 BACKEND 环境变量返回对应后端 — 这是唯一的差异点。"""
    if BACKEND == "memory":
        # 开发调试: 速度最快, 重启丢失
        from google.adk.sessions import InMemorySessionService
        print("🧠 后端: InMemory (开发调试)")
        return InMemorySessionService()

    if BACKEND == "sqlite":
        # 小规模生产: 本地文件持久化, 单机撑几千用户
        from google.adk.sessions import DatabaseSessionService
        db_path = Path(__file__).parent / "sessions.db"
        print(f"💾 后端: SQLite ({db_path})")
        return DatabaseSessionService(db_url=f"sqlite:///{db_path}")

    if BACKEND == "vertex":
        # 大规模生产: Google Cloud 托管, 无限扩展
        from google.adk.sessions import VertexAiSessionService
        project = os.getenv("GOOGLE_CLOUD_PROJECT")
        location = os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")
        if not project:
            raise RuntimeError(
                "vertex 后端需要环境变量 GOOGLE_CLOUD_PROJECT"
            )
        print(f"☁️  后端: Vertex AI ({project}/{location})")
        return VertexAiSessionService(project=project, location=location)

    raise ValueError(f"未知 BACKEND: {BACKEND} (支持 memory/sqlite/vertex)")


agent = LlmAgent(
    name="assistant",
    model="gemini-2.5-flash",
    instruction="你是个助手, 记住用户说过的每一个事实。",
)


async def main() -> None:
    # 业务代码从这里开始 — 和用哪个后端无关
    session_service = make_session_service()
    runner = Runner(
        agent=agent, app_name=APP_NAME, session_service=session_service
    )

    # 尝试恢复上次会话
    try:
        sessions = await session_service.list_sessions(
            app_name=APP_NAME, user_id=USER_ID
        )
        if sessions.sessions:
            session = sessions.sessions[0]
            print(f"📂 恢复 session: {session.id}")
        else:
            session = await session_service.create_session(
                app_name=APP_NAME, user_id=USER_ID
            )
            print(f"🆕 新建 session: {session.id}")
    except Exception as e:
        # memory 后端 list_sessions 返回空, create 一个
        session = await session_service.create_session(
            app_name=APP_NAME, user_id=USER_ID
        )
        print(f"🆕 新建 session: {session.id}")

    print(f"\n💡 用同一个 USER_ID 多次运行, 观察 {BACKEND} 是否记忆延续\n")

    messages = [
        "我是小红, 在做一个电商推荐系统",
        "我们用的技术栈是 Python + FastAPI + PostgreSQL",
        "你还记得我的名字和项目吗?",
    ]
    for msg in messages:
        print(f"👤 {msg}")
        content = types.Content(role="user", parts=[types.Part(text=msg)])
        async for event in runner.run_async(
            user_id=USER_ID, session_id=session.id, new_message=content
        ):
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if part.text:
                        print(f"🤖 {part.text}")
        print()


if __name__ == "__main__":
    if not os.getenv("GOOGLE_API_KEY"):
        print("❌ 请先配置 GOOGLE_API_KEY")
        import sys

        sys.exit(1)
    asyncio.run(main())
