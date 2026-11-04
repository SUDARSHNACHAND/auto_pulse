import json

def test_login_success(client):
    res = client.post('/api/auth/login', json={
        'username': 'admin',
        'password': 'Admin@2026'
    })
    assert res.status_code == 200
    data = res.get_json()
    assert 'user' in data
    assert data['user']['username'] == 'admin'

def test_login_invalid_password(client):
    res = client.post('/api/auth/login', json={
        'username': 'admin',
        'password': 'WrongPassword'
    })
    assert res.status_code == 401

def test_register_new_user(client):
    res = client.post('/api/auth/register', json={
        'username': 'driver_tester',
        'email': 'driver_tester@test.com',
        'password': 'SecretPassword123',
        'role': 'driver'
    })
    assert res.status_code == 201
    data = res.get_json()
    assert data['user']['username'] == 'driver_tester'

def test_register_duplicate_username(client):
    res = client.post('/api/auth/register', json={
        'username': 'admin',
        'email': 'different_email@test.com',
        'password': 'Password123'
    })
    assert res.status_code == 409

def test_logout(client):
    res = client.post('/api/auth/logout')
    assert res.status_code == 200
