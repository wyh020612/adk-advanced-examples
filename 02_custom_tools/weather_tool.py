"""Chapter 02 — 自定义工具进阶: 带错误处理 + 复合返回值

展示如何写一个更完整的工具,包括:
- 复杂入参(Literal 类型约束)
- 详尽的 docstring(LLM 会读)
- 错误处理(返回错误态而不是抛异常)

运行:
  python weather_tool.py "北京今天天气怎么样?"
"""
from __future__ import annotations

import asyncio
import os
import sys
from typing import Literal

import requests
from dotenv import load_dotenv
from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

load_dotenv()


def get_weather(
    city: str,
    units: Literal["metric", "imperial"] = "metric",
) -> dict:
    """查询城市的当前天气。

    数据源: Open-Meteo 免费 API(无需 Key)。

    Args:
        city: 城市名, 中文英文都可以, 如 "北京" / "Tokyo" / "New York"。
        units: 温度单位, metric(摄氏度) 或 imperial(华氏度)。

    Returns:
        包含 ok / temperature / feels_like / condition / city / error 的字典。
        ok=True 时有天气数据, ok=False 时有 error 字段。
    """
    try:
        # 先用 Open-Meteo 的 Geocoding API 把城市名转成经纬度
        geo = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city, "count": 1, "language": "zh"},
            timeout=10,
        ).json()

        if not geo.get("results"):
            return {"ok": False, "error": f"找不到城市: {city}"}

        loc = geo["results"][0]
        lat, lon = loc["latitude"], loc["longitude"]
        resolved_city = loc.get("name", city)

        # 查当前天气
        temp_unit = "celsius" if units == "metric" else "fahrenheit"
        weather = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": lat,
                "longitude": lon,
                "current": "temperature_2m,apparent_temperature,weather_code",
                "temperature_unit": temp_unit,
            },
            timeout=10,
        ).json()

        current = weather["current"]
        code = current["weather_code"]

        # WMO 天气代码的简化映射
        conditions = {
            0: "晴", 1: "多云", 2: "阴天", 3: "阴天",
            45: "雾", 48: "雾凇",
            51: "小雨", 53: "中雨", 55: "大雨",
            61: "小雨", 63: "中雨", 65: "大雨",
            71: "小雪", 73: "中雪", 75: "大雪",
            80: "阵雨", 81: "阵雨", 82: "强阵雨",
            95: "雷阵雨", 99: "雷暴",
        }

        return {
            "ok": True,
            "city": resolved_city,
            "temperature": current["temperature_2m"],
            "feels_like": current["apparent_temperature"],
            "condition": conditions.get(code, "未知"),
            "units": units,
        }

    except Exception as e:
        return {"ok": False, "error": f"API 调用失败: {e}"}


agent = LlmAgent(
    name="weather_agent",
    model="gemini-2.5-flash",
    instruction=(
        "你是天气助手。用户问天气时, 调用 get_weather。"
        "回答要简洁自然, 包含温度、体感、天气状况。"
        "如果工具返回 ok=False, 友好告知原因。"
    ),
    tools=[get_weather],
)


async def main() -> None:
    question = sys.argv[1] if len(sys.argv) > 1 else "北京今天天气怎么样?"

    session_service = InMemorySessionService()
    session = await session_service.create_session(
        app_name="weather", user_id="demo_user"
    )
    runner = Runner(agent=agent, app_name="weather", session_service=session_service)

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
    print()


if __name__ == "__main__":
    if not os.getenv("GOOGLE_API_KEY"):
        print("❌ 请先配置 GOOGLE_API_KEY")
        sys.exit(1)
    asyncio.run(main())
