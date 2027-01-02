# Load test: 50 users each creating one job at once

Change 1: burst for /api/generate raised from 20 to 60. Change 2: workers raised from 5 to 10.
Limitations: one load generator on the same machine, so one source IP; simulated 30 to 90 second generation; the health probe was paused.

## 1-baseline

```
Run: 1-baseline, workers: 5, UTC: 2027-01-02 03:25:30
Host: Linux 6.18.54.1-microsoft-standard-WSL2, CPUs: 12, RAM: 7.3Gi, Docker: 29.10.2
    generate_ms.............................................................: avg=43.11ms  min=201.12µs med=1.21ms   max=114.93ms p(90)=112.75ms p(95)=114.29ms
    jobs_accepted...........................................................: 21     180.672181/s
    jobs_rate_limited.......................................................: 29     249.499678/s
    http_req_failed.........................................................: 57.99% 29 out of 50
Queue samples (seconds, queued, running):
0, 17, 4
30, 17, 4
60, 13, 5
91, 12, 5
121, 8, 5
151, 6, 5
181, 4, 5
211, 3, 5
241, 0, 5
272, 0, 3
302, 0, 0
Container usage:
edxso-edge-1 cpu=0.00% mem=10.98MiB / 7.319GiB
edxso-api-1 cpu=0.05% mem=52.05MiB / 7.319GiB
edxso-postgres-1 cpu=0.01% mem=39.91MiB / 7.319GiB
edxso-redis-1 cpu=0.17% mem=8.75MiB / 7.319GiB
succeeded | failed | drain seconds | jobs per minute | max queue wait seconds
21|0|293|4.3|228
```

## 2-larger-burst

```
Run: 2-larger-burst, workers: 5, UTC: 2027-01-02 03:31:04
Host: Linux 6.18.54.1-microsoft-standard-WSL2, CPUs: 12, RAM: 7.3Gi, Docker: 29.10.2
    generate_ms.............................................................: avg=230.8ms min=111.33ms med=247.69ms max=259.67ms p(90)=257.39ms p(95)=258.67ms
    jobs_accepted...........................................................: 50    191.66479/s
    http_req_failed.........................................................: 0.00% 0 out of 50
Queue samples (seconds, queued, running):
0, 46, 4
30, 46, 4
60, 42, 5
90, 40, 5
121, 38, 5
151, 35, 5
181, 31, 5
211, 28, 5
241, 26, 5
271, 22, 5
302, 19, 5
332, 19, 5
362, 14, 5
392, 12, 5
422, 10, 5
452, 8, 5
483, 5, 5
513, 3, 5
543, 2, 5
573, 0, 2
603, 0, 1
633, 0, 0
Container usage:
edxso-edge-1 cpu=0.00% mem=10.82MiB / 7.319GiB
edxso-api-1 cpu=0.06% mem=56.1MiB / 7.319GiB
edxso-postgres-1 cpu=0.01% mem=39.34MiB / 7.319GiB
edxso-redis-1 cpu=0.16% mem=9.645MiB / 7.319GiB
succeeded | failed | drain seconds | jobs per minute | max queue wait seconds
50|0|630|4.8|556
```

## 3-ten-workers

```
Run: 3-ten-workers, workers: 10, UTC: 2027-01-02 03:41:57
Host: Linux 6.18.54.1-microsoft-standard-WSL2, CPUs: 12, RAM: 7.3Gi, Docker: 29.10.2
    generate_ms.............................................................: avg=350.88ms min=223.57ms med=366.62ms max=374.14ms p(90)=372.43ms p(95)=373.77ms
    jobs_accepted...........................................................: 50    133.133439/s
    http_req_failed.........................................................: 0.00% 0 out of 50
Queue samples (seconds, queued, running):
0, 41, 9
31, 40, 10
61, 33, 10
91, 28, 10
121, 23, 10
151, 20, 10
181, 13, 10
212, 11, 10
242, 3, 10
272, 0, 6
302, 0, 1
332, 0, 0
Container usage:
edxso-edge-1 cpu=0.00% mem=10.72MiB / 7.319GiB
edxso-api-1 cpu=0.08% mem=57.2MiB / 7.319GiB
edxso-postgres-1 cpu=1.00% mem=35.3MiB / 7.319GiB
edxso-redis-1 cpu=0.15% mem=9.121MiB / 7.319GiB
succeeded | failed | drain seconds | jobs per minute | max queue wait seconds
50|0|323|9.3|252
```

Note: CPU and memory figures were sampled after each queue drained, so they show idle usage, not usage under load. Worker containers were not sampled.
