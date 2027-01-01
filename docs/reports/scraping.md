# Scraping test (own demo app only)

500 authenticated reads of one job, 20 in parallel. This measures request volume, not distinct records.

## Without API rate limit
```
Run at 2027-01-01 13:40:51 UTC, 500 requests, 20 parallel
Seconds: 1.95677
HTTP 200: 500
```

## With Nginx limit of 10 requests per second, burst 20
```
Run at 2027-01-01 13:42:26 UTC, 500 requests, 20 parallel
Seconds: 0.33286
HTTP 200: 23
HTTP 429: 477
```

## Detection
HighRequestVolume fires on high API request rate.

## Limitations
- Slow scraping under the limit is not blocked.
- The limit is per IP, so many addresses can get around it, and users sharing one address share it.
- A logged-in scraper can still read anything its account may read.
- There is no bot challenge or WAF. Cloudflare was not configured.
