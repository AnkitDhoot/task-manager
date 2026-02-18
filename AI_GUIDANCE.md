# AI Agent Guidelines for Task Manager Project

This document defines comprehensive rules, constraints, and coding standards that AI agents must follow when generating code for this project. These guidelines ensure security, maintainability, and code quality.

## Project Architecture

**Stack**: Flask (Python 3.8+) + React 18 (TypeScript 4.9+) + PostgreSQL/SQLite  
**Pattern**: RESTful API with JWT authentication, component-based frontend  
**Principles**: Security-first, type-safe, test-driven, clean architecture

## Core Security Rules (CRITICAL)

### Authentication & Authorization

**Rule 1: JWT-Based Authentication**
```python
# REQUIRED: All protected routes must use JWT decorator
@tasks_bp.route('/endpoint', methods=['POST'])
@jwt_required()
def protected_endpoint():
    user_id = get_jwt_identity()  # ALWAYS get from token
    # Never trust user_id from request body/params
```

**Rule 2: User Data Isolation**
```python
# CORRECT: Scope all queries to authenticated user
tasks = Task.query.filter_by(user_id=user_id).all()

# INCORRECT: Never allow access to all data
tasks = Task.query.all()  # FORBIDDEN
```

**Rule 3: Ownership Verification**
```python
# REQUIRED: Verify ownership before update/delete operations
task = Task.query.filter_by(id=task_id, user_id=user_id).first()
if not task:
    return {'error': 'Task not found'}, 404
# Only proceed if user owns the resource
```

### Input Validation & Sanitization

**Rule 4: Validate All Inputs**
```python
# REQUIRED validation order:
# 1. Check data exists
if not data:
    return {'error': 'No data provided'}, 400

# 2. Extract and sanitize
title = data.get('title', '').strip()

# 3. Validate required fields
if not title:
    return {'error': 'Title is required'}, 400

# 4. Validate constraints
if len(title) > 140:
    return {'error': 'Title must be 140 characters or less'}, 400

# 5. Validate enums
if status not in Task.VALID_STATUSES:
    return {'error': f'Status must be one of: {", ".join(Task.VALID_STATUSES)}'}, 400
```

**Rule 5: SQL Injection Prevention**
```python
# CORRECT: Use ORM with parameterized queries
task = Task.query.filter_by(id=task_id).first()
tasks = Task.query.filter(Task.title.ilike(f'%{search}%')).all()

# FORBIDDEN: Raw SQL with string formatting
query = f"SELECT * FROM tasks WHERE id = {task_id}"  # NEVER DO THIS
```

**Rule 6: Password Security**
```python
# REQUIRED: Hash all passwords
from werkzeug.security import generate_password_hash, check_password_hash

def set_password(self, password):
    # Enforce minimum length
    if len(password) < 6:
        raise ValueError("Password must be at least 6 characters")
    self.password_hash = generate_password_hash(password)

def check_password(self, password):
    return check_password_hash(self.password_hash, password)

# FORBIDDEN: Plain text storage
user.password = password  # NEVER DO THIS
```

## Backend Code Standards (Flask)

### Route Implementation Pattern

