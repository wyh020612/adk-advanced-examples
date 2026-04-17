# Chapter 05 — 一键部署

## 三种部署目标对比

| 目标 | 计费 | 适合 |
|------|------|------|
| **Cloud Run** | 按请求 · 闲置免费 | 个人项目 · 低流量 |
| **Vertex AI Agent Engine** | 按资源 · 预留 | 生产级 · 带监控/扩缩容 |
| **本地 Docker** | 零成本 | 内网部署 · 自主可控 |

## 文件

- [`agent.py`](./agent.py) — 要部署的 Agent(一个简单搜索助手)
- [`Dockerfile`](./Dockerfile) — 手写版,方便理解
- [`requirements.txt`](./requirements.txt) — Python 依赖
- [`cloud_run.sh`](./cloud_run.sh) — Cloud Run 部署脚本

## 用法

### 方案 A: ADK 官方命令(推荐)

```bash
export GOOGLE_API_KEY=your_key
gcloud config set project YOUR_PROJECT
./cloud_run.sh my-search-agent
```

### 方案 B: 本地 Docker

```bash
docker build -t adk-agent .
docker run -p 8080:8080 -e GOOGLE_API_KEY=your_key adk-agent

# 测试:
curl http://localhost:8080/apps/adk-agent/...
```

### 方案 C: Vertex AI Agent Engine

```bash
adk deploy vertex \
  --project=$GOOGLE_CLOUD_PROJECT \
  --region=us-central1 \
  --app_name=my-agent \
  .
```
