# QL-002 — Out-of-range resource IDs cause an aborted HTTP connection

| Field | Detail |
|---|---|
| Severity / priority | S2 (API reliability) / P2 |
| Status | Fixed; local regression retest passed |
| Environment | Isolated QualityLab HTTP service, Python 3.13.5, disposable SQLite database |
| Related cases | ADV33, ADV34 |

## Reproduction

1. Start a fresh local target and authenticate a disposable test account.
2. Request `GET /api/tasks/9223372036854775808`.
3. Request `PUT /api/cart/9223372036854775808` with `{"quantity": 1}`.

Expected: HTTP 404 with a JSON error; the server remains available.

Observed before fix: both requests aborted with `RemoteDisconnected` rather than returning an HTTP response. The test runner recorded 32 passed, 2 failed. The server traceback ended with `OverflowError: Python int too large to convert to SQLite INTEGER`.

## Root cause and correction

The route parsed arbitrary decimal digits into Python integers and passed them to SQLite without checking its signed 64-bit key range. Validate positive IDs before database access; reject out-of-range values as missing resources (404). The validation also avoids converting very long digit strings to integers. No broad exception suppression is used.

## Retest

After the correction, the 34 advanced cases and the existing 48 HTTP/database cases were run together: **82 passed, zero failed or skipped**. See [actual local JUnit report](../evidence/advanced-local-junit.xml). Full CI for the revised code is a separate verification step.
