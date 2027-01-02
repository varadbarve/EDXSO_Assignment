# Incident response

1. **Triage:** check the firing alert and dashboard. Decide who is affected and name one incident lead.
2. **Contain:** roll back a bad release. For abuse, lower Nginx limits or block the address. Stop `edge` if data is exposed.
3. **Preserve evidence:** `docker compose logs --no-color > incident.log`, back up the database, note times in UTC. Do not run `down -v`.
4. **Remediate:** fix the cause. Trace requests by `request_id` or `job_id`. If a secret leaked, replace it (database passwords also need `ALTER ROLE`).
5. **Recover:** redeploy, confirm the probe and security tests pass, reconcile credits.
6. **Communicate:** tell affected users what happened, what was refunded and when the next update comes.
