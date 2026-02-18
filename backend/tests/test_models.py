import pytest
from datetime import datetime, timedelta
from app.models import User, Task
from app import db

def test_user_password_hashing(app):
    with app.app_context():
        user = User(username='testuser', email='test@example.com')
        user.set_password('mypassword')
        
        assert user.password_hash != 'mypassword'
        assert user.check_password('mypassword')
        assert not user.check_password('wrongpassword')

def test_user_password_validation(app):
    with app.app_context():
        user = User(username='testuser', email='test@example.com')
        
        with pytest.raises(ValueError):
            user.set_password('short')

def test_task_validation_empty_title(app):
    with app.app_context():
        user = User(username='testuser', email='test@example.com')
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()
        
        task = Task(title='', user_id=user.id)
        
        with pytest.raises(ValueError):
            task.validate()

def test_task_validation_invalid_status(app):
    with app.app_context():
        user = User(username='testuser', email='test@example.com')
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()
        
        task = Task(title='Test Task', status='invalid', user_id=user.id)
        
        with pytest.raises(ValueError):
            task.validate()

def test_task_validation_invalid_priority(app):
    with app.app_context():
        user = User(username='testuser', email='test@example.com')
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()
        
        task = Task(title='Test Task', priority='urgent', user_id=user.id)
        
        with pytest.raises(ValueError):
            task.validate()

def test_task_to_dict(app):
    with app.app_context():
        user = User(username='testuser', email='test@example.com')
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()
        
        task = Task(
            title='Test Task',
            description='Test Description',
            status='todo',
            priority='high',
            user_id=user.id
        )
        db.session.add(task)
        db.session.commit()
        
        task_dict = task.to_dict()
        
        assert task_dict['title'] == 'Test Task'
        assert task_dict['description'] == 'Test Description'
        assert task_dict['status'] == 'todo'
        assert task_dict['priority'] == 'high'
        assert 'created_at' in task_dict
        assert 'updated_at' in task_dict

def test_user_task_relationship(app):
    with app.app_context():
        user = User(username='testuser', email='test@example.com')
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()
        
        task1 = Task(title='Task 1', user_id=user.id)
        task2 = Task(title='Task 2', user_id=user.id)
        db.session.add_all([task1, task2])
        db.session.commit()
        
        assert user.tasks.count() == 2
        assert task1.author == user
        assert task2.author == user
