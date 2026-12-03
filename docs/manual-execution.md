# Manual execution guide

## Purpose

The [manual catalogue](manual-test-cases.csv) contains 40 browser and 28 HTTP cases. Automated coverage is verified in [CI run 47005269806](https://github.com/asipicha/QA-Portfolio/actions/runs/47005269806), but this is not a manual execution record. Use [the Excel workbook](QualityLab-Manual-QA.xlsx) and [the execution log](manual-execution-log.csv) to record actual independent observations. The log records 28 completed interactive HTTP reviews and 40 browser cases not run independently. See the [actual API observations](evidence/interactive-api-review.md).

## Quick manual session (desktop)

From the repository root, run:

```bash
python scripts/start-manual-session.py
```

This setup helper starts a disposable loopback target, creates a test account, prints its credentials, and opens the default browser. It does not execute or mark any test as passed. Enter `n` to create another fresh account and use a new private window to sign in. Enter `q` to stop and remove the temporary database. Restart the helper if a case needs reset shared catalogue stock. Use the existing case catalogue, capture plan and execution log to record your own observations.

The latest independent browser attempt was blocked by the local environment before UI01 could start: [setup evidence](evidence/manual-browser-blocker.md).

## Environment and test data

- Start the local demo target from the repository root: `python -m app.server --db manual-session.sqlite3 --port 8765`.
- Open http://127.0.0.1:8765 in a desktop browser. The browser only supports sign-in; register unique disposable accounts through the API first (example below). Use a fresh account for empty-cart/order/task scenarios. Use a new disposable database for cases that require original shared stock, especially API27.
- For HTTP cases import the [Postman collection](../postman/QualityLab.postman_collection.json) as a reference, or send individual requests using the [API contract](api-contract.md). Set the Authorization header with the token returned by login. Execute each step individually and inspect its response; running the collection automatically is not manual execution.
- Record OS, browser/version, target commit, date and test database identifier in session notes. Do not retain tokens or passwords in shared screenshots.
- Use only local disposable data. Stop the target and remove the disposable database after execution.

### Create a disposable account

With the target running, execute the following Python commands in a second terminal (Python with the documented requests dependency):

```python
import requests
import uuid

base = "http://127.0.0.1:8765"
username = "manual_" + uuid.uuid4().hex[:12]
password = "practice-password-123"
response = requests.post(
    base + "/api/auth/register",
    json={"username": username, "password": password},
    timeout=5,
)
response.raise_for_status()
assert response.status_code == 201
print("Disposable username:", username)
```

Use the printed username and the example disposable password in the sign-in screen. For an independent API case, use an individual login request and record only sanitized response fields. Never include the session token in shared evidence.

## Execution sequence

| Group | Cases | Focus |
|---|---|---|
| Authentication | UI01–07, API01–09, API26, API28 | Positive and negative login, logout, session and payload validation |
| Catalogue | UI08–14, API10–13 | Sorting, search and response contents |
| Cart | UI15–22, API14–17 | Quantity, arithmetic, update, persistence |
| Checkout | UI23–28, API18–19, API27 | Confirmation, validation, history and stock contention |
| Tasks | UI29–40, API20–25 | CRUD, status filters, persistence and ownership |

Follow the preconditions and steps of each catalogue row. Reset test data between independent cases. For cases involving two accounts, use separate browser profiles or separate API tokens. Prioritize P1, then P2 and P3. If an environment issue prevents execution, record Blocked, not Pass.

## Evidence for independent browser execution

Use the [manual UI capture plan](manual-ui-evidence.csv) alongside the case catalogue. Save independently captured evidence under `manual/UIxx/` using descriptive filenames. For refresh, logout, persistence, edit/cancel and other state transitions, capture before and after or record a short sequence of actions; a single final screenshot cannot demonstrate the transition. A failed case needs a defect ID and its own evidence; a retest must preserve the initial failure and record the new result. Keep manual and automated evidence separate. Do not copy automated screenshots into the manual evidence folder.

## Recording results

For each case, record Pass, Fail, Blocked or Not run; the actual observed result; a screenshot or sanitized HTTP response reference; tester and execution date. For failures, use the [defect template](defects/template.md) and link the defect ID. Retest after a fix and preserve the original failure evidence. A manual pass requires independent execution and matching expected behavior. Do not populate results from automation alone.

## Exit criteria

Report totals by outcome and unresolved defects. Require all P1 cases executed and no unresolved critical defects for a manual sign-off. The interactive HTTP review is recorded but the manual browser session remains unsigned and not executed independently; the automated baseline remains a separate verified result.
