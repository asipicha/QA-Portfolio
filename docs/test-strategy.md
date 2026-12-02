# Risk-based test strategy

## Objective and coverage

Evaluate authentication, core purchase flow, data persistence, task lifecycle, and authorization on a deterministic local system. Separate application failures from infrastructure or test failures. Test behaviour through the actual API and data store, not through an external dependency or fabricated pass labels.

| Risk | Impact | Test approach | Exit condition |
|---|---|---|---|
| Incorrect credentials/session handling | High | Positive/negative login, refresh, logout, token revocation | No critical authentication regression |
| Wrong price or stock update | High | UI checkout, HTTP contract, SQL reconciliation, failed transaction | Totals correct and atomicity verified |
| Access to another user's data | High | Two-user negative GET/PUT/DELETE plus scoped SQL checks | No cross-owner disclosure or mutation |
| Lost or corrupted tasks | High | CRUD, validation, status/filter and persistence cases | Core lifecycle passes |
| Unusable interface | Medium | Keyboard order, accessible names, live regions, small viewport | Targeted checks pass; limitations documented |
| Slow responses | Medium | Small bounded k6 workloads | Local thresholds pass; no production claims |

## Test design techniques

- Equivalence partitioning: valid/invalid authentication, task states, sort values, checkout input.
- Boundary value analysis: quantities 0, 1, 10 and 11; title/credential input constraints; price and stock checks.
- State transition: open → done → open; anonymous → authenticated → revoked; cart → order.
- Decision and business rule coverage: insufficient stock, empty cart, ownership, missing record, checkout rollback.
- Cross-browser execution: Selenium Firefox and Playwright Chromium implement the same UI business cases with independent frameworks; do not interpret this as 80 distinct business requirements.

## Test data and isolation

Unique fixture users; disposable SQLite database per pytest/.NET case; sequential Postman flow and performance scenario group each get their own temporary target. No production data. Expected prices are defined by the seeded business fixture and checked explicitly. Assertions validate both positive and negative outcomes; no generic retries to hide defects.

## Entry / exit

Entry: schema and fixture load, target health, dependency restore, browsers available. Exit: all expected cases execute, actual JUnit/TRX counters match counts, no skipped/failing cases, critical defect retests pass, and evidence is available. If a browser or dependency is unavailable, status is blocked rather than passed.

## Exploratory charters

1. Checkout: vary quantities, cancel, refresh, attempt duplicate submit; reconcile stock/order/cart.
2. Task board: long Unicode text, whitespace, invalid status, duplicate titles, rapid filtering, mobile layout.
3. Authentication: session expiry, wrong credential, refresh after logout; check accessible error and focus behaviour.
4. Data ownership: separate sessions and isolated carts/orders; attempt access to an ID owned by a different test account.

Record observations with exact environment, steps, expected and actual results. Do not mark unexecuted charters as passed.

## Advanced regression gate

The 34-case [advanced catalogue](advanced-regression.md) adds boundary partitions, state-preserving rejection, token expiry and independent session revocation, cart/order ownership, simultaneous checkout and malformed requests. ADV33–ADV34 reproduce and retest QL-002. Validate all 34 results in the independent CI evidence gate; do not treat a local retest as complete browser/CI verification.