```python
@blueprint.route('/resource/<int:resource_id>', methods=['PUT'])
@jwt_required()
def update_resource(resource_id):
    """Update a resource owned by the authenticated user.
    
    Args:
        resource_id: ID of the resource to update
        
    Returns:
        JSON response with updated resource or error message
    """
    try:
        # Step 1: Get authenticated user ID from JWT token
        user_id = get_jwt_identity()
        
        # Step 2: Verify ownership and existence
        resource = Resource.query.filter_by(
            id=resource_id, 
            user_id=user_id
        ).first()
        
        if not resource:
            return {'error': 'Resource not found'}, 404
        
        # Step 3: Get and validate request data
        data = request.get_json()
        if not data:
            return {'error': 'No data provided'}, 400
        
        # Step 4: Validate and update individual fields
        if 'field' in data:
            field_value = data['field'].strip() if isinstance(data['field'], str) else data['field']
            
            # Field-specific validation
            if not field_value:
                return {'error': 'Field cannot be empty'}, 400
            
            if len(str(field_value)) > MAX_LENGTH:
                return {'error': f'Field must be {MAX_LENGTH} characters or less'}, 400
            
            resource.field = field_value
        
        # Step 5: Run model validation
        resource.validate()
        
        # Step 6: Commit to database
        db.session.commit()
        
        # Step 7: Return success response
        return {
            'message': 'Resource updated successfully',
            'resource': resource.to_dict()
        }, 200
        
    except ValueError as e:
        # Expected validation errors
        db.session.rollback()
        return {'error': str(e)}, 400
        
    except Exception as e:
        # Unexpected errors - log and rollback
        db.session.rollback()
        # In production: log the actual error for debugging
        return {'error': 'Internal server error'}, 500
```

### Model Design Pattern

```python
from datetime import datetime
from app import db

class Resource(db.Model):
    """Resource model with comprehensive validation.
    
    Each resource belongs to a single user and includes validation
    to ensure data integrity at the database level.
    """
    __tablename__ = 'resources'
    
    # Define valid enum values as class constants
    VALID_STATUSES = ['status1', 'status2', 'status3']
    VALID_PRIORITIES = ['low', 'medium', 'high']
    
    # Column definitions with constraints
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(140), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(20), default='status1', nullable=False)
    priority = db.Column(db.String(10), default='medium')
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    def validate(self):
        """Validate resource data before database operations.
        
        This method enforces business rules at the model level,
        preventing invalid states from being persisted.
        
        Raises:
            ValueError: If any validation rule fails with descriptive message
        """
        # Validate required fields
        if not self.title or len(self.title.strip()) == 0:
            raise ValueError("Title cannot be empty")
        
        # Validate length constraints
        if len(self.title) > 140:
            raise ValueError("Title must be 140 characters or less")
        
        # Validate enum values
        if self.status not in self.VALID_STATUSES:
            raise ValueError(f"Status must be one of: {', '.join(self.VALID_STATUSES)}")
        
        if self.priority and self.priority not in self.VALID_PRIORITIES:
            raise ValueError(f"Priority must be one of: {', '.join(self.VALID_PRIORITIES)}")
        
        # Validate business rules
        if self.due_date and self.due_date < datetime.utcnow():
            raise ValueError("Due date cannot be in the past")
    
    def to_dict(self):
        """Convert model to dictionary for JSON serialization.
        
        Returns:
            dict: Resource data excluding sensitive information
        """
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'priority': self.priority,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
    
    def __repr__(self):
        return f'<Resource {self.title}>'
```

### Testing Standards

```python
import pytest
from app.models.resource import Resource

def test_create_resource_success(client, auth_headers):
    """Test successful resource creation with valid data."""
    response = client.post('/api/resources',
        headers=auth_headers,
        json={
            'title': 'Valid Resource',
            'description': 'Valid description',
            'status': 'status1',
            'priority': 'high'
        }
    )
    
    assert response.status_code == 201
    data = response.get_json()
    assert 'resource' in data
    assert data['resource']['title'] == 'Valid Resource'

def test_create_resource_missing_title(client, auth_headers):
    """Test resource creation fails without required title."""
    response = client.post('/api/resources',
        headers=auth_headers,
        json={'description': 'No title provided'}
    )
    
    assert response.status_code == 400
    data = response.get_json()
    assert 'error' in data
    assert 'title' in data['error'].lower()

def test_create_resource_invalid_status(client, auth_headers):
    """Test resource creation fails with invalid enum value."""
    response = client.post('/api/resources',
        headers=auth_headers,
        json={
            'title': 'Valid Title',
            'status': 'invalid_status'
        }
    )
    
    assert response.status_code == 400
    data = response.get_json()
    assert 'error' in data

def test_create_resource_unauthorized(client):
    """Test resource creation requires authentication."""
    response = client.post('/api/resources',
        json={'title': 'Valid Title'}
    )
    
    assert response.status_code == 401

def test_update_resource_wrong_user(client, auth_headers, other_user_resource):
    """Test users cannot update resources they don't own."""
    response = client.put(f'/api/resources/{other_user_resource.id}',
        headers=auth_headers,
        json={'title': 'Hacked Title'}
    )
    
    assert response.status_code == 404

def test_model_validation_empty_title():
    """Test model validation rejects empty titles."""
    resource = Resource(title='', status='status1')
    
    with pytest.raises(ValueError, match='Title cannot be empty'):
        resource.validate()

def test_model_validation_invalid_status():
    """Test model validation rejects invalid status values."""
    resource = Resource(title='Valid', status='invalid')
    
    with pytest.raises(ValueError, match='Status must be one of'):
        resource.validate()
```

