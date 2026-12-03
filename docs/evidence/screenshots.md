# Browser screenshot evidence

These eight original PNG files were captured by Playwright in [CI run 46997313319](https://github.com/asipicha/QA-Portfolio/actions/runs/46997313319), source commit `bbe3df31bee643bb52478fd2f56235be4ac4d17a`. They were extracted from the `python-playwright` artifact and their Git blob IDs verified against the original bytes. The browser suite and its screenshot inventory check both passed.

The captures show selected automated test end states, not mockups or human/manual execution records.

## UI01 — Product catalogue after successful authentication

![Product catalogue after successful authentication](screenshots/UI01-catalogue.png)

[Original PNG](screenshots/UI01-catalogue.png) · Blob `53d532f53fa7b06de7018095fc48ea0ae31e74ce`

## UI02 — Invalid credentials rejected

![Invalid credentials rejected](screenshots/UI02-invalid-login.png)

[Original PNG](screenshots/UI02-invalid-login.png) · Blob `f6e984e87bd85efd58f5f2452b9118b782dd2565`

## UI18 — Correct combined cart total

![Correct combined cart total](screenshots/UI18-cart-total.png)

[Original PNG](screenshots/UI18-cart-total.png) · Blob `9f08522cd83d297928f89e8f76bc8739d8af6813`

## UI20 — Invalid quantity rejected

![Invalid quantity rejected](screenshots/UI20-quantity-validation.png)

[Original PNG](screenshots/UI20-quantity-validation.png) · Blob `797ffe64bd4f2bf100e8ac0a4e2322b9d31d00cc`

## UI23 — Order confirmation

![Order confirmation](screenshots/UI23-order-confirmation.png)

[Original PNG](screenshots/UI23-order-confirmation.png) · Blob `7ad367dee3b33faf6d648f10b9b91ab30f13f834`

## UI27 — Persisted order history

![Persisted order history](screenshots/UI27-order-history.png)

[Original PNG](screenshots/UI27-order-history.png) · Blob `8b302bd15356abf1a929b504776a0277997d06e5`

## UI30 — Task created with high priority

![Task created with high priority](screenshots/UI30-task-creation.png)

[Original PNG](screenshots/UI30-task-creation.png) · Blob `cf53d7e1ac6b54dd25d48569683bc88479c66e59`

## UI33 — Completed task state

![Completed task state](screenshots/UI33-completed-task.png)

[Original PNG](screenshots/UI33-completed-task.png) · Blob `d7675cd54fdf037a5c8c7ff2932435b409a98495`

## Reproduction

Install the Python dependencies and Chromium, then run:

```bash
python -m pytest -q tests/python/test_ui.py --junitxml=artifacts/ui-results.xml
python scripts/check-screenshots.py artifacts/python artifacts/ui-results.xml
```

The expanded CI workflow checks all 40 PNG/trace pairs against the actual passing JUnit case IDs and uploads them with JUnit and Allure results. See the [case evidence index](ui-evidence-index.md). The preserved images above remain available after the original CI artifacts expire. Failure screenshots and traces are separate diagnostics.
