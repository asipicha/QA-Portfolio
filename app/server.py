"""Local QA practice target. Run only on an isolated test environment."""
import argparse
import json
import re
import secrets
import sqlite3
import time
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from app.db import initialize, transaction, password_hash, verify_password, token_hash

STATIC = Path(__file__).with_name('static')


class ApiError(Exception):
    def __init__(self, status, message):
        self.status, self.message = status, message


def require(condition, status, message):
    if not condition:
        raise ApiError(status, message)


def string(data, key, maximum, minimum=1, default=None, *, trim=True):
    value = data.get(key, default)
    require(isinstance(value, str), 400, f'{key} must be text')
    if trim:
        value = value.strip()
    require(minimum <= len(value) <= maximum, 400, f'{key} must contain {minimum}-{maximum} characters')
    return value


def resource_id(raw):
    """Reject IDs outside SQLite’s positive signed 64-bit key range."""
    digits = raw.lstrip("0")
    require(0 < len(digits) <= 19, 404, "Resource not found")
    value = int(digits)
    require(value <= 2**63 - 1, 404, "Resource not found")
    return value


def task_data(data):
    title = string(data, 'title', 120)
    description = string(data, 'description', 500, 0, '')
    status = data.get('status', 'open')
    priority = data.get('priority', 'normal')
    require(status in ('open', 'done'), 400, 'Invalid status')
    require(priority in ('low', 'normal', 'high'), 400, 'Invalid priority')
    return title, description, status, priority