## Frontend Code Standards (React + TypeScript)

### Type Definitions

```typescript
// Define strict types for all data structures
interface User {
  id: number;
  username: string;
  email: string;
  created_at: string;
}

interface Task {
  id: number;
  title: string;
  description: string;
  status: 'todo' | 'in_progress' | 'done';  // Literal types for enums
  priority: 'low' | 'medium' | 'high';
  due_date: string | null;
  created_at: string;
  updated_at: string;
}

interface ApiError {
  error: string;
}

interface TasksResponse {
  tasks: Task[];
  count: number;
}

interface TaskResponse {
  task: Task;
  message?: string;
}
```

### API Client Pattern

```typescript
import axios, { AxiosResponse, AxiosError } from 'axios';

// Centralized API configuration
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor: inject JWT token automatically
api.interceptors.request.use(
  (config: any) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error: any) => Promise.reject(error)
);

// Response interceptor: handle authentication errors globally
api.interceptors.response.use(
  (response: AxiosResponse) => response,
  (error: AxiosError) => {
    if (error.response?.status === 401) {
      // Clear auth state and redirect to login
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Typed API methods
export const tasksAPI = {
  getTasks: (params?: { status?: string; priority?: string; search?: string }) =>
    api.get<TasksResponse>('/tasks', { params }),
    
  getTask: (id: number) =>
    api.get<TaskResponse>(`/tasks/${id}`),
    
  createTask: (data: Partial<Task>) =>
    api.post<TaskResponse>('/tasks', data),
    
  updateTask: (id: number, data: Partial<Task>) =>
    api.put<TaskResponse>(`/tasks/${id}`, data),
    
  deleteTask: (id: number) =>
    api.delete(`/tasks/${id}`),
    
  getStats: () =>
    api.get<{ stats: { total: number; todo: number; in_progress: number; done: number } }>('/tasks/stats'),
};

export type { User, Task, TasksResponse, TaskResponse };
export default api;
```

### Component Pattern

