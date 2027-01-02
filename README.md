# Demo Video Studio: DevSecOps assignment

A small fictional video generation app with a job queue, safe credit handling, monitoring and security checks. Video generation is simulated with a 30 to 90 second wait, and all users and data are fictional. It runs on your own machine.

## Requirements
- Docker with Compose v2, Git, Bash, curl and openssl.
- On Windows, use a WSL2 (Ubuntu) terminal with Docker Desktop WSL integration on. PowerShell will not run these commands.
- Free ports 8080, 3000, 9090 and 9093.
- The first build downloads large images and can take several minutes.

## Quick start
```bash
git clone https://github.com/varadbarve/EDXSO_Assignment.git
cd EDXSO_Assignment
bash scripts/gen-env.sh
docker compose up -d --build --wait
docker compose exec -T api python -m app.seed | docker compose exec -T postgres psql -q -v ON_ERROR_STOP=1 -U postgres -d studio
grep SEED_PASSWORD .env
```
Open http://localhost:8080, log in as `alice@example.test` with that password and click **Generate Video**. The job should reach `succeeded` within about 90 seconds.

Every clone generates its own passwords in `.env`, which is never committed.

## Accounts and addresses
| Account | Role | Starting credits |
|---|---|---|
| `alice@example.test`, `bob@example.test` | User | 100 |
| `admin@example.test` | Admin | 100 |
| `probe@example.test` | Used by the automated browser test | 1,000,000 |

All four use `SEED_PASSWORD`.

| Service | Address | Login |
|---|---|---|
| App | http://localhost:8080 | Above |
| Grafana, dashboard "EDXSO Studio" | http://localhost:3000/d/edxso | `admin` and `GRAFANA_PASSWORD` from `.env` |
| Prometheus alerts | http://localhost:9090/alerts | None |
| Alertmanager | http://localhost:9093 | None |

## Credits
A generation costs 10 credits. They are reserved when the job is created, charged only on success and released on failure. Credits do not refill. To top up a test account:
```bash
docker compose exec -T postgres psql -U postgres -d studio -c "UPDATE users SET balance = reserved + 100 WHERE email='alice@example.test';"
```

## Try the features
Run these from the project folder. Logins are limited to about 5 per minute, so wait a minute between test scripts.

**Security tests** (expect `Failed checks: 0`; each run uses some of Alice's credits):
```bash
bash security/tests/security-test.sh
```

**Credit handling** under success, duplicate requests, failure and a killed worker (about 5 minutes):
```bash
bash scripts/check-step5.sh
```

**A failing generation** seen in the browser (takes about 2 minutes with retries):
```bash
SLEEP_MIN=3 SLEEP_MAX=5 FAIL_RATE=1 docker compose up -d --wait
# click Generate Video and watch the job end as failed, with credits returned
docker compose up -d --wait
```

**The incident drill.** Deploy a broken frontend, watch `GenerateFunnelBroken` fire within about 3 minutes, then roll back:
```bash
docker compose build --build-arg VITE_API_URL=http://localhost:8000/api edge && docker compose up -d edge
# after the alert fires
docker compose build edge && docker compose up -d edge
```

**Worker alert.** `WorkerDown` should fire within a few minutes:
```bash
docker compose stop worker
docker compose start worker
```
Run the second command after you have seen the alert.

**Scraping and rate limit** (most of the 500 requests should get `429`):
```bash
bash security/scrape_sim.sh
```

**Load test** with 50 users (several minutes; `QueueBacklogHigh` may fire):
```bash
bash scripts/load-test.sh
```

## Logs
```bash
docker compose logs --tail 50 api worker reconciler
docker compose logs receiver
```
API and worker events are JSON lines. Search by `job_id` to follow one job.

## Troubleshooting
| Problem | What to do |
|---|---|
| `429` on login or requests | Rate limit. Wait a minute. |
| "Not enough credits" | Top up (see Credits). |
| `.env already exists` | Keep it, or for a clean start delete it together with the data (see below). |
| Database password errors after recreating `.env` | The old database keeps old passwords. Do a clean start. |
| Port already in use | Stop whatever is using ports 8080, 3000, 9090 or 9093. |
| `GenerateFunnelBroken` just after startup | Wait 2 minutes for the probe's first successful run. |
| A job stays `queued` | Check `docker compose ps` and the worker logs. |

## Stop and reset
```bash
docker compose stop          # pause, keeps data
docker compose start         # resume
docker compose down -v       # delete containers and all local data
rm .env                      # only after down -v, then repeat Quick start
```

## Documents and evidence
- [System and trust-boundary diagrams](docs/architecture/system.md)
- [Security assessment](docs/architecture/security-assessment.md)
- [Findings register](docs/reports/findings.md) and [test method](docs/reports/security-testing.md)
- [Load test](docs/reports/load-test.md) and [scraping test](docs/reports/scraping.md)
- [CI release gates](docs/reports/ci-gates.md)
- [Incident postmortem](docs/postmortem/incident.md)
- [Setup, deploy and rollback](docs/runbooks/setup-deploy-rollback.md) and [incident response](docs/runbooks/incident-response.md)
- [Known limitations](docs/reports/limitations.md)
- [AI use disclosure](docs/AI_USAGE.md)
- [Screenshots](evidence/screenshots) and [logs](evidence/logs)

## Measured results
| Area | Result |
|---|---|
| Incident drill | Alert fired 2 min 11 s after the broken deploy |
| Load, original rate limit | 21 of 50 accepted, 29 rate limited |
| Load, 5 to 10 workers (50 jobs) | Drain time 630 s to 323 s |
| Scraping | Successful reads 500 of 500 without the limit, 23 of 500 with it |
