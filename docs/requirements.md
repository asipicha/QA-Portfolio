# Business requirements and acceptance criteria

| ID | Requirement | Acceptance criteria |
|---|---|---|
| AUTH-01 | Account and session | Unique case-insensitive username; valid credentials return session; wrong or missing credentials rejected; logout revokes session |
| AUTH-02 | Credential integrity | Passwords are compared exactly, salted and hashed; API responses never expose stored hashes |
| CAT-01 | Catalog | Five seeded products, positive integer-cent prices; case-insensitive search; four deterministic sort choices |
| CART-01 | Cart lifecycle | One row per product and owner; 1–10 units; badge counts units; total equals sum of unit prices × quantities |
| ORD-01 | Checkout | Valid customer and postal code; nonempty cart; create order, snapshot prices, reduce stock and clear cart in one transaction |
| ORD-02 | Stock conflict | Reject a checkout when stock is no longer sufficient; do not create an order or clear the unsuccessful customer's cart |
| TASK-01 | Task lifecycle | Create, read, edit, complete, reopen, filter and delete a task; title 1–120 trimmed characters; description max 500; allowed priorities and statuses |
| ISO-01 | Ownership | Users cannot access or mutate each other's tasks, cart or order history; unknown/foreign task returns 404 |
| A11Y-01 | Basic usability | Labeled controls, clear focus order, keyboard navigation, alert/status semantics and mobile reflow |
| PERF-01 | Local performance | Five small read-only workloads with explicit response-time and error thresholds; no external load testing |

Prices are in demonstration USD; no money changes hands. Postal code accepts letters, digits, spaces and hyphens, 4–10 characters. Stock is shared inside a test database, but independent cases use disposable databases. No account lockout, password reset, real payments, external identity provider or production administration is implemented.
