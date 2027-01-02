# Known limitations

- Local only: no public deployment, TLS, Cloudflare, WAF or bot challenge.
- `users` has no RLS, so service roles can read every row, and the API role can still change reserved credits.
- The admin read policy trusts a setting made by the API.
- Rate limits are per IP and do not stop slow or distributed scraping.
- Scraping test repeatedly read one record; no pagination quota or canary record.
- Tokens cannot be revoked before they expire.
- Alerts go only to a log receiver. No paging.
- No automated deployment or rollback.
- Nginx master process and some third-party containers run with default users.
- Load test ran on one machine; usage figures were sampled when idle.
- Monitoring images were not scanned in CI (only API and edge images).
- A worker that is killed can still be counted as alive for a few minutes.
