# QA Engineering Portfolio — QualityLab

> **Independent QA practice project | Browser, API, database and non-functional testing**

C# / .NET 8 · Python · JavaScript · SQL · Selenium · Playwright · NUnit · pytest · RestSharp · Postman / Newman · k6 · Docker · Allure · GitHub Actions

QualityLab is a self-contained practice system for an e-commerce catalogue, cart, checkout and personal task workspace. It includes a real local HTTP service and a relational SQLite database, so automated tests exercise observable behaviour and persisted state rather than a set of canned mock responses. The web interface is the **application under test**, not a personal portfolio website.

## At a glance

| Test layer | Tools | Designed coverage | Verified locally in this package |
|---|---|---:|---|
| UI regression / cross-browser | Selenium, Firefox, C#, NUnit | 40 cases | Not run — .NET/Firefox unavailable |
| UI regression / cross-browser | Playwright, Chromium, Python, pytest | 40 cases | Blocked by local browser policy |
| REST API | RestSharp, C#, NUnit | 25 cases | Not run — .NET unavailable |
| API collection | Postman / Newman, JavaScript | 25 requests | Not run — Newman unavailable |
| Database | SQLite, SQL, Python | 20 cases | **20/20 passed** |
| Performance smoke | k6, JavaScript | 5 workload scenarios | Not run — k6 unavailable |
| Accessibility smoke | Playwright, Python | 10 cases | Not run — browser policy |
| Independent HTTP contract regression | requests, Python, pytest | 28 cases | **28/28 passed** |

**Evidence:** [local test report](docs/evidence/local-junit.xml) and [verification notes](docs/evidence/README.md). Designed coverage is not a pass count. The two UI suites deliberately run the same 40 business scenarios in different browsers and frameworks; the REST clients overlap intentionally as independent checks. Request collections and load scenarios are not interchangeable with unit-test counts. No external service or old repository is required.

## Recruiter quick tour

| Evidence | What it demonstrates |
|---|---|
| [Requirements](docs/requirements.md) and [test strategy](docs/test-strategy.md) | Risk-based test planning and acceptance criteria |
| [68 manual cases](docs/manual-test-cases.csv) and [coverage matrix](docs/coverage.md) | Test design, priorities, steps, expected results and traceability |
| [Defect report and retest](docs/defects/QL-001-password-normalization.md) | A reproduced defect, root cause, fix and executable regression |
| [Selenium suite](tests/dotnet/SeleniumTests.cs) and [page object](tests/dotnet/WorkspacePage.cs) | C#, NUnit, Firefox, explicit waits, screenshot diagnostics |
| [Playwright suite](tests/python/test_ui.py) and [page object](tests/python/pages.py) | Python, browser contexts, role-based locators, traces |
| [RestSharp suite](tests/dotnet/ApiTests.cs) and [API contract](docs/api-contract.md) | Auth, CRUD, authorization and business assertions |
| [Postman collection](postman/QualityLab.postman_collection.json) | Sequential API flow, dynamic variables, response assertions |
| [Database tests](tests/python/test_database.py), [SQL examples](sql/analysis_queries.sql) | Constraints, transactions, joins, aggregates and reconciliation |
| [Performance](performance/qualitylab.js) and [accessibility](tests/python/test_accessibility.py) | Local load thresholds, keyboard and semantic checks |
| [CI workflow](.github/workflows/ci.yml) and [runbook](docs/runbook.md) | Independent jobs, evidence gates and downloadable Allure reports |

## Quick start

Python 3.12, Git, and a terminal are sufficient for the actual local HTTP and database suite. No credentials, account signup, or external test endpoint is needed.

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q tests/python/test_database.py tests/python/test_http_contract.py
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

This portfolio is an AI-assisted engineering practice project; the owner should understand and be able to explain each scenario and design choice before presenting it at an interview.
