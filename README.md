# QA Engineering Portfolio — QualityLab

> **Independent QA practice project | Browser, API, database and non-functional testing**

C# / .NET 8 · Python · JavaScript · SQL · Selenium · Playwright · NUnit · pytest · RestSharp · Postman / Newman · k6 · Docker · Allure · GitHub Actions

QualityLab is a self-contained practice system for an e-commerce catalogue, cart, checkout and personal task workspace. It includes a real local HTTP service and a relational SQLite database, so automated tests exercise observable behaviour and persisted state rather than a set of canned mock responses. The web interface is the **application under test**, not a personal portfolio website.

## At a glance

[![QualityLab verification](https://github.com/asipicha/QA-Portfolio/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/asipicha/QA-Portfolio/actions/workflows/ci.yml)

| Test layer | Tools | Verified in CI |
|---|---|---:|
| UI regression / cross-browser | Selenium, Firefox, C#, NUnit | 40/40 passed |
| UI regression / cross-browser | Playwright, Chromium, Python, pytest | 40/40 passed |
| REST API | RestSharp, C#, NUnit | 25/25 passed |
| Independent HTTP contract regression | requests, Python, pytest | 28/28 passed |
| Database | SQLite, SQL, Python | 20/20 passed |
| Accessibility smoke | Playwright, Python | 10/10 passed |
| Advanced risk regression | pytest, HTTP, SQLite | 34/34 passed |
| **Automated test total** | **NUnit + pytest** | **197/197 passed** |
| API collection | Postman / Newman, JavaScript | 25 requests; 44 assertions passed |
| Performance smoke | k6, JavaScript | 5 workload scenarios; thresholds passed |
| Container verification | Docker Compose | Health check passed |

**Verified baseline:** [successful CI run — 10/10 jobs](https://github.com/asipicha/QA-Portfolio/actions/runs/47005269806) (commit `b0c5629`). Download JUnit, TRX, Allure, Newman and k6 reports from that run's artifacts. See [verification evidence](docs/evidence/README.md) for the recorded baseline and earlier local results.

The two UI suites deliberately run the same 40 business scenarios in different browsers and frameworks; REST clients overlap intentionally. Newman requests and k6 workloads are counted separately from the 197 automated test cases. The manual catalogue contains 68 designed cases: 28 completed interactive HTTP reviews and 40 browser cases not run independently. All application code, test data and tooling configuration are contained in this repository.

## Advanced regression extension

All **197 NUnit/pytest cases** passed in the linked CI baseline, including 34 advanced regressions. The advanced suite also passed locally together with all 48 original Python HTTP and database cases: **82/82**.

- [Advanced regression catalogue](docs/advanced-regression.md): boundary values, session expiry, ownership, concurrent stock contention, atomicity and malformed input.
- [QL-002 defect and verified local retest](docs/defects/QL-002-resource-id-overflow.md): resource ID overflow caused aborted connections; regression tests and range validation now prevent it.
- [Actual 82-case local JUnit report](docs/evidence/advanced-local-junit.xml).

## Browser evidence

Actual Chromium captures from [CI run 46997313319](https://github.com/asipicha/QA-Portfolio/actions/runs/46997313319). The screenshots are preserved in Git; they are not mockups or manual execution records.

| Successful authentication | Order confirmation |
|---|---|
| ![Product catalogue](docs/evidence/screenshots/UI01-catalogue.png) | ![Order confirmation](docs/evidence/screenshots/UI23-order-confirmation.png) |

[View all eight preserved screenshots and their provenance](docs/evidence/screenshots.md). The expanded CI workflow is configured to collect one screenshot and one replayable Playwright trace for each of the 40 UI cases; see the [case-by-case evidence index](docs/evidence/ui-evidence-index.md). The expanded evidence gate passed in the linked verified CI baseline: 40 screenshot/trace pairs.

## Test execution and manual QA

- [Download the Excel QA workbook](docs/QualityLab-Manual-QA.xlsx): summary dashboard, test cases, defect register and requirement traceability. 28 interactive API checks are recorded; 40 independent browser cases remain unexecuted.

- [Test execution report](docs/test-execution-report.md): verified release baseline, defect disposition and residual risks.
- [Interactive API review — 28/28](docs/evidence/interactive-api-review.md): actual individual HTTP response observations, separate from the automated suites.
- [Manual execution log](docs/manual-execution-log.csv): 28 recorded API outcomes and 40 outstanding independent browser cases.
- [Manual UI capture plan](docs/manual-ui-evidence.csv): separate evidence references for the 40 browser cases awaiting independent execution; automated images must not be used as manual sign-off.
- [Manual session setup](docs/manual-execution.md#quick-manual-session-desktop): start the disposable target and prepare accounts using one command. The independent browser review was blocked at setup; [environment evidence](docs/evidence/manual-browser-blocker.md).

## Recruiter quick tour

| Evidence | What it demonstrates |
|---|---|
| [Requirements](docs/requirements.md) and [test strategy](docs/test-strategy.md) | Risk-based test planning and acceptance criteria |
| [68 manual cases](docs/manual-test-cases.csv), [execution guide](docs/manual-execution.md) and [coverage matrix](docs/coverage.md) | Test design, priorities, steps, expected results and traceability |
| [Defect report and retest](docs/defects/QL-001-password-normalization.md) | A reproduced defect, root cause, fix and executable regression |
| [Selenium suite](tests/dotnet/SeleniumTests.cs) and [page object](tests/dotnet/WorkspacePage.cs) | C#, NUnit, Firefox, explicit waits, screenshot diagnostics |
| [Playwright suite](tests/python/test_ui.py) and [page object](tests/python/pages.py) | Python, browser contexts, role-based locators, traces |
| [RestSharp suite](tests/dotnet/ApiTests.cs) and [API contract](docs/api-contract.md) | Auth, CRUD, authorization and business assertions |
| [Postman collection](postman/QualityLab.postman_collection.json) | Sequential API flow, dynamic variables, response assertions |
| [Database tests](tests/python/test_database.py), [SQL examples](sql/analysis_queries.sql) | Constraints, transactions, joins, aggregates and reconciliation |
| [Performance](performance/qualitylab.js) and [accessibility](tests/python/test_accessibility.py) | Local load thresholds, keyboard and semantic checks |
| [Browser screenshot evidence](docs/evidence/screenshots.md) | Selected verified UI end states, captured during CI |
| [CI workflow](.github/workflows/ci.yml) and [runbook](docs/runbook.md) | Independent jobs, evidence gates and downloadable Allure reports |

## Quick start

Python 3.12, Git, and a terminal are sufficient for the actual local HTTP and database suite. No credentials, account signup, or external test endpoint is needed.

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q tests/python/test_database.py tests/python/test_http_contract.py tests/python/test_advanced_contract.py
```

Run Chromium browser and accessibility tests:

```bash
python -m playwright install chromium
python -m pytest -q tests/python/test_ui.py tests/python/test_accessibility.py
```

On Linux, use `python -m playwright install --with-deps chromium` when browser system dependencies are missing. For .NET suites, install .NET 8, Python and Firefox; set `QA_PYTHON=python` if `python3` is not available on Windows. The fixtures start disposable target processes automatically.

```bash
dotnet test tests/dotnet/QualityLab.Tests.csproj -c Release --filter TestCategory=API
dotnet test tests/dotnet/QualityLab.Tests.csproj -c Release --filter TestCategory=Selenium
```

Postman / Newman and k6 can run against a fresh target via `scripts/start-target.sh` on Linux/macOS or Git Bash. See the [runbook](docs/runbook.md) for Windows and Docker instructions.

## Architecture

```text
Browser (Selenium / Playwright) ──┐
REST clients (RestSharp / Newman) ├── Local HTTP service ── SQLite
HTTP contract checks / k6 ────────┘                     └── SQL assertions
                    ↓
         NUnit TRX / pytest JUnit / Allure / JSON reports
```

- Database per test for browser, .NET and Python regression suites; new browser context/session for each UI case.
- Integer-cent money calculations, atomic checkout and stock updates; parameterized SQL and ownership checks.
- Public demo-only passwords generated or used as fixtures; no production credentials.
- CI runs independent suites; missing, skipped or failing test evidence fails the relevant gate. Failure diagnostics are attached as artifacts. See the runbook for actual results; a hosted portfolio site is not required.

## Scope and limitations

This intentionally small application is built for QA practice and does not claim production security, payment processing, enterprise load capacity or WCAG certification. The accessibility suite is a targeted smoke audit, not a complete audit. Performance thresholds are local smoke budgets, not production SLAs. The Postman flow is sequential by design and uses a disposable database. Allure HTML reports are generated for pytest suites; NUnit publishes TRX and diagnostic files. Package versions are pinned for reproducibility; CI action tags and base image tags are not digest-pinned.