```typescript
import React, { useState, useEffect } from 'react';
import { tasksAPI, Task } from '../services/api';

interface TaskListProps {
  filterStatus?: 'todo' | 'in_progress' | 'done';
  onTaskUpdate?: () => void;
}

/**
 * TaskList component displays a list of tasks with filtering.
 * 
 * Handles loading states, error states, and empty states.
 * Implements optimistic updates for better UX.
 */
function TaskList({ filterStatus, onTaskUpdate }: TaskListProps) {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    loadTasks();
  }, [filterStatus]);

  const loadTasks = async () => {
    setLoading(true);
    setError('');
    
    try {
      const response = await tasksAPI.getTasks({ status: filterStatus });
      setTasks(response.data.tasks);
    } catch (err: any) {
      setError(err.response?.data?.error || 'Failed to load tasks');
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (taskId: number) => {
    // Optimistic update: remove from UI immediately
    const previousTasks = [...tasks];
    setTasks(tasks.filter(t => t.id !== taskId));
    
    try {
      await tasksAPI.deleteTask(taskId);
      onTaskUpdate?.();
    } catch (err: any) {
      // Rollback on error
      setTasks(previousTasks);
      setError(err.response?.data?.error || 'Failed to delete task');
    }
  };

  if (loading) {
    return <div className="loading">Loading tasks...</div>;
  }

  if (error) {
    return (
      <div className="error">
        <p>{error}</p>
        <button onClick={loadTasks}>Retry</button>
      </div>
    );
  }

  if (tasks.length === 0) {
    return <div className="empty">No tasks found</div>;
  }

  return (
    <div className="task-list">
      {tasks.map(task => (
        <TaskCard
          key={task.id}
          task={task}
          onDelete={() => handleDelete(task.id)}
          onUpdate={loadTasks}
        />
      ))}
    </div>
  );
}

export default TaskList;
```

## Validation Logic Standards

### Comprehensive Validation Checklist

**String Fields:**
- Check for null/undefined
- Trim whitespace
- Validate minimum length (if required)
- Validate maximum length
- Check for empty string after trimming

**Enum Fields:**
- Define valid values as constants
- Validate against constant list
- Provide clear error messages listing valid options

