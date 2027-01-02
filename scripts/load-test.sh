#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
sql() { docker compose exec -T postgres psql -U postgres -d studio -qtA -c "$1"; }
RUN="manual-$(date +%s)"

docker compose up -d --wait > /dev/null 2>&1
trap 'docker compose start probe > /dev/null 2>&1' EXIT
docker compose stop probe > /dev/null 2>&1

sql "INSERT INTO users (email, password_hash, balance) SELECT 'load' || n || '@example.test', 'disabled', 1000000 FROM generate_series(1,50) n ON CONFLICT (email) DO NOTHING"
IDS=$(sql "SELECT string_agg(id::text, ',') FROM users WHERE email LIKE 'load%@example.test'")
TOKENS=$(docker compose exec -T api python -c "import jwt,os,time; print(','.join(jwt.encode({'sub':i,'role':'user','exp':int(time.time())+3600}, os.environ['JWT_SECRET'], algorithm='HS256') for i in '$IDS'.split(',')))" | tr -d '\r')
NETWORK=$(docker inspect "$(docker compose ps -q edge)" -f '{{range $name, $value := .NetworkSettings.Networks}}{{$name}}{{end}}')

docker run --rm --network "$NETWORK" -v "$PWD/loadtest/k6:/k6:ro" -e BASE_URL=http://edge -e RUN="$RUN" -e TOKENS="$TOKENS" \
  grafana/k6:1.0.0 run --quiet /k6/generate_jobs.js

echo "Waiting for the queue to drain"
while [ "$(sql "SELECT count(*) FROM jobs WHERE idempotency_key LIKE 'load-$RUN-%' AND status IN ('queued','running','retrying')")" != 0 ]; do
  sleep 15
done
sql "SELECT status, count(*) FROM jobs WHERE idempotency_key LIKE 'load-$RUN-%' GROUP BY status"
