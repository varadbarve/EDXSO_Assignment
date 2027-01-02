# System architecture

```mermaid
flowchart LR
  B[Browser] --> N[Nginx edge: static app, rate limits]
  N --> A[API: auth, validation, credits]
  A --> P[(Postgres)]
  A --> R[(Redis queue)]
  R --> W[Workers]
  W --> P
  C[Reconciler] --> P
  C --> R
  S[Browser probe] --> N
  M[Prometheus] --> A
  M --> S
  M --> AM[Alertmanager] --> L[Log receiver]
  G[Grafana] --> M
```

# Trust boundaries

```mermaid
flowchart LR
  subgraph U[Untrusted]
    B[Browser, AI agent, attacker]
  end
  subgraph F[front network]
    E[Nginx]
    A[API]
  end
  subgraph D[data network]
    P[(Postgres)]
    R[(Redis)]
    W[Workers and reconciler]
  end
  B -->|HTTP on localhost:8080| E
  E -->|/api only| A
  A -->|app_rw with RLS| P
  A --> R
  W -->|worker_rw| P
  W --> R
```

Prometheus also joins the front network, and monitoring ports are bound to 127.0.0.1.
