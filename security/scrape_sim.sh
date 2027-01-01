#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
URL=http://localhost:8080
TOTAL=500
PASS=$(grep '^SEED_PASSWORD=' .env | cut -d= -f2)
TOKEN=$(curl -sf $URL/api/login -H 'Content-Type: application/json' \
  -d "{\"email\":\"alice@example.test\",\"password\":\"$PASS\"}" | cut -d'"' -f4)
JOB=$(curl -sf $URL/api/generate -H "Authorization: Bearer $TOKEN" -H "Idempotency-Key: scrape-$(date +%s)" \
  -H 'Content-Type: application/json' -d '{"prompt":"demo"}' | cut -d'"' -f4)
START=$(date +%s.%N)
RESULT=$(seq $TOTAL | xargs -P 20 -I{} curl -s -o /dev/null -w '%{http_code}\n' $URL/api/jobs/$JOB \
  -H "Authorization: Bearer $TOKEN" | sort | uniq -c)
echo "Run at $(date -u '+%F %T') UTC, $TOTAL requests, 20 parallel"
echo "Seconds: $(echo "$(date +%s.%N) - $START" | awk '{print $1 - $3}')"
echo "$RESULT" | awk '{print "HTTP " $2 ": " $1}'
