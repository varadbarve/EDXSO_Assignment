# Findings register

| ID | Severity | Asset | Evidence | Business impact | Fix | Owner | Retest |
|---|---|---|---|---|---|---|---|
| F1 | Low | Nginx edge | Dotfile paths returned 200 with the home page (security-before.txt) | No file was exposed, but scanners cannot tell, and a file added to the web root later would be served | Return 404 for dotfile paths | Varad | See security-after.txt |
| F2 | Critical | API dependencies | GitHub Dependabot: 16 alerts (1 critical, 5 high, 9 moderate, 1 low); pip-audit-before.txt | Known flaws in the token and web framework libraries | Upgrade PyJWT, FastAPI and Starlette | Varad | See pip-audit-after.txt |
| F3 | High | API container image | CI Trivy scan: CVE-2025-47273 in setuptools 70.3.0 | Known path traversal flaw shipped in the image | Remove pip from the runtime image | Varad | See the next CI run |
| F4 | Critical | Nginx edge image | CI Trivy scan: 14 findings (5 critical, 9 high) | Known nginx flaws in the public-facing server | Use Alpine base with patched nginx package | Varad | See the next CI run |
| F5 | High | Database roles | privilege-before.txt: API role could set a user to admin | An injection flaw could grant admin or free credits | Column-level UPDATE grants | Varad | privilege-after.txt: permission denied |

Note: the "cannot drop tables" FAIL in security-before.txt was a bug in the test script (pipefail), fixed before the final run.
