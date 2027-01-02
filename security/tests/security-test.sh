#!/usr/bin/env bash
set -uo pipefail
cd "$(dirname "$0")/../.."
URL=http://localhost:8080
env_value() { grep "^$1=" .env | cut -d= -f2; }
PASS=$(env_value SEED_PASSWORD)
FAILED=0
check() {
  local result=PASS
  [ "$2" = "$3" ] || { result=FAIL; FAILED=$((FAILED + 1)); }
  printf '%s | %s | want %s | got %s\n' "$result" "$1" "$2" "$3"
}
login() {
  curl -s $URL/api/login -H 'Content-Type: application/json' \
    -d "{\"email\":\"$1@example.test\",\"password\":\"$PASS\"}" | cut -d'"' -f4
}
code() { curl -s -o /dev/null -w '%{http_code}' "$@"; }
post() {
  code $URL/api/generate -H "Authorization: Bearer $ALICE" -H "Idempotency-Key: $1" \
    -H 'Content-Type: application/json' -d "$2"
}
app_sql() {
  docker compose exec -T -e PGPASSWORD="$(env_value APP_DB_PASSWORD)" postgres \
    psql -h 127.0.0.1 -U app_rw -d studio -qtA -c "$1" 2>&1
}

ALICE=$(login alice)
BOB=$(login bob)
[ -n "$ALICE" ] && [ -n "$BOB" ] || { echo "Login failed. Wait a minute and retry."; exit 1; }
RUN=$(date +%s)
JOB=$(curl -s $URL/api/generate -H "Authorization: Bearer $ALICE" -H "Idempotency-Key: sec-$RUN" \
  -H 'Content-Type: application/json' -d '{"prompt":"demo"}' | cut -d'"' -f4)
EXPIRED=$(docker compose exec -T api python -c \
  "import jwt,os; print(jwt.encode({'sub':'1','role':'user','exp':1}, os.environ['JWT_SECRET'], algorithm='HS256'))" | tr -d '\r')
BOB_ID=$(docker compose exec -T postgres psql -U postgres -d studio -tA -c "SELECT id FROM users WHERE email='bob@example.test'")

echo "Run at $(date -u '+%F %T') UTC"
check "No token" 401 "$(code $URL/api/jobs/$JOB)"
check "Tampered token" 401 "$(code $URL/api/jobs/$JOB -H "Authorization: Bearer ${ALICE}x")"
check "Expired token" 401 "$(code $URL/api/jobs/$JOB -H "Authorization: Bearer $EXPIRED")"
check "Owner reads own job" 200 "$(code $URL/api/jobs/$JOB -H "Authorization: Bearer $ALICE")"
check "Other user reads job" 404 "$(code $URL/api/jobs/$JOB -H "Authorization: Bearer $BOB")"
check "User calls admin route" 403 "$(code $URL/api/admin/jobs -H "Authorization: Bearer $ALICE")"
check "Injected cost" 422 "$(post cost-$RUN '{"prompt":"d","cost":0}')"
check "Injected user_id" 422 "$(post uid-$RUN '{"prompt":"d","user_id":2}')"
check "RLS hides other user's job" 0 "$(app_sql "BEGIN; SELECT set_config('app.user_id','$BOB_ID',true); SELECT count(*) FROM jobs WHERE id='$JOB'; COMMIT" | tail -n 1)"
check "App role cannot drop tables" denied "$([[ $(app_sql 'BEGIN; DROP TABLE jobs CASCADE; ROLLBACK') == *"must be owner"* ]] && echo denied || echo allowed)"
check "No secrets or localhost in bundle" clean "$(docker compose exec -T edge grep -rqE "localhost|127\.0\.0\.1|$(env_value JWT_SECRET)|$PASS" /usr/share/nginx/html && echo found || echo clean)"
check "Request /.env" 404 "$(code $URL/.env)"
check "Request /.git/config" 404 "$(code $URL/.git/config)"
echo "Failed checks: $FAILED"
exit $((FAILED > 0))
