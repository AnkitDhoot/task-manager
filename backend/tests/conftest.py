import pytest
from app import create_app, db
from app.models import User, Task
from config import TestConfig

@pytest.fixture
def app():
    app = create_app(TestConfig)
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def runner(app):
    return app.test_cli_runner()

@pytest.fixture
def auth_headers(client):
    user_data = {
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'testpass123'
    }
    
    response = client.post('/api/auth/register', json=user_data)
    token = response.get_json()['access_token']
    
    return {'Authorization': f'Bearer {token}'}

@pytest.fixture
def sample_user(app):
    with app.app_context():
        user = User(username='sampleuser', email='sample@example.com')
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()
        return user.id
