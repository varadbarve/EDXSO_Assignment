# Blameless postmortem: Generate Video outage (fictional incident from the brief)

## Summary
A manually deployed frontend called `http://localhost:8000/api`. Sign-ups kept working, but every Generate Video click failed while credits were still deducted. The old version was restored about four hours after the deploy.

## Impact
- 312 failed generations between 10:05 and 14:10 IST.
- Credits deducted and not refunded at the time of restoration.
- The number of affected users is not given in the brief.
- Detection relied on a customer, which damages trust.

## Timeline (IST, Friday)
| Time | Event |
|---|---|
| 10:05 | New frontend deployed manually |
| 10:20 | Sign-ups continue; every Generate click fails; credits still deducted |
| 12:40 | First complaint arrives by WhatsApp (2 h 35 min after deploy) |
| 13:30 | Developer finds the localhost API address (50 min after the complaint) |
| 14:10 | Old version restored manually |

## Root cause
A development API address was built into the production frontend. In each visitor's browser, `localhost` means the visitor's own computer, so the request never reached the server.

## Contributing factors
- The build accepted a development address, and nothing checked the built files.
- Deployment was manual, with no post-deploy test or quick rollback.
- Credits were deducted before a generation succeeded.

**Assumption:** the brief does not say how credits were deducted when requests went to localhost. This postmortem assumes a separate, reachable call deducted them before the generate request. This must be confirmed against the real system.

## Detection gap
Server error alerts would not have fired, because failed requests never reached the server. No test exercised the real user journey.

## Corrective actions
| # | Action | Owner (role) | Priority | Status in this demo |
|---|---|---|---|---|
| 1 | Browser test that clicks Generate every minute, with an alert | Platform engineer | P0 | Done |
| 2 | Charge credits only on success, with a ledger | Backend engineer | P0 | Done |
| 3 | Fail CI if the built frontend contains localhost | Platform engineer | P0 | Done |
| 4 | Refund the 312 failed generations and tell affected users | Support lead and backend engineer | P0 | Plan only |
| 5 | Automated deploy with a post-deploy check and one-command rollback | Platform engineer | P1 | Not done |
| 6 | Send alerts to a person (chat or phone), not only a log | On-call owner | P1 | Not done |
| 7 | No Friday deploys without a named person watching | Engineering lead | P2 | Process proposal |

## What would have prevented or shortened it
- **Prevented:** the CI bundle check, provided the deploy can only use builds that passed CI.
- **Shortened:** the Generate probe. In the drill it fired 2 minutes 11 seconds after a broken build was deployed (12:57:57 to 13:00:08 UTC). The later rollback was part of the drill.
- **Limited the damage:** reserve and capture, which never charges for a request that does not arrive.

## Finding affected users and refunding
1. Take a database backup and keep the logs before changing anything.
2. List every deduction between 10:05 and 14:10 that has no completed video. Do not rely only on server job rows, since requests did not arrive.
3. Reconcile the list against the 312 failures and investigate any difference.
4. Refund each deduction once, inside a transaction, with a unique key per original deduction so a rerun cannot refund twice.
5. Check balances and totals, then notify each user.

Illustrative query for a hypothetical old schema:

```sql
SELECT d.id, d.user_id, d.amount
FROM credit_deductions d
LEFT JOIN videos v ON v.deduction_id = d.id AND v.status = 'completed'
WHERE d.created_at >= :incident_start AND d.created_at < :incident_end
  AND v.id IS NULL;
```
