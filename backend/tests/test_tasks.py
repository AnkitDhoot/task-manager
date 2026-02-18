import pytest
from datetime import datetime, timedelta

def test_create_task(client, auth_headers):
    response = client.post('/api/tasks', 
        headers=auth_headers,
        json={
            'title': 'Test Task',
            'description': 'Test Description',
            'priority': 'high',
            'status': 'todo'
        }
    )
    
    assert response.status_code == 201
    data = response.get_json()
    assert data['task']['title'] == 'Test Task'
    assert data['task']['priority'] == 'high'

def test_create_task_missing_title(client, auth_headers):
    response = client.post('/api/tasks',
        headers=auth_headers,
        json={
            'description': 'No title task'
        }
    )
    
    assert response.status_code == 400

def test_create_task_invalid_status(client, auth_headers):
    response = client.post('/api/tasks',
        headers=auth_headers,
        json={
            'title': 'Test Task',
            'status': 'invalid_status'
        }
    )
    
    assert response.status_code == 400

def test_get_all_tasks(client, auth_headers):
    client.post('/api/tasks', headers=auth_headers, json={'title': 'Task 1'})
    client.post('/api/tasks', headers=auth_headers, json={'title': 'Task 2'})
    
    response = client.get('/api/tasks', headers=auth_headers)
    
    assert response.status_code == 200
    data = response.get_json()
    assert data['count'] == 2
    assert len(data['tasks']) == 2

def test_get_task_by_id(client, auth_headers):
    create_response = client.post('/api/tasks',
        headers=auth_headers,
        json={'title': 'Specific Task'}
    )
    task_id = create_response.get_json()['task']['id']
    
    response = client.get(f'/api/tasks/{task_id}', headers=auth_headers)
    
    assert response.status_code == 200
    assert response.get_json()['task']['title'] == 'Specific Task'

def test_get_nonexistent_task(client, auth_headers):
    response = client.get('/api/tasks/99999', headers=auth_headers)
    
    assert response.status_code == 404

def test_update_task(client, auth_headers):
    create_response = client.post('/api/tasks',
        headers=auth_headers,
        json={'title': 'Original Title', 'status': 'todo'}
    )
    task_id = create_response.get_json()['task']['id']
    
    response = client.put(f'/api/tasks/{task_id}',
        headers=auth_headers,
        json={'title': 'Updated Title', 'status': 'done'}
    )
    
    assert response.status_code == 200
    data = response.get_json()
    assert data['task']['title'] == 'Updated Title'
    assert data['task']['status'] == 'done'

def test_delete_task(client, auth_headers):
    create_response = client.post('/api/tasks',
        headers=auth_headers,
        json={'title': 'Task to Delete'}
    )
    task_id = create_response.get_json()['task']['id']
    
    response = client.delete(f'/api/tasks/{task_id}', headers=auth_headers)
    
    assert response.status_code == 200
    
    get_response = client.get(f'/api/tasks/{task_id}', headers=auth_headers)
    assert get_response.status_code == 404

def test_filter_tasks_by_status(client, auth_headers):
    client.post('/api/tasks', headers=auth_headers, json={'title': 'Todo Task', 'status': 'todo'})
    client.post('/api/tasks', headers=auth_headers, json={'title': 'Done Task', 'status': 'done'})
    
    response = client.get('/api/tasks?status=done', headers=auth_headers)
    
    assert response.status_code == 200
    data = response.get_json()
    assert data['count'] == 1
    assert data['tasks'][0]['status'] == 'done'

def test_search_tasks(client, auth_headers):
    client.post('/api/tasks', headers=auth_headers, json={'title': 'Python Development'})
    client.post('/api/tasks', headers=auth_headers, json={'title': 'JavaScript Coding'})
    
    response = client.get('/api/tasks?search=Python', headers=auth_headers)
    
    assert response.status_code == 200
    data = response.get_json()
    assert data['count'] == 1
    assert 'Python' in data['tasks'][0]['title']

def test_get_task_stats(client, auth_headers):
    client.post('/api/tasks', headers=auth_headers, json={'title': 'Task 1', 'status': 'todo'})
    client.post('/api/tasks', headers=auth_headers, json={'title': 'Task 2', 'status': 'done'})
    client.post('/api/tasks', headers=auth_headers, json={'title': 'Task 3', 'status': 'in_progress'})
    
    response = client.get('/api/tasks/stats', headers=auth_headers)
    
    assert response.status_code == 200
    stats = response.get_json()['stats']
    assert stats['total'] == 3
    assert stats['todo'] == 1
    assert stats['done'] == 1
    assert stats['in_progress'] == 1

def test_task_isolation_between_users(client):
    user1_response = client.post('/api/auth/register', json={
        'username': 'user1',
        'email': 'user1@example.com',
        'password': 'password123'
    })
    user1_token = user1_response.get_json()['access_token']
    user1_headers = {'Authorization': f'Bearer {user1_token}'}
    
    user2_response = client.post('/api/auth/register', json={
        'username': 'user2',
        'email': 'user2@example.com',
        'password': 'password123'
    })
    user2_token = user2_response.get_json()['access_token']
    user2_headers = {'Authorization': f'Bearer {user2_token}'}
    
    client.post('/api/tasks', headers=user1_headers, json={'title': 'User 1 Task'})
    
    response = client.get('/api/tasks', headers=user2_headers)
    
    assert response.status_code == 200
    assert response.get_json()['count'] == 0
