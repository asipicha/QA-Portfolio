# Coverage and traceability

The manual catalogue defines 40 UI and 28 HTTP business scenarios. UI01–UI40 are implemented in Selenium/Firefox and Playwright/Chromium. API01–API25 are implemented in both RestSharp and Python HTTP; API26–API28 are additional Python regression checks. Named pytest parameters retain scenario IDs for sorting and database constraints. NUnit test names retain UI/API IDs. The 25-request Newman collection has its own sequential PM01–PM25 IDs and validates the same API requirements in a workflow-oriented manner.

| Requirement | UI IDs | API IDs | Additional evidence |
|---|---|---|---|
| AUTH-01 | UI01–UI07 | API01–API08, API28 | PM01–PM08; DB20; A11Y03–07 |
| AUTH-02 | — | API09, API26 | DB04–DB06; QL-001 |
| CAT-01 | UI08–UI14 | API10–API13 | PM09–PM12; DB01–03, DB07–08; k6 catalog/search |
| CART-01 | UI15–UI22 | API14–API17 | PM13–PM18; DB09–DB12, DB16; k6 cart |
| ORD-01 | UI23–UI28 | API18–API19 | PM19–PM20; DB17, DB19 |
| ORD-02 | — | API27 | DB17, DB19 |
| TASK-01 | UI29–UI40 | API20–API24 | PM21–PM25; DB13–DB15, DB18; k6 tasks |
| ISO-01 | — | API07, API25 | DB09, DB16, DB18, DB20 |
| A11Y-01 | — | — | A11Y01–A11Y10 |
| PERF-01 | — | — | k6 health, catalog, cart, tasks, search |

Manual execution status is intentionally separate from automated evidence. The test strategy lists exploratory areas that are not claimed as executed.

## Advanced regression extension

[ADV01–ADV34](advanced-regression.md) expands coverage for AUTH-01, AUTH-02, CART-01, ORD-01/02, TASK-01 and ISO-01. It includes a controlled simultaneous checkout, boundary partitions, preservation of persisted state, session expiry and the QL-002 regression. This is a separate 34-case automated suite, not a claim of 34 additional manually executed cases.
