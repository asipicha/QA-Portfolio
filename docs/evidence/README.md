# Verification evidence for the initial project package

**Executed:** 20 database cases and 28 independent HTTP contract cases against disposable local SQLite databases and the real HTTP service. 48 tests passed, zero failed/skipped. See [local-junit.xml](local-junit.xml). This is an actual pytest report with host metadata removed, not a synthetic report. The initial local reproduction of QL-001 was followed by a regression test and successful retest.

**Blocked:** two representative Playwright cases were attempted with the installed Chromium browser; navigation failed at setup with `net::ERR_BLOCKED_BY_ADMINISTRATOR` on the local HTTP URL. The remaining browser cases and accessibility checks were not executed here. This is not evidence that the UI test cases fail or pass.

**Not executed:** .NET/Selenium/RestSharp (SDK and Firefox unavailable), Newman, k6, Docker and Allure report generation (required runtimes unavailable in this environment). The GitHub CI workflow is provided to execute them on a suitable runner. No GitHub run or pass status is claimed until it actually occurs.

Local run environment: Python 3.13, pytest 9.0.2, requests 2.32.5. The supplied requirements pin a separate Python 3.12 CI toolchain, so the first GitHub run must independently verify that dependency set.
