#!/bin/bash
# Deploy the evaluation report to Cloud Run.
# Usage: bash eval/deploy.sh

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ID="lufeng-demo"
REGION="us-central1"
SERVICE_NAME="dl2-eval-report"

cd "$SCRIPT_DIR"

if [ ! -f report.html ]; then
  echo "Error: report.html not found. Run the eval pipeline first:"
  echo "  python3 eval/run_eval.py && python3 eval/generate_report.py"
  exit 1
fi

echo ">>> Deploying to Cloud Run ($SERVICE_NAME in $PROJECT_ID / $REGION)..."

gcloud run deploy "$SERVICE_NAME" \
  --project="$PROJECT_ID" \
  --region="$REGION" \
  --source="$SCRIPT_DIR" \
  --port=8080 \
  --allow-unauthenticated \
  --memory=256Mi \
  --cpu=1 \
  --min-instances=0 \
  --max-instances=1 \
  --quiet

URL=$(gcloud run services describe "$SERVICE_NAME" \
  --project="$PROJECT_ID" \
  --region="$REGION" \
  --format="value(status.url)")

echo ""
echo "Report deployed successfully!"
echo "URL: $URL"
