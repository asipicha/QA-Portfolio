"""Boundary, session, isolation and concurrency regression tests on the local target."""
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
import time

import pytest
import requests

from app.db import transaction, token_hash

ORDER = {"customer": "QA Customer", "postal_code": "6000"}


def register(server, username, password="practice-password-123"):
    return requests.post(f"{server[0]}/api/auth/register", json={"username": username, "password": password}, timeout=5)


def login(server, credentials):
    response = requests.post(f"{server[0]}/api/auth/login", json=credentials, timeout=5)
    assert response.status_code == 200, response.text
    return response


def headers(response):
    return {"Authorization": f"Bearer {response.json()['token']}"}


def second_user(server):
    credentials = {"username": "second_account", "password": "practice-password-123"}
    assert register(server, **credentials).status_code == 201
    return headers(login(server, credentials))


def call(server, auth, method, path, **kwargs):
    return requests.request(method, f"{server[0]}/api{path}", headers=auth, timeout=10, **kwargs)


@pytest.mark.parametrize("length,expected", [(2, 400), (3, 201), (40, 201), (41, 400)], ids=["ADV01-below-min", "ADV02-min", "ADV03-max", "ADV04-above-max"])


def test_username_boundaries(server, length, expected):
    response = register(server, "u" * length)
    assert response.status_code == expected
    if expected == 201:
        assert response.json()["username"] == "u" * length
    else:
        assert "error" in response.json()


@pytest.mark.parametrize("length,expected", [(7, 400), (8, 201), (128, 201), (129, 400)], ids=["ADV05-below-min", "ADV06-min", "ADV07-max", "ADV08-above-max"])


def test_password_boundaries(server, length, expected):
    password = "p" * length
    response = register(server, "boundary_user", password)
    assert response.status_code == expected
    if expected == 201:
        assert login(server, {"username": "boundary_user", "password": password}).json()["token"]
    else:
        assert "error" in response.json()


@pytest.mark.parametrize("quantity", [0, 11, True, 1.5, "2"], ids=["ADV09-zero", "ADV10-over-max", "ADV11-boolean", "ADV12-fraction", "ADV13-string"])


def test_cart_rejects_invalid_quantity_without_mutation(api, quantity):
    assert api("PUT", "/cart/2", json={"quantity": 2}).status_code == 200
    before = api("GET", "/cart").json()
    assert api("PUT", "/cart/2", json={"quantity": quantity}).status_code == 400
    assert api("GET", "/cart").json() == before


@pytest.mark.parametrize("length,expected", [(0, 400), (1, 201), (120, 201), (121, 400)], ids=["ADV14-empty", "ADV15-min", "ADV16-max", "ADV17-above-max"])


def test_task_title_boundaries(api, length, expected):
    response = api("POST", "/tasks", json={"title": "x" * length})
    assert response.status_code == expected
    tasks = api("GET", "/tasks").json()
    assert len(tasks) == int(expected == 201)
    if expected == 201:
        assert tasks[0]["title"] == "x" * length


@pytest.mark.parametrize("length,expected", [(0, 201), (500, 201), (501, 400)], ids=["ADV18-empty", "ADV19-max", "ADV20-above-max"])


def test_description_boundaries(api, length, expected):
    response = api("POST", "/tasks", json={"title": "Description boundary", "description": "d" * length})
    assert response.status_code == expected
    if expected == 201:
        assert response.json()["description"] == "d" * length
    else:
        assert api("GET", "/tasks").json() == []


@pytest.mark.parametrize("field,value", [("priority", "urgent"), ("status", "invalid")], ids=["ADV21-priority", "ADV22-status"])


def test_invalid_task_update_preserves_record(api, field, value):
    created = api("POST", "/tasks", json={"title": "Keep original"}).json()
    path = f"/tasks/{created['id']}"
    assert api("PUT", path, json={field: value}).status_code == 400
    assert api("GET", path).json() == created


def test_adv23_expired_session_is_rejected(server, credentials):
    response = login(server, credentials)
    auth = headers(response)
    assert call(server, auth, "GET", "/me").status_code == 200
    with transaction(server[1], True) as db:
        db.execute("UPDATE sessions SET expires_at=? WHERE token_hash=?", (int(time.time()) - 1, token_hash(response.json()["token"])))
    assert call(server, auth, "GET", "/me").status_code == 401


def test_adv24_logout_revokes_only_current_session(server, credentials):
    first = headers(login(server, credentials))
    second = headers(login(server, credentials))
    assert first != second
    assert call(server, first, "POST", "/auth/logout", json={}).status_code == 200
    assert call(server, first, "GET", "/me").status_code == 401
    assert call(server, second, "GET", "/me").status_code == 200


