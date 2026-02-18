from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models.task import Task
from app.models.user import User
from app import db
from datetime import datetime
from sqlalchemy import or_

# Task management blueprint handles CRUD operations for tasks
tasks_bp = Blueprint('tasks', __name__)

@tasks_bp.route('', methods=['GET'])
@jwt_required()
def get_tasks():
    """Get all tasks for authenticated user with optional filtering.
    
    Supports filtering by status, priority, and text search.
    All queries are scoped to the authenticated user.
    """
    try:
        # Get user ID from JWT token, not from request
        user_id = get_jwt_identity()
        
        # Extract optional filter parameters
        status = request.args.get('status')
        priority = request.args.get('priority')
        search = request.args.get('search')
        
        # Start with base query scoped to user
        query = Task.query.filter_by(user_id=user_id)
        
        # Apply filters if provided
        if status:
            query = query.filter_by(status=status)
        
        if priority:
            query = query.filter_by(priority=priority)
        
        # Search across title and description (case-insensitive)
        if search:
            search_term = f"%{search}%"
            query = query.filter(
                or_(
                    Task.title.ilike(search_term),
                    Task.description.ilike(search_term)
                )
            )
        
        tasks = query.order_by(Task.created_at.desc()).all()
        
        return {
            'tasks': [task.to_dict() for task in tasks],
            'count': len(tasks)
        }, 200
        
    except Exception as e:
        return {'error': 'Internal server error'}, 500

@tasks_bp.route('/<int:task_id>', methods=['GET'])
@jwt_required()
def get_task(task_id):
    try:
        user_id = get_jwt_identity()
        task = Task.query.filter_by(id=task_id, user_id=user_id).first()
        
        if not task:
            return {'error': 'Task not found'}, 404
        
        return {'task': task.to_dict()}, 200
        
    except Exception as e:
        return {'error': 'Internal server error'}, 500

@tasks_bp.route('', methods=['POST'])
@jwt_required()
def create_task():
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data:
            return {'error': 'No data provided'}, 400
        
        title = data.get('title', '').strip()
        description = data.get('description', '').strip()
        status = data.get('status', 'todo')
        priority = data.get('priority', 'medium')
        due_date_str = data.get('due_date')
        
        due_date = None
        if due_date_str:
            try:
                due_date = datetime.fromisoformat(due_date_str.replace('Z', '+00:00'))
            except ValueError:
                return {'error': 'Invalid due_date format. Use ISO 8601 format'}, 400
        
        task = Task(
            title=title,
            description=description,
            status=status,
            priority=priority,
            due_date=due_date,
            user_id=user_id
        )
        
        task.validate()
        
        db.session.add(task)
        db.session.commit()
        
        return {
            'message': 'Task created successfully',
            'task': task.to_dict()
        }, 201
        
    except ValueError as e:
        return {'error': str(e)}, 400
    except Exception as e:
        db.session.rollback()
        return {'error': 'Internal server error'}, 500

@tasks_bp.route('/<int:task_id>', methods=['PUT'])
@jwt_required()
def update_task(task_id):
    try:
        user_id = get_jwt_identity()
        task = Task.query.filter_by(id=task_id, user_id=user_id).first()
        
        if not task:
            return {'error': 'Task not found'}, 404
        
        data = request.get_json()
        
        if not data:
            return {'error': 'No data provided'}, 400
        
        if 'title' in data:
            task.title = data['title'].strip()
        
        if 'description' in data:
            task.description = data['description'].strip()
        
        if 'status' in data:
            task.status = data['status']
        
        if 'priority' in data:
            task.priority = data['priority']
        
        if 'due_date' in data:
            if data['due_date']:
                try:
                    task.due_date = datetime.fromisoformat(data['due_date'].replace('Z', '+00:00'))
                except ValueError:
                    return {'error': 'Invalid due_date format. Use ISO 8601 format'}, 400
            else:
                task.due_date = None
        
        task.validate()
        
        db.session.commit()
        
        return {
            'message': 'Task updated successfully',
            'task': task.to_dict()
        }, 200
        
    except ValueError as e:
        return {'error': str(e)}, 400
    except Exception as e:
        db.session.rollback()
        return {'error': 'Internal server error'}, 500

@tasks_bp.route('/<int:task_id>', methods=['DELETE'])
@jwt_required()
def delete_task(task_id):
    try:
        user_id = get_jwt_identity()
        task = Task.query.filter_by(id=task_id, user_id=user_id).first()
        
        if not task:
            return {'error': 'Task not found'}, 404
        
        db.session.delete(task)
        db.session.commit()
        
        return {'message': 'Task deleted successfully'}, 200
        
    except Exception as e:
        db.session.rollback()
        return {'error': 'Internal server error'}, 500

@tasks_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_stats():
    try:
        user_id = get_jwt_identity()
        
        total = Task.query.filter_by(user_id=user_id).count()
        todo = Task.query.filter_by(user_id=user_id, status='todo').count()
        in_progress = Task.query.filter_by(user_id=user_id, status='in_progress').count()
        done = Task.query.filter_by(user_id=user_id, status='done').count()
        
        return {
            'stats': {
                'total': total,
                'todo': todo,
                'in_progress': in_progress,
                'done': done
            }
        }, 200
        
    except Exception as e:
        return {'error': 'Internal server error'}, 500
