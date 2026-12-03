"""Database contracts and cross-layer integrity checks against disposable SQLite databases."""
import sqlite3
import time
import pytest
from app.db import connect, initialize, transaction, password_hash, verify_password, token_hash


@pytest.fixture


def db(tmp_path):
    path = tmp_path/'database.sqlite'
    initialize(path)
    with transaction(path, True) as c:
        c.execute('INSERT INTO users VALUES (1,?,?)', ('db_user', password_hash('test-password')))
        c.execute('INSERT INTO users VALUES (2,?,?)', ('db_other', password_hash('test-password')))
    return path


def one(path, sql, params=()):
    with transaction(path) as c:
        return c.execute(sql, params).fetchone()[0]


def test_db01_catalog_seed(db):
    assert one(db, 'SELECT count(*) FROM products') == 5


def test_db02_seed_idempotency(db):
    initialize(db)
    assert one(db, 'SELECT count(*) FROM products') == 5


def test_db03_foreign_keys(db):
    assert one(db, 'PRAGMA foreign_keys') == 1


def test_db04_case_insensitive_unique_user(db):
    with pytest.raises(sqlite3.IntegrityError), transaction(db, True) as c:
        c.execute("INSERT INTO users(username,password_hash) VALUES ('DB_USER','x')")


def test_db05_password_not_plaintext(db):
    encoded = one(db, 'SELECT password_hash FROM users WHERE id=1')
    assert encoded != 'test-password' and verify_password('test-password', encoded) and not verify_password('wrong', encoded)


def test_db06_password_unique_salt(db):
    assert one(db, 'SELECT count(DISTINCT password_hash) FROM users') == 2


@pytest.mark.parametrize('sql', [
    'UPDATE products SET stock=-1 WHERE id=1',
    'UPDATE products SET price_cents=0 WHERE id=1',
    'INSERT INTO cart VALUES (999,1,1)',
    'INSERT INTO cart VALUES (1,999,1)',
    'INSERT INTO cart VALUES (1,1,0)',
    'INSERT INTO cart VALUES (1,1,11)',
    "INSERT INTO tasks(user_id,title) VALUES (1,'   ')",
    "INSERT INTO tasks(user_id,title,status) VALUES (1,'x','unknown')",
    "INSERT INTO tasks(user_id,title,priority) VALUES (1,'x','urgent')",
], ids=['DB07-negative-stock', 'DB08-zero-price', 'DB09-invalid-owner', 'DB10-invalid-product', 'DB11-zero-quantity', 'DB12-over-limit', 'DB13-blank-task', 'DB14-invalid-status', 'DB15-invalid-priority'])


def test_constraints(db, sql):
    with pytest.raises(sqlite3.IntegrityError), transaction(db, True) as c:
        c.execute(sql)


def test_db16_cart_composite_key(db):
    with transaction(db, True) as c:
        c.execute('INSERT INTO cart VALUES (1,1,1)')
    with pytest.raises(sqlite3.IntegrityError), transaction(db, True) as c:
        c.execute('INSERT INTO cart VALUES (1,1,2)')
    with transaction(db, True) as c:
        c.execute('INSERT INTO cart VALUES (2,1,2)')
    assert one(db, 'SELECT count(*) FROM cart') == 2


def test_db17_rollback_is_atomic(db):
    before = one(db, 'SELECT stock FROM products WHERE id=1')
    with pytest.raises(RuntimeError), transaction(db, True) as c:
        c.execute('UPDATE products SET stock=stock-1 WHERE id=1')
        raise RuntimeError('simulate failure')
    assert one(db, 'SELECT stock FROM products WHERE id=1') == before


def test_db18_cascade_task_cleanup(db):
    with transaction(db, True) as c:
        c.execute("INSERT INTO tasks(user_id,title) VALUES (1,'x'),(2,'keep')")
        c.execute('DELETE FROM users WHERE id=1')
    assert one(db, 'SELECT count(*) FROM tasks WHERE user_id=1') == 0 and one(db, 'SELECT count(*) FROM tasks WHERE user_id=2') == 1


def test_db19_checkout_atomic_integrity(server, api):
    path = server[1]
    assert api('PUT', '/cart/2', json={'quantity':3}).status_code == 200
    r = api('POST', '/orders', json={'customer':'QA', 'postal_code':'6000'})
    assert r.status_code == 201
    oid = r.json()['id']
    assert one(path, 'SELECT stock FROM products WHERE id=2') == 27
    assert one(path, 'SELECT count(*) FROM cart') == 0
    assert one(path, 'SELECT total_cents FROM orders WHERE id=?', (oid,)) == 1797
    assert one(path, 'SELECT SUM(quantity*unit_price_cents) FROM order_items WHERE order_id=?', (oid,)) == 1797


def test_db20_session_hash_and_revocation(server, api):
    path = server[1]
    assert one(path, 'SELECT length(token_hash) FROM sessions') == 64
    assert one(path, 'SELECT expires_at FROM sessions')>time.time()
    assert api('POST', '/auth/logout', json={}).status_code == 200
    assert one(path, 'SELECT count(*) FROM sessions') == 0
