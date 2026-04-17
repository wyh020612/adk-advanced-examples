#!/usr/bin/env bash
# Chapter 05 — 一键部署到 Google Cloud Run
#
# 前置:
#   1. gcloud CLI 已登录:  gcloud auth login
#   2. 已选项目:           gcloud config set project YOUR_PROJECT
#   3. 启用 Cloud Run API: gcloud services enable run.googleapis.com
#
# 用法:
#   ./cloud_run.sh [service-name]
#
# 示例:
#   ./cloud_run.sh my-search-agent
set -euo pipefail

SERVICE_NAME="${1:-adk-demo-agent}"
REGION="${GCP_REGION:-us-central1}"
PROJECT="$(gcloud config get-value project)"

if [ -z "$PROJECT" ]; then
  echo "❌ 未设置 Google Cloud 项目: gcloud config set project YOUR_PROJECT"
  exit 1
fi

if [ -z "${GOOGLE_API_KEY:-}" ]; then
  echo "❌ 需要环境变量 GOOGLE_API_KEY"
  exit 1
fi

echo "🚀 部署到 Cloud Run"
echo "   项目:    $PROJECT"
echo "   服务:    $SERVICE_NAME"
echo "   区域:    $REGION"
echo ""

# 方案 A: 用 ADK 官方命令(推荐, 自动处理 Dockerfile + 依赖)
echo "━━━ 方案 A: adk deploy (推荐) ━━━"
adk deploy cloud_run \
  --project="$PROJECT" \
  --region="$REGION" \
  --service_name="$SERVICE_NAME" \
  --app_name="$SERVICE_NAME" \
  --with_ui \
  .

# 方案 B: 手动 gcloud(如果 adk deploy 不适合你的场景)
# 取消注释下面的命令:
#
# gcloud run deploy "$SERVICE_NAME" \
#   --source=. \
#   --region="$REGION" \
#   --allow-unauthenticated \
#   --set-env-vars="GOOGLE_API_KEY=$GOOGLE_API_KEY" \
#   --memory=1Gi \
#   --cpu=1 \
#   --max-instances=10

echo ""
echo "✓ 部署完成"
echo ""
echo "获取服务 URL:"
echo "  gcloud run services describe $SERVICE_NAME --region=$REGION --format='value(status.url)'"