**Numeric Fields:**
- Check for null/undefined
- Validate type (ensure it's a number)
- Validate range (min/max)
- Check for negative values (if not allowed)

**Date Fields:**
- Validate format
- Check for past dates (if not allowed)
- Check for future dates (if not allowed)
- Validate date ranges (start < end)

**Email Fields:**
- Basic format check (contains @)
- Optional: regex validation for stricter checking
- Convert to lowercase for consistency

### Validation Examples

```python
def validate_task_input(data):
    """Comprehensive task input validation."""
    errors = []
    
    # Title validation
    title = data.get('title', '').strip()
    if not title:
        errors.append('Title is required')
    elif len(title) > 140:
        errors.append('Title must be 140 characters or less')
    
    # Status validation
    status = data.get('status')
    if status and status not in Task.VALID_STATUSES:
        errors.append(f'Status must be one of: {", ".join(Task.VALID_STATUSES)}')
    
    # Priority validation
    priority = data.get('priority')
    if priority and priority not in Task.VALID_PRIORITIES:
        errors.append(f'Priority must be one of: {", ".join(Task.VALID_PRIORITIES)}')
    
    # Due date validation
    due_date = data.get('due_date')
    if due_date:
        try:
            due_date_obj = datetime.fromisoformat(due_date)
            if due_date_obj < datetime.utcnow():
                errors.append('Due date cannot be in the past')
        except ValueError:
            errors.append('Invalid due date format')
    
    if errors:
        return {'valid': False, 'errors': errors}
    
    return {'valid': True, 'data': {
        'title': title,
        'status': status,
        'priority': priority,
        'due_date': due_date
    }}
```

## Error Handling Standards

### HTTP Status Codes

- **200 OK**: Successful GET, PUT requests
- **201 Created**: Successful POST (resource created)
- **204 No Content**: Successful DELETE
- **400 Bad Request**: Validation errors, malformed requests
- **401 Unauthorized**: Missing or invalid authentication
- **403 Forbidden**: Authenticated but not authorized
- **404 Not Found**: Resource doesn't exist or user doesn't own it
- **500 Internal Server Error**: Unexpected server errors

### Error Response Format

```python
# Consistent error response structure
return {
    'error': 'Clear, user-friendly error message'
}, status_code

# Examples:
return {'error': 'Title is required'}, 400
return {'error': 'Task not found'}, 404
return {'error': 'Internal server error'}, 500
```

### Database Transaction Handling

```python
try:
    # Perform database operations
    db.session.add(resource)
    db.session.commit()
    return {'resource': resource.to_dict()}, 201
    
except ValueError as e:
    # Validation errors - rollback and return 400
    db.session.rollback()
    return {'error': str(e)}, 400
    
except IntegrityError as e:
    # Database constraint violations
    db.session.rollback()
    return {'error': 'Database constraint violation'}, 400
    
except Exception as e:
    # Unexpected errors - rollback, log, return 500
    db.session.rollback()
    # Log the actual error for debugging
    app.logger.error(f'Unexpected error: {str(e)}')
    return {'error': 'Internal server error'}, 500
```

## Performance & Best Practices

### Database Query Optimization

```python
# Use indexes on foreign keys (already defined in models)
user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)

# Avoid N+1 queries - use eager loading when needed
tasks = Task.query.options(db.joinedload(Task.author)).filter_by(user_id=user_id).all()

# Use pagination for large datasets
page = request.args.get('page', 1, type=int)
per_page = request.args.get('per_page', 20, type=int)
tasks = Task.query.filter_by(user_id=user_id).paginate(page=page, per_page=per_page)

# Use select only needed columns for large datasets
tasks = db.session.query(Task.id, Task.title, Task.status).filter_by(user_id=user_id).all()
```

### Frontend Performance

```typescript
// Use React.memo for expensive components
const TaskCard = React.memo(({ task, onUpdate }: TaskCardProps) => {
  // Component implementation
});

// Debounce search inputs
const [searchTerm, setSearchTerm] = useState('');
const debouncedSearch = useDebounce(searchTerm, 500);

useEffect(() => {
  if (debouncedSearch) {
    searchTasks(debouncedSearch);
  }
}, [debouncedSearch]);

// Lazy load components
const Dashboard = React.lazy(() => import('./pages/Dashboard'));
```

## Code Quality Checklist

Before submitting code, verify:

**Security:**
- [ ] JWT authentication on protected routes
- [ ] User ID from token, not request
- [ ] All queries scoped to authenticated user
- [ ] Passwords hashed, never plain text
- [ ] No SQL injection vulnerabilities
- [ ] All inputs validated and sanitized

**Validation:**
- [ ] Required fields checked
- [ ] String lengths validated
- [ ] Enum values validated against constants
- [ ] Dates validated (format, past/future)
- [ ] Ownership verified before updates/deletes

**Error Handling:**
- [ ] Try-catch blocks on all routes
- [ ] Specific error messages
- [ ] Appropriate HTTP status codes
- [ ] Database rollback on errors
- [ ] Frontend error states handled

**Testing:**
- [ ] Success case tested
- [ ] Validation errors tested
- [ ] Authentication tested (401)
- [ ] Authorization tested (404)
- [ ] Edge cases tested

**Code Quality:**
- [ ] Type hints/interfaces added
- [ ] Comments explain complex logic
- [ ] No hardcoded values
- [ ] Follows existing patterns
- [ ] No deprecated libraries

**Performance:**
- [ ] Queries optimized (no N+1)
- [ ] Indexes on foreign keys
- [ ] Loading states in frontend
- [ ] Error states in frontend

## Forbidden Patterns

Never generate code that:

1. Gets user_id from request body/params instead of JWT token
2. Uses raw SQL with string concatenation
3. Stores passwords in plain text
4. Skips input validation
5. Ignores error handling
6. Returns all users' data without scoping
7. Hardcodes credentials or API keys
8. Uses deprecated libraries or methods
9. Breaks existing tests
10. Lacks type hints/interfaces

## Summary

These guidelines ensure:
- **Security**: Authentication, authorization, input validation
- **Quality**: Type safety, error handling, testing
- **Maintainability**: Clear patterns, documentation, consistency
- **Performance**: Optimized queries, efficient frontend

When in doubt:
1. Follow existing patterns in the codebase
2. Prioritize security over convenience
3. Validate before processing
4. Test all code paths
5. Keep it simple and readable
