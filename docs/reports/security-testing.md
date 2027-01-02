# Security test method

All tests ran against this local app with fictional users.

1. `security/tests/security-test.sh`: tokens, cross-user access, roles, injected fields, RLS, table drop, bundle contents, dotfiles.
2. First run: 3 failures. Two were real (dotfile paths returned 200). One was a bug in the test script. Final run: 0 failures.
3. Dependency and image scans in CI found vulnerable packages, which were upgraded (see findings.md).
4. Scraping: 500 requests gave 500 successes without the API limit, and 23 successes with 477 rejections with it.
