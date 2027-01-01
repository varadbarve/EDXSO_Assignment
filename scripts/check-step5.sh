#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
PASS=$(grep '^SEED_PASSWORD=' .env | cut -d= -f2)
sql() { docker compose exec -T postgres psql -U postgres -d studio -tA -c "$1"; }
start() { docker compose up -d --build --wait > /dev/null 2>&1; sleep 5; }
token() {
  curl -sf localhost:8080/api/login -H 'Content-Type: application/json' \
    -d "{\"email\":\"probe@example.test\",\"password\":\"$PASS\"}" | cut -d'"' -f4
}
send() {
  curl -sf localhost:8080/api/generate -H "Authorization: Bearer $TOKEN" -H "Idempotency-Key: $1" \
    -H 'Content-Type: application/json' -d '{"prompt":"demo"}' | cut -d'"' -f4
}
await() {
  for _ in $(seq 1 100); do
    [ "$(sql "SELECT status FROM jobs WHERE id='$1'")" = "$2" ] && return 0
    sleep 3
  done
  echo "Timed out waiting for $2"; return 1
}
report() { echo "$1: $(sql "SELECT string_agg(kind, ',' ORDER BY id) FROM ledger WHERE job_id='$2'")"; }
RUN=$(date +%s)

export SLEEP_MIN=3 SLEEP_MAX=5 FAIL_RATE=0
start; TOKEN=$(token)
J=$(send "ok-$RUN"); await "$J" succeeded; report "success (want reserve,capture)" "$J"

N=$(for _ in $(seq 1 20); do send "same-$RUN" & done; wait)
echo "20 parallel requests, unique jobs (want 1): $(echo "$N" | grep -oE '[0-9a-f-]{36}' | sort -u | wc -l)"

export FAIL_RATE=1
start
J=$(send "fail-$RUN"); echo "waiting about 2 minutes for retries"; await "$J" failed
report "failure (want reserve,release)" "$J"

export FAIL_RATE=0 SLEEP_MIN=60 SLEEP_MAX=60 RUN_TIMEOUT=30 INTERVAL=5
start
J=$(send "kill-$RUN"); await "$J" running; docker compose kill worker > /dev/null 2>&1
await "$J" failed; report "killed worker (want reserve,release)" "$J"

unset SLEEP_MIN SLEEP_MAX FAIL_RATE RUN_TIMEOUT INTERVAL
start
docker compose logs --no-color worker reconciler > evidence/logs/step5.log
echo "Step 5 check finished"
