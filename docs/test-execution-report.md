# Test execution report — verified regression baseline

| Field | Value |
|---|---|
| Application | QualityLab local demonstration target |
| Baseline | [bbe3df3](https://github.com/asipicha/QA-Portfolio/commit/bbe3df31bee643bb52478fd2f56235be4ac4d17a) |
| Full CI evidence | [Run 46997313319](https://github.com/asipicha/QA-Portfolio/actions/runs/46997313319) |
| Overall automated result | 10/10 successful jobs; 197/197 NUnit and pytest cases |
| Manual review status | 28/68 interactive HTTP cases passed; 40 browser cases not run independently |
| Release recommendation | Automated regression gate met for the demonstration scope; manual browser sign-off outstanding |

## Automated results

| Suite | Passed / executed | Evidence |
|---|---:|---|
| Selenium / Firefox | 40/40 | dotnet-Selenium TRX |
| Playwright / Chromium | 40/40 | python-playwright JUnit and Allure |
| RestSharp / NUnit | 25/25 | dotnet-API TRX |
| Python HTTP contract | 28/28 | python-http-contract JUnit and Allure |
| Database / SQLite | 20/20 | python-database JUnit and Allure |
| Accessibility smoke | 10/10 | python-accessibility JUnit and Allure |
| Advanced contract | 34/34 | python-advanced-contract JUnit and Allure |
| **Total** | **197/197** | Exact-count evidence gates |
| Postman / Newman | 25 requests, 44 assertions, zero failures | newman-results |
| k6 | Five bounded workloads passed | k6-results |
| Docker Compose | Container health passed | docker-health |

Eight genuine PNG captures were checked in the Playwright job and are preserved in Git. See [screenshot evidence](evidence/screenshots.md) and the original run artifacts. Counts are execution counts, not distinct business requirements. Newman assertions and k6 workloads are separate from NUnit/pytest totals.

## Independent execution

The [interactive API review](evidence/interactive-api-review.md) records 28 actual case observations. The [Excel workbook](QualityLab-Manual-QA.xlsx) and [manual log](manual-execution-log.csv) distinguish these from 40 not-run browser cases. Automated UI passes are not relabeled as manual passes.

## Defect disposition

| ID | Severity | Priority | Status | Regression |
|---|---|---|---|---|
| [QL-001](defects/QL-001-password-normalization.md) | High | P1 | Fixed; retest passed | API26 |
| [QL-002](defects/QL-002-resource-id-overflow.md) | S2 | P2 | Fixed; retest passed | ADV33–34 |

Both known defects were fixed and the linked CI baseline passed. No new defects were observed in the interactive API review. This does not establish that the application is defect-free.

## Residual risk

Manual browser exploration, wider browser/device coverage, production-grade security and a full accessibility audit remain outside the verified baseline. Performance smoke budgets are local, not production SLAs. This report is an evidence-based engineering summary, not a signed human acceptance report.
