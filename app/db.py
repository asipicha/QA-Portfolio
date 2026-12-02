"""SQLite persistence and transactional domain operations."""
import hashlib
import secrets
import sqlite3
from contextlib import contextmanager, closing
from pathlib import Path

SCHEMA = Path(__file__).with_name('schema.sql')
PRODUCTS = [(1, 'Desk Lamp', 2499, 20), (2, 'Notebook', 599, 30), (3, 'Travel Mug', 1599, 15), (4, 'USB Hub', 3499, 10), (5, 'Wireless Mouse', 2999, 12)]


def connect(path):
    conn = sqlite3.connect(path, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys=ON')
    return conn


def initialize(path):
    with closing(connect(path)) as c, c:
        c.executescript(SCHEMA.read_text())
        c.executemany('INSERT OR IGNORE INTO products VALUES (?,?,?,?)', PRODUCTS)


@contextmanager
def transaction(path, write=False):
    c = connect(path)
    try:
        if write:
            c.execute('BEGIN IMMEDIATE')
        yield c
        c.commit()
    except BaseException:
        c.rollback()
        raise
    finally:
        c.close()


def password_hash(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac('sha256', password.encode(), bytes.fromhex(salt), 120_000).hex()
    return salt + ':' + digest


def verify_password(password, encoded):
    return secrets.compare_digest(password_hash(password, encoded.split(':')[0]), encoded)


def token_hash(token):
    return hashlib.sha256(token.encode()).hexdigest()
