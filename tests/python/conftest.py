"""Isolated test data, browser lifecycle and evidence capture."""
import os
import threading
import uuid
from pathlib import Path

import pytest
import requests
from playwright.sync_api import sync_playwright

from app.server import create_server


# Capture these verified end states even when the tests pass.
SCREENSHOT_CASES = {
    "test_ui01_valid_login": "UI01-catalogue",
    "test_ui02_wrong_password": "UI02-invalid-login",
    "test_ui18_multiple_products": "UI18-cart-total",
    "test_ui20_invalid_quantity": "UI20-quantity-validation",
    "test_ui23_checkout_success": "UI23-order-confirmation",
    "test_ui27_order_history": "UI27-order-history",
    "test_ui30_create_task": "UI30-task-creation",
    "test_ui33_complete_task": "UI33-completed-task",
}


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as playwright:
        options = {"headless": True}
        if os.getenv("CHROMIUM_PATH"):
            options["executable_path"] = os.environ["CHROMIUM_PATH"]
        instance = playwright.chromium.launch(**options)
        try:
            yield instance
        finally:
            instance.close()


@pytest.fixture
def server(tmp_path):
    db = tmp_path / "lab.db"
    srv = create_server(db)
    thread = threading.Thread(
        target=lambda: srv.serve_forever(poll_interval=0.05), daemon=True
    )
    thread.start()
    try:
        yield f"http://127.0.0.1:{srv.server_port}", db
    finally:
        srv.shutdown()
        srv.server_close()
        thread.join(timeout=5)


@pytest.fixture
def credentials(server):
    user = {
        "username": "qa_" + uuid.uuid4().hex[:12],
        "password": "practice-password-123",
    }
    response = requests.post(
        server[0] + "/api/auth/register", json=user, timeout=5
    )
    assert response.status_code == 201, response.text
    return user


@pytest.fixture
def api(server, credentials):
    with requests.Session() as session:
        response = session.post(
            server[0] + "/api/auth/login", json=credentials, timeout=5
        )
        assert response.status_code == 200
        session.headers["Authorization"] = "Bearer " + response.json()["token"]

        def request(method, path, **kwargs):
            return session.request(
                method, server[0] + "/api" + path, timeout=5, **kwargs
            )

        yield request


@pytest.fixture
def page(browser, server, request):
    context = browser.new_context(viewport={"width": 1280, "height": 900})
    context.tracing.start(screenshots=True, snapshots=True, sources=True)
    try:
        page = context.new_page()
        page.goto(server[0])
        page.wait_for_selector("body[data-ready=true]")
        yield page

        report = getattr(request.node, "rep_call", None)
        destination = Path(os.environ.get("QA_ARTIFACTS", "artifacts/python"))
        if report is not None and report.failed:
            destination.mkdir(parents=True, exist_ok=True)
            name = request.node.name.replace("[", "_").replace("]", "_")
            page.screenshot(path=str(destination / (name + ".png")), full_page=True)
            context.tracing.stop(path=str(destination / (name + ".zip")))
        else:
            screenshot = SCREENSHOT_CASES.get(request.node.name)
            if report is not None and report.passed and screenshot:
                gallery = destination / "screenshots"
                gallery.mkdir(parents=True, exist_ok=True)
                page.screenshot(path=str(gallery / (screenshot + ".png")), full_page=True)
            context.tracing.stop()
    finally:
        context.close()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    setattr(item, "rep_" + report.when, report)


@pytest.fixture
def signed(page, credentials):
    from tests.python.pages import Workspace

    workspace = Workspace(page)
    workspace.login(**credentials)
    return workspace
