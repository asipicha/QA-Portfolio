# Browser screenshot evidence

The Playwright suite captures screenshots of eight selected successful test end states. They are real browser captures from the disposable QualityLab test application, not mockups and not manual execution records.

| Case | Screenshot file | Evidence |
|---|---|---|
| UI01 | UI01-catalogue.png | Successful sign-in; product catalogue |
| UI02 | UI02-invalid-login.png | Rejected wrong credentials |
| UI18 | UI18-cart-total.png | Multiple products and correct total |
| UI20 | UI20-quantity-validation.png | Invalid quantity rejected |
| UI23 | UI23-order-confirmation.png | Order confirmation and empty cart badge |
| UI27 | UI27-order-history.png | Persisted order history |
| UI30 | UI30-task-creation.png | Task description and priority |
| UI33 | UI33-completed-task.png | Completed task status |

## Find the images

1. Open [QualityLab verification runs](https://github.com/asipicha/QA-Portfolio/actions/workflows/ci.yml).
2. Select a successful run containing the screenshot evidence verification step.
3. Download the `python-playwright` artifact. Open `diagnostics/screenshots/`.
4. The same artifact contains JUnit and Allure reports. Failure screenshots and traces, if any, are separate diagnostics.

CI checks all eight expected PNG filenames and file signatures before declaring the Playwright job successful. The capture is automated after assertions pass; it does not replace manual UI testing. Screenshots are retained according to GitHub artifact retention and are not embedded in this repository.

## Reproduce locally

Install the Python dependencies and Chromium, then run:

```bash
python -m pytest -q tests/python/test_ui.py
python scripts/check-screenshots.py artifacts/python/screenshots
```

The above uses the default local artifact directory. If QA_ARTIFACTS is set, use its screenshots subdirectory instead.
