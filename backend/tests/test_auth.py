import pytest
from app.models import User
from app import db

def test_register_success(client):
    response = client.post('/api/auth/register', json={
        'username': 'newuser',
        'email': 'newuser@example.com',
        'password': 'password123'
    })
    
    assert response.status_code == 201
    data = response.get_json()
    assert 'access_token' in data
    assert data['user']['username'] == 'newuser'
    assert data['user']['email'] == 'newuser@example.com'

def test_register_duplicate_username(client):
    user_data = {
        'username': 'duplicate',
        'email': 'user1@example.com',
        'password': 'password123'
    }
    
    client.post('/api/auth/register', json=user_data)
    
    response = client.post('/api/auth/register', json={
        'username': 'duplicate',
        'email': 'user2@example.com',
        'password': 'password123'
    })
    
    assert response.status_code == 400
    assert 'already exists' in response.get_json()['error'].lower()

def test_register_invalid_email(client):
    response = client.post('/api/auth/register', json={
        'username': 'testuser',
        'email': 'invalidemail',
        'password': 'password123'
    })
    
    assert response.status_code == 400

def test_register_short_password(client):
    response = client.post('/api/auth/register', json={
        'username': 'testuser',
        'email': 'test@example.com',
        'password': '12345'
    })
    
    assert response.status_code == 400

def test_login_success(client):
    client.post('/api/auth/register', json={
        'username': 'loginuser',
        'email': 'login@example.com',
        'password': 'password123'
    })
    
    response = client.post('/api/auth/login', json={
        'username': 'loginuser',
        'password': 'password123'
    })
    
    assert response.status_code == 200
    data = response.get_json()
    assert 'access_token' in data
    assert data['user']['username'] == 'loginuser'

def test_login_invalid_credentials(client):
    response = client.post('/api/auth/login', json={
        'username': 'nonexistent',
        'password': 'wrongpassword'
    })
    
    assert response.status_code == 401

def test_get_current_user(client, auth_headers):
    response = client.get('/api/auth/me', headers=auth_headers)
    
    assert response.status_code == 200
    data = response.get_json()
    assert 'user' in data
    assert data['user']['username'] == 'testuser'

def test_get_current_user_no_token(client):
    response = client.get('/api/auth/me')
    
    assert response.status_code == 401
