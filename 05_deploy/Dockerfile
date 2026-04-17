# Chapter 05 — 本地 Docker 部署
# adk deploy 会生成类似的 Dockerfile, 这里手写版方便理解
FROM python:3.12-slim

WORKDIR /app

# 系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Python 依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Agent 代码
COPY agent.py .

# 环境变量在 docker run 时传入: -e GOOGLE_API_KEY=xxx
ENV PYTHONUNBUFFERED=1

# 启动 ADK API 服务器
EXPOSE 8080
CMD ["adk", "api_server", "--host", "0.0.0.0", "--port", "8080", "."]
