# Interactive API review — 3 December 2026

**Outcome: 28/28 observed API scenarios matched their expected behavior.** This is an independent, tool-assisted HTTP review, performed by sending individual requests and inspecting responses, not by running the existing pytest, NUnit or Newman suites. It is not a human tester sign-off or manual browser execution.

- Target: disposable loopback HTTP service and fresh SQLite database.
- Source: commit [bbe3df3](https://github.com/asipicha/QA-Portfolio/commit/bbe3df31bee643bb52478fd2f56235be4ac4d17a); server, database module and schema Git blob hashes checked against the repository before execution.
- Client: Python requests 2.32.5. Sessions were explicitly created, revoked and replaced as needed.
- Test data: isolated synthetic accounts explore_primary, explore_second and explore_exact; no production data.
- Evidence: actual response statuses and relevant response fields transcribed from the interactive requests; tokens and credentials omitted. No fabricated screenshot, timing or human signature.
- Scope: API01–API28 from the [manual catalogue](../manual-test-cases.csv). The 40 browser scenarios remain not run independently.

## Observations

| Case | Observed actual result | Outcome |
|---|---|---|
| API01 | GET /health returned 200; status=ok. | Pass |
| API02 | Registration returned 201, id 1 and username explore_primary; no password hash. | Pass |
| API03 | Repeating the registration returned 409: Username already exists. | Pass |
| API04 | Username ab with short password returned 400: username must contain 3-40 characters. | Pass |
| API05 | Valid credentials returned 200 and a nonempty token; the token was redacted from evidence. | Pass |
| API06 | Wrong password returned 401: Invalid credentials. | Pass |
| API07 | GET /api/tasks without authentication returned 401. | Pass |
| API08 | Logout returned 200; GET /api/me with the revoked token returned 401. | Pass |
| API09 | After a fresh login, profile returned 200, id 1 and own username; no hash. | Pass |
| API10 | Catalogue returned 200, five products and positive prices 2499; 599; 1599; 3499; 2999 cents. | Pass |
| API11 | Descending sort returned 200; prices 3499; 2999; 2499; 1599; 599 cents. | Pass |
| API12 | Search MUG returned 200 and only Travel Mug. | Pass |
| API13 | Invalid sort returned 400: Invalid sort. | Pass |
| API14 | Two PUTs returned 200; GET cart returned one Notebook row, count 3, total 1797 cents. | Pass |
| API15 | Quantity 0 returned 400: Quantity must be 1-10. | Pass |
| API16 | Product 999 returned 404: Product not found. | Pass |
| API17 | DELETE returned 200; GET cart returned empty items, count 0, total 0. | Pass |
| API18 | Checkout with an empty cart returned 400: Cart is empty. | Pass |
| API19 | Checkout returned 201, order 1, total 1198 cents; cart empty and order history contained that order. | Pass |
| API20 | Create returned 201; Review title, Verify release description, high priority and open status. | Pass |
| API21 | GET own task returned 200 and title Review. | Pass |
| API22 | PUT returned 200; title Review updated and status done. | Pass |
| API23 | DELETE returned 200; subsequent GET returned 404. | Pass |
| API24 | Whitespace title returned 400: title must contain 1-120 characters. | Pass |
| API25 | Second account GET, PUT and DELETE returned 404; original owner GET returned 200 and unchanged Private task. | Pass |
| API26 | Registration with surrounding spaces returned 201; stripped password login 401; exact password login 200. | Pass |
| API27 | Both users reserved 10 USB Hubs; first checkout 201, second 409; second cart count 10, total 34990, no orders; stock 0. | Pass |
| API28 | JSON array registration returned 400: JSON object required. | Pass |

## Risk-focused follow-up

API25 confirmed cross-account task reads, writes and deletes returned 404 and the original record was unchanged. API26 independently retested [QL-001](../defects/QL-001-password-normalization.md). API27 demonstrated rejection of a stale stock reservation without creating a second order or removing the losing account's cart. This is a sequential stock-conflict review, not a simultaneous-load test; simultaneous contention is covered by ADV26.

The [execution log](../manual-execution-log.csv) records these 28 observations. No additional defects were observed in this session. A separate human/manual browser sign-off is still outstanding.