class Handler(BaseHTTPRequestHandler):
    server_version = 'QualityLab/1.0'

    def log_message(self, fmt, *args):
        if self.server.verbose:
            super().log_message(fmt, *args)

    def send_json(self, status, data, cookie=None):
        payload = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        if cookie:
            self.send_header('Set-Cookie', cookie)
        self.send_header('Content-Length', str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def body(self):
        try:
            length = int(self.headers.get('Content-Length', '0'))
            require(0 <= length <= 65_536, 413, 'Request too large')
            data = json.loads(self.rfile.read(length)) if length else {}
            require(isinstance(data, dict), 400, 'JSON object required')
            return data
        except (ValueError, UnicodeError):
            raise ApiError(400, 'Invalid JSON')

    def token(self):
        auth = self.headers.get('Authorization', '')
        if auth.startswith('Bearer '):
            return auth[7:]
        cookie = SimpleCookie(self.headers.get('Cookie', ''))
        return cookie['session'].value if 'session' in cookie else ''

    def user(self, c):
        row = c.execute('SELECT u.id,u.username FROM users u JOIN sessions s ON s.user_id=u.id WHERE s.token_hash=? AND s.expires_at>?', (token_hash(self.token()), int(time.time()))).fetchone()
        require(row is not None, 401, 'Authentication required')
        return row

    def serve_static(self, path):
        mapping = {'/': ('index.html', 'text/html'), '/app.js': ('app.js', 'application/javascript'), '/style.css': ('style.css', 'text/css')}
        if path not in mapping:
            raise ApiError(404, 'Not found')
        name, content_type = mapping[path]
        payload = (STATIC / name).read_bytes()
        self.send_response(200)
        self.send_header('Content-Type', content_type + '; charset=utf-8')
        self.send_header('Content-Security-Policy', "default-src 'self'; style-src 'self'; script-src 'self'; object-src 'none'; frame-ancestors 'none'")
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def dispatch(self):
        url = urlsplit(self.path)
        path, method, query = url.path, self.command, parse_qs(url.query)
        if method == 'GET' and path == '/health':
            return self.send_json(200, {'status': 'ok'})
        if method == 'GET' and not path.startswith('/api/'):
            return self.serve_static(path)
        data = self.body() if method in ('POST', 'PUT', 'PATCH') else {}
        cookie = None
        with transaction(self.server.db_path, method != 'GET') as c:
            if path == '/api/auth/register' and method == 'POST':
                username = string(data, 'username', 40, 3)
                password = string(data, 'password', 128, 8, trim=False)
                require(re.fullmatch(r'[A-Za-z0-9_-]+', username) is not None, 400, 'Invalid username')
                require(not c.execute('SELECT 1 FROM users WHERE username=?', (username,)).fetchone(), 409, 'Username already exists')
                uid = c.execute('INSERT INTO users(username,password_hash) VALUES (?,?)', (username, password_hash(password))).lastrowid
                status, result = 201, {'id': uid, 'username': username}
            elif path == '/api/auth/login' and method == 'POST':
                username = string(data, 'username', 40)
                password = string(data, 'password', 128, trim=False)
                row = c.execute('SELECT * FROM users WHERE username=?', (username,)).fetchone()
                require(row is not None and verify_password(password, row['password_hash']), 401, 'Invalid credentials')
                token = secrets.token_urlsafe(32)
                c.execute('INSERT INTO sessions VALUES (?,?,?)', (token_hash(token), row['id'], int(time.time())+3600))
                cookie = f'session={token}; HttpOnly; SameSite=Strict; Path=/; Max-Age=3600'
                status, result = 200, {'token': token, 'username': row['username']}
            else:
                user = self.user(c)
                uid = user['id']
                if path == '/api/me' and method == 'GET':
                    status, result = 200, dict(user)
                elif path == '/api/auth/logout' and method == 'POST':
                    c.execute('DELETE FROM sessions WHERE token_hash=?', (token_hash(self.token()),))
                    cookie = 'session=; HttpOnly; SameSite=Strict; Path=/; Max-Age=0'
                    status, result = 200, {'message': 'Signed out'}
                elif path == '/api/products' and method == 'GET':
                    sort = query.get('sort', ['name'])[0]
                    sorts = {'name': 'name ASC', 'name_desc': 'name DESC', 'price': 'price_cents ASC', 'price_desc': 'price_cents DESC'}
                    require(sort in sorts, 400, 'Invalid sort')
                    search = query.get('q', [''])[0]
                    status, result = 200, [dict(x) for x in c.execute(f'SELECT * FROM products WHERE instr(lower(name), lower(?)) > 0 OR ? = \'\' ORDER BY {sorts[sort]}', (search, search))]
                elif path == '/api/cart' and method == 'GET':
                    items = [dict(x) for x in c.execute('SELECT p.id,p.name,p.price_cents,cart.quantity FROM cart JOIN products p ON p.id=cart.product_id WHERE user_id=? ORDER BY p.id', (uid,))]
                    status, result = 200, {'items': items, 'count': sum(x['quantity'] for x in items), 'total_cents': sum(x['quantity']*x['price_cents'] for x in items)}
                elif (m := re.fullmatch(r'/api/cart/(\d+)', path)) and method in ('PUT', 'DELETE'):
                    pid = resource_id(m[1])
                    if method == 'DELETE':
                        require(c.execute('DELETE FROM cart WHERE user_id=? AND product_id=?', (uid, pid)).rowcount == 1, 404, 'Cart item not found')
                        status, result = 200, {'message': 'Removed'}
                    else:
                        quantity = data.get('quantity')
                        require(type(quantity) is int and 1 <= quantity <= 10, 400, 'Quantity must be 1-10')
                        product = c.execute('SELECT stock FROM products WHERE id=?', (pid,)).fetchone()
                        require(product is not None, 404, 'Product not found')
                        require(product['stock'] >= quantity, 409, 'Insufficient stock')
                        c.execute('INSERT INTO cart VALUES (?,?,?) ON CONFLICT(user_id,product_id) DO UPDATE SET quantity=excluded.quantity', (uid,pid,quantity))
                        status, result = 200, {'product_id': pid, 'quantity': quantity}
                elif path == '/api/orders' and method == 'POST':
                    customer = string(data, 'customer', 80)
                    postal = string(data, 'postal_code', 10, 4)
                    require(re.fullmatch(r'[A-Za-z0-9 -]+', postal) is not None, 400, 'Invalid postal code')
                    items = c.execute('SELECT p.id,p.price_cents,p.stock,cart.quantity FROM cart JOIN products p ON p.id=cart.product_id WHERE user_id=?', (uid,)).fetchall()
                    require(bool(items), 400, 'Cart is empty')
                    require(all(x['stock'] >= x['quantity'] for x in items), 409, 'Insufficient stock')
                    total = sum(x['price_cents']*x['quantity'] for x in items)
                    oid = c.execute('INSERT INTO orders(user_id,customer,postal_code,total_cents) VALUES (?,?,?,?)', (uid,customer,postal,total)).lastrowid
                    for x in items:
                        c.execute('INSERT INTO order_items VALUES (?,?,?,?)', (oid,x['id'],x['quantity'],x['price_cents']))
                        c.execute('UPDATE products SET stock=stock-? WHERE id=?', (x['quantity'],x['id']))
                    c.execute('DELETE FROM cart WHERE user_id=?', (uid,))
                    status, result = 201, {'id': oid, 'total_cents': total}
                elif path == '/api/orders' and method == 'GET':
                    status, result = 200, [dict(x) for x in c.execute('SELECT * FROM orders WHERE user_id=? ORDER BY id DESC', (uid,))]
                elif path == '/api/tasks' and method == 'GET':
                    state = query.get('status', ['all'])[0]
                    require(state in ('all','open','done'), 400, 'Invalid filter')
                    status, result = 200, [dict(x) for x in c.execute('SELECT * FROM tasks WHERE user_id=? AND (?=\'all\' OR status=?) ORDER BY id', (uid,state,state))]
                elif path == '/api/tasks' and method == 'POST':
                    values = task_data(data)
                    tid = c.execute('INSERT INTO tasks(user_id,title,description,status,priority) VALUES (?,?,?,?,?)', (uid,*values)).lastrowid
                    status, result = 201, dict(c.execute('SELECT * FROM tasks WHERE id=?', (tid,)).fetchone())
                elif (m := re.fullmatch(r'/api/tasks/(\d+)', path)) and method in ('GET','PUT','DELETE'):
                    tid = resource_id(m[1])
                    row = c.execute('SELECT * FROM tasks WHERE id=? AND user_id=?', (tid,uid)).fetchone()
                    require(row is not None, 404, 'Task not found')
                    if method == 'GET':
                        status, result = 200, dict(row)
                    elif method == 'DELETE':
                        c.execute('DELETE FROM tasks WHERE id=? AND user_id=?', (tid,uid))
                        status, result = 200, {'message': 'Deleted'}
                    else:
                        values = task_data({**dict(row),**data})
                        c.execute('UPDATE tasks SET title=?,description=?,status=?,priority=? WHERE id=? AND user_id=?', (*values,tid,uid))
                        status, result = 200, dict(c.execute('SELECT * FROM tasks WHERE id=?', (tid,)).fetchone())
                else:
                    raise ApiError(404, 'Not found')
        self.send_json(status, result, cookie)

    def do_GET(self):
        try:
            self.dispatch()
        except ApiError as e:
            self.send_json(e.status, {'error': e.message})
        except (sqlite3.Error, ValueError) as e:
            self.log_error('Request failed: %s', type(e).__name__)
            self.send_json(500, {'error': 'Internal error'})

    do_POST = do_PUT = do_DELETE = do_GET


def create_server(db_path, port=0, verbose=False, host='127.0.0.1'):
    initialize(db_path)
    server = ThreadingHTTPServer((host,port), Handler)
    server.db_path = db_path
    server.verbose = verbose
    return server


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--db', default='qualitylab.sqlite3')
    p.add_argument('--port', type=int, default=8765)
    p.add_argument('--host', default='127.0.0.1')
    p.add_argument('--verbose', action='store_true')
    args = p.parse_args()
    server = create_server(args.db,args.port,args.verbose,args.host)
    print(f'QualityLab listening on {args.host}:{server.server_port}', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
