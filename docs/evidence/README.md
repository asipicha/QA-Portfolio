# Verification evidence

## Latest verified test-code baseline

[Run 47005269806](https://github.com/asipicha/QA-Portfolio/actions/runs/47005269806), commit `b0c5629`: all ten CI jobs passed after the test-code formatting changes, including 197 NUnit/pytest cases and the expanded 40-case screenshot/trace evidence gate. The separate [independent browser setup attempt](manual-browser-blocker.md) remained blocked by browser policy; manual UI execution is not claimed.

## Latest verified baseline

[Run 47002757271](https://github.com/asipicha/QA-Portfolio/actions/runs/47002757271), commit `850bdd7aca23ae87ca38dfd4e3b16a71fc198240`: all ten CI jobs completed successfully. 197 NUnit/pytest cases, 25 Newman requests with 44 assertions, five k6 workloads, and Docker health met their gates. The [permanent screenshot gallery](screenshots.md) preserves the eight PNGs from earlier successful run 46997313319. The [interactive API review](interactive-api-review.md) records 28 separate observations; the [Excel workbook](../QualityLab-Manual-QA.xlsx) summarizes the review and remaining manual browser scope.

## Expanded verified CI baseline

[Run 46995658808](https://github.com/asipicha/QA-Portfolio/actions/runs/46995658808), commit `754f76fb63a073fde86469f386d5768d8abb7b23`: all ten jobs completed successfully. The six original NUnit/pytest suites (163 cases) and advanced contract suite (34 cases) met their exact-count gates: **197/197 passed**. Newman, five k6 workloads, and Docker health also passed. All ten report artifacts were present at verification. This supersedes the earlier baseline below; manual execution is not implied by automated evidence.

## Verified GitHub Actions baseline

[Successful CI run 46992626017](https://github.com/asipicha/QA-Portfolio/actions/runs/46992626017), commit `1f175d2cab4a1b15a6d67d009c3d6999f5e5b123`. Completed on 2 December 2026 UTC.

| Suite | Observed result |
|---|---:|
| Selenium / Firefox | 40 passed |
| Playwright / Chromium | 40 passed |
| RestSharp / NUnit | 25 passed |
| Python HTTP contract | 28 passed |
| SQLite database | 20 passed |
| Accessibility smoke | 10 passed |
| **Total NUnit and pytest cases** | **163 passed** |
| Newman | 25 requests and 44 assertions; zero failures |
| k6 | Five local workload scenarios; job passed |
| Docker | Container health check passed |

All nine jobs completed successfully. Their logs and nine report artifacts are available on the linked run while GitHub retains them. Allure reports are downloadable artifacts, not a hosted site. The initial CI run failed during Playwright browser installation on Ubuntu 26.04; the workflow was corrected to use Ubuntu 24.04 for Python suites. The verified run includes this correction.

Manual test cases are designed and traceable, but a separate full manual execution is not claimed. These results validate the demonstration application in the specified test environment, not production readiness or comprehensive security/accessibility certification.

## Earlier local evidence

**Executed:** 20 database cases and 28 independent HTTP contract cases against disposable local SQLite databases and the real HTTP service. 48 tests passed, zero failed/skipped. See [local-junit.xml](local-junit.xml). This is an actual pytest report with host metadata removed, not a synthetic report. The initial local reproduction of QL-001 was followed by a regression test and successful retest.

**Blocked:** two representative Playwright cases were attempted with the installed Chromium browser; navigation failed at setup with `net::ERR_BLOCKED_BY_ADMINISTRATOR` on the local HTTP URL. The remaining browser cases and accessibility checks were not executed here. This is not evidence that the UI test cases fail or pass.

**Not executed:** .NET/Selenium/RestSharp (SDK and Firefox unavailable), Newman, k6, Docker and Allure report generation (required runtimes unavailable in this environment). The GitHub CI workflow is provided to execute them on a suitable runner. The completed GitHub baseline above supersedes these initial local execution limitations.

Local run environment: Python 3.13, pytest 9.0.2, requests 2.32.5. The supplied requirements pin a separate Python 3.12 CI toolchain, so the first GitHub run must independently verify that dependency set.

## Advanced regression local retest

The new 34-case suite initially returned 32 passing and two failing cases (ADV33–ADV34, resource ID overflow). After [QL-002](../defects/QL-002-resource-id-overflow.md) was corrected, all 34 new cases plus the original 48 HTTP/database cases passed together (82/82). The [sanitized local JUnit report](advanced-local-junit.xml) contains the actual runner results, with hostname metadata removed. Full CI is separate from this local evidence.
