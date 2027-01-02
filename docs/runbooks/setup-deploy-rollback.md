# Setup, deploy and rollback

Needs Git, Docker with Compose v2, openssl and curl. Runs locally.

## Setup
```bash
bash scripts/gen-env.sh
docker compose up -d --build --wait
docker compose exec -T api python -m app.seed | docker compose exec -T postgres psql -q -v ON_ERROR_STOP=1 -U postgres -d studio
```
App: http://localhost:8080. Users: alice, bob, admin, probe (`@example.test`), password `SEED_PASSWORD` in `.env`.
Grafana: http://localhost:3000. Prometheus: http://localhost:9090.

## Configuration
`.env.example` lists every secret name. `gen-env.sh` fills `.env` with random values. Optional: `WORKERS`, `FAIL_RATE`, `SLEEP_MIN`, `SLEEP_MAX`.
Database scripts in `infra/db` run only on an empty volume.

## Deploy
Only deploy a commit with a green CI run.
```bash
git pull && docker compose up -d --build --wait
docker compose logs --tail 5 probe
```

## Roll back
```bash
git log --oneline
git revert <bad-commit>
docker compose up -d --build --wait
```
Confirm the probe reports 202. Database changes are not rolled back by this.
