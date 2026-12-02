# Runbook and verification

## Local suites

From the repository root, install `requirements.txt` in a virtual environment. For browser tests install Chromium using Playwright; for .NET tests install .NET 8 and Firefox (Selenium Manager resolves geckodriver). If using Windows, `QA_PYTHON` can point to the Python executable, e.g. `$env:QA_PYTHON='python'`. Set `QA_ROOT` if the .NET runner cannot locate the repository root.

```bash
python -m pytest -q tests/python/test_database.py --junitxml=artifacts/database.xml
python -m pytest -q tests/python/test_http_contract.py --junitxml=artifacts/http.xml
python -m pytest -q tests/python/test_advanced_contract.py --junitxml=artifacts/advanced.xml
python -m pytest -q tests/python/test_ui.py --junitxml=artifacts/ui.xml
python -m pytest -q tests/python/test_accessibility.py --junitxml=artifacts/accessibility.xml
dotnet test tests/dotnet/QualityLab.Tests.csproj -c Release --filter TestCategory=API
dotnet test tests/dotnet/QualityLab.Tests.csproj -c Release --filter TestCategory=Selenium
```

## Postman / Newman and k6

Install Node 22 and `npm install --global newman@6.2.1`. Install k6 0.57.0 separately. Run the entire collection in order on a fresh database. The harness registers a unique user and deletes the temporary database on exit.

```bash
bash scripts/start-target.sh newman run postman/QualityLab.postman_collection.json --reporters cli,json,junit --reporter-json-export artifacts/newman.json --reporter-junit-export artifacts/newman.xml
bash scripts/start-target.sh k6 run --summary-export artifacts/k6-summary.json performance/qualitylab.js
```

On Windows without Bash, open a terminal and run `python -m app.server --db qualitylab-demo.sqlite3 --port 8765`; run Newman or k6 from another terminal against the default URL. Stop the server and delete the disposable demo database when finished. Do not point load tests at external systems.

## Docker

`docker compose up --build --wait` launches a non-root service bound to localhost. `docker compose down -v` removes the disposable service. This is a local practice target, not a production deployment.

## CI and reports

The workflow triggers on main pushes and pull requests. Five Python suites and two NUnit suites run independently, with Newman, k6 and Docker health jobs. All expected JUnit/TRX counts are verified, and the Newman job checks request and assertion totals. A missing report is a failure, not a pass. Raw evidence, screenshots, traces, Allure HTML output and k6 summary are uploaded per job.

For local Allure HTML, install Java 17 and Node, then run `python -m pytest tests/python/test_http_contract.py --alluredir=allure-results` and `npx --yes allure-commandline@2.32.0 generate allure-results --clean -o allure-report`. The generated report is a test artifact, not a hosted portfolio website.

## Troubleshooting

Identify whether dependency restore, target startup, browser setup, execution or report validation failed. A blocked browser is an infrastructure issue. Inspect the first real assertion failure before changing the test. For a failed UI test, inspect the attached screenshot/trace with `python -m playwright show-trace <path>`; NUnit screenshots are uploaded separately. Never weaken assertions merely to produce a green badge.