def test_adv25_cart_and_order_isolation(server, api):
    second = second_user(server)
    assert api("PUT", "/cart/2", json={"quantity": 2}).status_code == 200
    assert call(server, second, "GET", "/cart").json()["count"] == 0
    assert call(server, second, "DELETE", "/cart/2").status_code == 404
    created = api("POST", "/orders", json=ORDER)
    assert created.status_code == 201
    assert call(server, second, "GET", "/orders").json() == []
    assert api("GET", "/orders").json()[0]["id"] == created.json()["id"]


def test_adv26_concurrent_checkout_does_not_oversell(server, credentials):
    first = headers(login(server, credentials))
    second = second_user(server)
    for auth in (first, second):
        assert call(server, auth, "PUT", "/cart/4", json={"quantity": 10}).status_code == 200
    barrier = Barrier(2, timeout=5)

    def checkout(auth):
        barrier.wait()
        return call(server, auth, "POST", "/orders", json=ORDER)

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(checkout, (first, second)))
    assert sorted(result.status_code for result in results) == [201, 409]
    for auth, result in zip((first, second), results):
        assert len(call(server, auth, "GET", "/orders").json()) == int(result.status_code == 201)
        assert call(server, auth, "GET", "/cart").json()["count"] == (0 if result.status_code == 201 else 10)
    with transaction(server[1]) as db:
        assert db.execute("SELECT stock FROM products WHERE id=4").fetchone()[0] == 0
        assert db.execute("SELECT count(*) FROM orders").fetchone()[0] == 1
        assert db.execute("SELECT sum(quantity) FROM order_items").fetchone()[0] == 10


def test_adv27_repeat_checkout_creates_no_duplicate_order(api):
    assert api("PUT", "/cart/2", json={"quantity": 1}).status_code == 200
    first = api("POST", "/orders", json=ORDER)
    assert first.status_code == 201
    assert api("POST", "/orders", json=ORDER).status_code == 400
    orders = api("GET", "/orders").json()
    assert len(orders) == 1 and orders[0]["id"] == first.json()["id"]


def test_adv28_multi_item_conflict_preserves_all_stock_and_cart(server, api):
    second = second_user(server)
    for pid in (2, 4):
        assert api("PUT", f"/cart/{pid}", json={"quantity": 2}).status_code == 200
    assert call(server, second, "PUT", "/cart/4", json={"quantity": 10}).status_code == 200
    assert call(server, second, "POST", "/orders", json=ORDER).status_code == 201
    before = api("GET", "/cart").json()
    assert api("POST", "/orders", json=ORDER).status_code == 409
    assert api("GET", "/cart").json() == before
    assert api("GET", "/orders").json() == []
    with transaction(server[1]) as db:
        assert db.execute("SELECT stock FROM products WHERE id=2").fetchone()[0] == 30
        assert db.execute("SELECT stock FROM products WHERE id=4").fetchone()[0] == 0


def test_adv29_cookie_flags_and_cache_policy(server, credentials):
    response = login(server, credentials)
    cookie = response.headers["Set-Cookie"]
    assert all(flag in cookie for flag in ("HttpOnly", "SameSite=Strict", "Path=/", "Max-Age=3600"))
    assert response.headers["Cache-Control"] == "no-store"
    assert response.headers["X-Content-Type-Options"] == "nosniff"


def test_adv30_case_insensitive_account_collision(server):
    assert register(server, "MixedCase").status_code == 201
    assert register(server, "mixedcase").status_code == 409
    with transaction(server[1]) as db:
        assert db.execute("SELECT count(*) FROM users").fetchone()[0] == 1


def test_adv31_malformed_json_is_rejected(server):
    response = requests.post(f"{server[0]}/api/auth/register", data=b'{"username":', headers={"Content-Type": "application/json"}, timeout=5)
    assert response.status_code == 400
    assert response.json()["error"] == "Invalid JSON"


def test_adv32_invalid_postal_code_preserves_cart(api):
    assert api("PUT", "/cart/2", json={"quantity": 1}).status_code == 200
    before = api("GET", "/cart").json()
    assert api("POST", "/orders", json={**ORDER, "postal_code": "!!!!"}).status_code == 400
    assert api("GET", "/cart").json() == before
    assert api("GET", "/orders").json() == []


@pytest.mark.parametrize("method,path,kwargs", [("GET", "/tasks/9223372036854775808", {}), ("PUT", "/cart/9223372036854775808", {"json": {"quantity": 1}})], ids=["ADV33-task-id", "ADV34-product-id"])


def test_out_of_range_ids_return_not_found(api, method, path, kwargs):
    response = api(method, path, **kwargs)
    assert response.status_code == 404
    assert "error" in response.json()
