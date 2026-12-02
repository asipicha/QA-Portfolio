# Advanced regression and risk coverage

This independent API suite adds 34 parameterized/executable cases to the verified 163-case baseline. It tests failure-state integrity and concurrent behavior, not simply additional status-code checks.

| Cases | Requirement | Technique | Expected behavior |
|---|---|---|---|
| ADV01–04 | AUTH-01 | Boundary values: username 2, 3, 40, 41 characters | Only 3–40 accepted |
| ADV05–08 | AUTH-02 | Boundary values: password 7, 8, 128, 129 characters | Only 8–128 accepted; valid credentials authenticate |
| ADV09–13 | CART-01 | Invalid partitions: 0, 11, Boolean, fractional and string quantity | 400; existing cart unchanged |
| ADV14–17 | TASK-01 | Title lengths 0, 1, 120, 121 | Only 1–120 accepted; invalid requests persist nothing |
| ADV18–20 | TASK-01 | Description lengths 0, 500, 501 | Only 0–500 accepted |
| ADV21–22 | TASK-01 | Invalid priority/status updates | 400; record unchanged |
| ADV23 | AUTH-01 | Forced expiry of a disposable session | Previously valid token returns 401 |
| ADV24 | AUTH-01 | Two independent sessions | Logout revokes only the active token |
| ADV25 | ISO-01 | Two-account authorization | Second account cannot see or remove first account's cart or see its order |
| ADV26 | ORD-02 | Two simultaneous competing checkouts | One 201, one 409; no overselling; loser cart retained |
| ADV27 | ORD-01 | Repeat checkout of an emptied cart | No duplicate order |
| ADV28 | ORD-02 | Multi-item checkout with depleted stock | Entire unsuccessful checkout leaves cart, order history and other stock unchanged |
| ADV29 | AUTH-01 | Cookie flags and response headers | HttpOnly, SameSite, expiration, no-store, nosniff |
| ADV30 | AUTH-01 | Case-insensitive uniqueness | 409 for duplicate; one stored account |
| ADV31 | AUTH-01 | Malformed JSON | 400 JSON error |
| ADV32 | ORD-01 | Invalid postal code | 400; no order or cart mutation |
| ADV33–34 | ISO-01 / CART-01 | Out-of-range resource IDs | 404 JSON error rather than aborted connection; QL-002 retest |

[Executable test suite](../tests/python/test_advanced_contract.py) · [QL-002 defect](defects/QL-002-resource-id-overflow.md) · [Local JUnit evidence](evidence/advanced-local-junit.xml)

## Reproduce the results

From the repository root with the documented Python dependencies installed:

```bash
python -m pytest -q tests/python/test_advanced_contract.py tests/python/test_http_contract.py tests/python/test_database.py
```

All requests target disposable loopback test environments. The concurrency test uses two independent sessions and a synchronization barrier, then verifies database invariants. It demonstrates one controlled contention case, not a production load or security certification. The catalogue is a design/automation traceability record, not a claim of manual execution.
