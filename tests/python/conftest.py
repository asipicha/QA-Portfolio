"""Isolated test data, browser lifecycle and evidence capture."""
import os
import re
import threading
import uuid
from pathlib import Path

import pytest
import requests
from playwright.sync_api import sync_playwright

from app.server import create_server


def browser_case_id(node):
    """Return the catalogue ID for a browser regression, not accessibility tests."""
    if node.path.name != "test_ui.py":
        return None
    match = re.match(r"test_ui(\d{2})_", node.name)
    if match:
        return "UI" + match.group(1)
    match = re.search(r"\[(UI\d{2})-", node.name)
    return match.group(1) if match else None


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
            case_id = browser_case_id(request.node)
            if report is not None and report.passed and case_id:
                gallery = destination / "screenshots"
                traces = destination / "traces"
                gallery.mkdir(parents=True, exist_ok=True)
                traces.mkdir(parents=True, exist_ok=True)
                page.screenshot(path=str(gallery / f"{case_id}.png"), full_page=True)
                context.tracing.stop(path=str(traces / f"{case_id}.zip"))
            else:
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
