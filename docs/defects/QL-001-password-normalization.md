# QL-001 — Login accepted a modified password with surrounding spaces removed

| Field | Value |
|---|---|
| Type | Authentication / credential integrity |
| Severity | High (incorrect credential comparison) |
| Priority | P1 |
| Requirement | AUTH-02 |
| Status | Fixed; retest passed in local HTTP suite |
| Environment | Local QualityLab HTTP service, disposable SQLite database, Python requests |

## Reproduction before fix

1. Register a fresh local fixture account with a password containing two leading and two trailing spaces.
2. Submit login using the same middle text without those spaces.
3. Observe response status.

**Expected:** HTTP 401 because the submitted password differs; exact password still authenticates.

**Observed before fix:** registration HTTP 201; modified password login HTTP 200. This was reproduced in a local execution during development.

## Root cause and resolution

The shared text-validation function trimmed every string, including passwords. The password fields now explicitly disable trimming while username and business-text normalization retain their intended behaviour. Salted hash and constant-time comparison remain in place.

## Retest evidence

`tests/python/test_http_contract.py::test_api26_password_exact_match` verifies registration (201), modified password rejection (401), and exact match (200). The test passed in the full 48-case local database/HTTP run. [JUnit report](../evidence/local-junit.xml).

No production incident or externally discovered vulnerability is claimed.
