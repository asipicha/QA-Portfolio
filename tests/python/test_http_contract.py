"""Independent HTTP smoke and regression checks against the actual local service."""
import uuid
import pytest
import requests


def post(server, path, data):
    return requests.post(server[0]+'/api'+path, json=data, timeout=5)


def other(server):
    creds = {'username':'other_'+uuid.uuid4().hex[:10], 'password':'practice-password-123'}
    assert post(server, '/auth/register', creds).status_code == 201
    token = post(server, '/auth/login', creds).json()['token']
    return {'Authorization':'Bearer '+token}


def test_api01_health(server):
    r = requests.get(server[0]+'/health', timeout=5)
    assert r.status_code == 200 and r.json() == {'status':'ok'}


def test_api02_register(server):
    r = post(server, '/auth/register', {'username':'new_user', 'password':'valid-password'})
    assert r.status_code == 201 and r.json()['username'] == 'new_user' and 'password_hash' not in r.json()


def test_api03_duplicate_user(server, credentials):
    assert post(server, '/auth/register', credentials).status_code == 409


def test_api04_invalid_registration(server):
    assert post(server, '/auth/register', {'username':'ab', 'password':'short'}).status_code == 400


def test_api05_login(server, credentials):
    r = post(server, '/auth/login', credentials)
    assert r.status_code == 200 and len(r.json()['token']) >= 32 and 'HttpOnly' in r.headers['Set-Cookie']


def test_api06_wrong_password(server, credentials):
    assert post(server, '/auth/login', {**credentials, 'password':'incorrect'}).status_code == 401


def test_api07_unauthorized(server):
    assert requests.get(server[0]+'/api/tasks', timeout=5).status_code == 401


def test_api08_logout(api):
    assert api('POST', '/auth/logout', json={}).status_code == 200
    assert api('GET', '/me').status_code == 401


def test_api09_profile(api, credentials):
    r = api('GET', '/me')
    assert r.status_code == 200 and r.json()['username'] == credentials['username'] and 'password_hash' not in r.json()


def test_api10_catalog(api):
    r = api('GET', '/products')
    assert r.status_code == 200 and len(r.json()) == 5 and all(x['price_cents']>0 for x in r.json())


def test_api11_sort(api):
    r = api('GET', '/products?sort=price_desc')
    values = [x['price_cents'] for x in r.json()]
    assert r.status_code == 200 and len(values) == 5 and values == sorted(values, reverse=True)


def test_api12_search(api):
    r = api('GET', '/products?q=MUG')
    assert r.status_code == 200 and [x['name'] for x in r.json()] == ['Travel Mug']


def test_api13_invalid_sort(api):
    assert api('GET', '/products?sort=unexpected').status_code == 400


def test_api14_cart_upsert(api):
    assert api('PUT', '/cart/2', json={'quantity':2}).status_code == 200
    assert api('PUT', '/cart/2', json={'quantity':3}).status_code == 200
    r = api('GET', '/cart')
    assert r.status_code == 200 and r.json()['count'] == 3 and r.json()['total_cents'] == 1797 and len(r.json()['items']) == 1


def test_api15_bad_quantity(api):
    assert api('PUT', '/cart/2', json={'quantity':0}).status_code == 400


def test_api16_missing_product(api):
    assert api('PUT', '/cart/999', json={'quantity':1}).status_code == 404


def test_api17_remove_cart(api):
    assert api('PUT', '/cart/2', json={'quantity':1}).status_code == 200
    assert api('DELETE', '/cart/2').status_code == 200
    assert api('GET', '/cart').json()['count'] == 0


def test_api18_empty_checkout(api):
    assert api('POST', '/orders', json={'customer':'QA', 'postal_code':'6000'}).status_code == 400


def test_api19_checkout(api):
    assert api('PUT', '/cart/2', json={'quantity':2}).status_code == 200
    r = api('POST', '/orders', json={'customer':'QA', 'postal_code':'6000'})
    assert r.status_code == 201 and r.json()['total_cents'] == 1198
    assert api('GET', '/cart').json()['count'] == 0
    assert api('GET', '/orders').json()[0]['id'] == r.json()['id']


def test_api20_create_task(api):
    r = api('POST', '/tasks', json={'title':'Review', 'description':'Notes', 'priority':'high'})
    assert r.status_code == 201 and r.json()['title'] == 'Review' and r.json()['status'] == 'open' and r.json()['priority'] == 'high'


def test_api21_get_task(api):
    tid = api('POST', '/tasks', json={'title':'Review'}).json()['id']
    r = api('GET', f'/tasks/{tid}')
    assert r.status_code == 200 and r.json()['title'] == 'Review'


def test_api22_edit_task(api):
    tid = api('POST', '/tasks', json={'title':'Old'}).json()['id']
    r = api('PUT', f'/tasks/{tid}', json={'title':'New', 'status':'done'})
    assert r.status_code == 200 and r.json()['title'] == 'New' and r.json()['status'] == 'done'


def test_api23_delete_task(api):
    tid = api('POST', '/tasks', json={'title':'Remove'}).json()['id']
    assert api('DELETE', f'/tasks/{tid}').status_code == 200
    assert api('GET', f'/tasks/{tid}').status_code == 404


def test_api24_invalid_task(api):
    assert api('POST', '/tasks', json={'title':'  '}).status_code == 400


def test_api25_owner_isolation(server, api):
    tid = api('POST', '/tasks', json={'title':'Private'}).json()['id']
    headers = other(server)
    assert requests.get(server[0]+f'/api/tasks/{tid}', headers=headers, timeout=5).status_code == 404
    assert requests.put(server[0]+f'/api/tasks/{tid}', headers=headers, json={'title':'Changed'}, timeout=5).status_code == 404
    assert requests.delete(server[0]+f'/api/tasks/{tid}', headers=headers, timeout=5).status_code == 404
    assert api('GET', f'/tasks/{tid}').json()['title'] == 'Private'


def test_api26_password_exact_match(server):
    user = {'username':'space_user', 'password':'  exact-pass  '}
    assert post(server, '/auth/register', user).status_code == 201
    assert post(server, '/auth/login', {'username':'space_user', 'password':'exact-pass'}).status_code == 401
    assert post(server, '/auth/login', user).status_code == 200


def test_api27_checkout_stock_conflict_rollback(server, api):
    headers = other(server)
    base = server[0]+'/api'
    order = {'customer':'QA', 'postal_code':'6000'}
    assert api('PUT', '/cart/4', json={'quantity':10}).status_code == 200
    assert requests.put(base+'/cart/4', headers=headers, json={'quantity':10}, timeout=5).status_code == 200
    assert api('POST', '/orders', json=order).status_code == 201
    assert requests.post(base+'/orders', headers=headers, json=order, timeout=5).status_code == 409
    assert requests.get(base+'/cart', headers=headers, timeout=5).json()['count'] == 10
    assert requests.get(base+'/orders', headers=headers, timeout=5).json() == []
    assert next(x for x in api('GET', '/products').json() if x['id'] == 4)['stock'] == 0


def test_api28_reject_non_object_json(server):
    r = requests.post(server[0]+'/api/auth/register', json=['invalid'], timeout=5)
    assert r.status_code == 400 and r.json()['error'] == 'JSON object required'
