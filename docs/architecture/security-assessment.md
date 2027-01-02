# Security assessment

## Attack surface
| Surface | Who can reach it | Control |
|---|---|---|
| `/` static files | Anyone | No secrets in bundle; dotfiles return 404 |
| `POST /api/login` | Anyone | Argon2, 5 per minute per IP |
| `POST /api/generate`, `GET /api/jobs/{id}`, `GET /api/me` | Logged-in user | Token, validation, ownership, RLS |
| `GET /api/admin/jobs` | Admin | Role check |
| `/metrics` | Internal | Blocked at Nginx |
| Postgres, Redis | Internal | Private network, passwords |
| Grafana, Prometheus, Alertmanager | This machine | Bound to 127.0.0.1; only Grafana has a login |

Data stores: Postgres and Redis. No file storage (video is simulated). Third parties: GitHub and container registries.

## Asset, threat, control, evidence
```mermaid
flowchart LR
  A1[Job records] --> T1[Other user reads them] --> C1[Ownership check and RLS] --> E1[security-after.txt]
  A2[Credits] --> T2[Double or false charge] --> C2[Reserve, capture, idempotency] --> E2[step5-results.txt]
  A3[API] --> T3[Bulk scraping] --> C3[Rate limit and alert] --> E3[scraping.md]
  A4[Code and images] --> T4[Known vulnerabilities] --> C4[CI scans] --> E4[findings.md]
  A5[Secrets] --> T5[Committed or bundled] --> C5[gitignore, Gitleaks, bundle check] --> E5[CI run]
```

## Risk that remains
| Risk | Likelihood | Impact | Rating |
|---|---|---|---|
| Slow or distributed scraping | High | Medium | High |
| Injection in the API could read user rows or change reserved credits | Low | High | Medium |
| No TLS or public edge protection | Certain if published as is | High | Must fix before publishing |
| Stolen token used for up to 30 minutes | Low | Medium | Low |

## What an AI agent or unauthorised user can do
- **See:** the login page, frontend code and API route names. Anything sent to the browser should be treated as public.
- **Access:** without an account, only login and static files. With an account, its own jobs and credit balance; tested cross-user reads returned 404.
- **Extract:** its own data, as fast as the rate limit allows, or slowly without being noticed. Prompts and business rules stay on the server (this demo has no real ones).
- **To reduce risk:** ownership checks and RLS, small responses, rate limits and quotas, alerts, and a WAF with bot challenges (not configured here).
