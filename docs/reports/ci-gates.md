# CI security gates

| Check | Result that blocks | Warning only |
|---|---|---|
| Gitleaks, full history | Any detected secret | None |
| pip-audit | Any known vulnerability | None |
| npm audit | High or critical | Moderate and low |
| Security tests | Any failed check | None |
| Trivy image scan | Fixable high or critical | Unfixed and lower severities (not reported) |

Trivy is pinned to 0.69.3, a release reported safe after the March 2026 supply-chain compromise.
