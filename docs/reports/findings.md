# Findings register

| ID | Severity | Asset | Evidence | Business impact | Fix | Owner | Retest |
|---|---|---|---|---|---|---|---|
| F1 | Low | Nginx edge | Dotfile paths returned 200 with the home page (security-before.txt) | No file was exposed, but scanners cannot tell, and a file added to the web root later would be served | Return 404 for dotfile paths | Varad | See security-after.txt |

Note: the "cannot drop tables" FAIL in security-before.txt was a bug in the test script (pipefail), fixed before the final run.
