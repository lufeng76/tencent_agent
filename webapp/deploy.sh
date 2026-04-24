#!/bin/bash
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ID="lufeng-demo"
REGION="us-central1"
SERVICE_NAME="dl2-chat-app"

cd "$SCRIPT_DIR"

echo ">>> Deploying to Cloud Run ($SERVICE_NAME in $PROJECT_ID / $REGION)..."

gcloud run deploy "$SERVICE_NAME" \
  --project="$PROJECT_ID" \
  --region="$REGION" \
  --source="$SCRIPT_DIR" \
  --port=8080 \
  --allow-unauthenticated \
  --memory=512Mi \
  --cpu=1 \
  --min-instances=0 \
  --max-instances=2 \
  --timeout=600 \
  --quiet

URL=$(gcloud run services describe "$SERVICE_NAME" \
  --project="$PROJECT_ID" \
  --region="$REGION" \
  --format="value(status.url)")

echo ""
echo "Chat app deployed successfully!"
echo "URL: $URL"
