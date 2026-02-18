from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from app.models.user import User
from app import db
from sqlalchemy.exc import IntegrityError

# Authentication blueprint handles user registration, login, and profile
auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new user account.
    
    Validates input, checks for duplicates, creates user with hashed password,
    and returns JWT token for immediate authentication.
    """
    try:
        data = request.get_json()
        
        if not data:
            return {'error': 'No data provided'}, 400
        
        # Extract and sanitize input
        username = data.get('username', '').strip()
        email = data.get('email', '').strip()
        password = data.get('password', '')
        
        # Basic validation
        if not username or not email or not password:
            return {'error': 'Username, email, and password are required'}, 400
        
        if len(username) < 3:
            return {'error': 'Username must be at least 3 characters long'}, 400
        
        # Simple email format check
        if '@' not in email:
            return {'error': 'Invalid email format'}, 400
        
        # Check for existing username
        if User.query.filter_by(username=username).first():
            return {'error': 'Username already exists'}, 400
        
        # Check for existing email    
        if User.query.filter_by(email=email).first():
            return {'error': 'Email already exists'}, 400
        
        # Create new user with hashed password
        user = User(username=username, email=email)
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        # Generate JWT token for immediate login
        access_token = create_access_token(identity=user.id)
        
        return {
            'message': 'User created successfully',
            'user': user.to_dict(),
            'access_token': access_token
        }, 201
        
    except ValueError as e:
        return {'error': str(e)}, 400
    except IntegrityError:
        db.session.rollback()
        return {'error': 'User already exists'}, 400
    except Exception as e:
        db.session.rollback()
        return {'error': 'Internal server error'}, 500

@auth_bp.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        
        if not data:
            return {'error': 'No data provided'}, 400
        
        username = data.get('username', '').strip()
        password = data.get('password', '')
        
        if not username or not password:
            return {'error': 'Username and password are required'}, 400
        
        user = User.query.filter_by(username=username).first()
        
        if not user or not user.check_password(password):
            return {'error': 'Invalid username or password'}, 401
        
        access_token = create_access_token(identity=user.id)
        
        return {
            'message': 'Login successful',
            'user': user.to_dict(),
            'access_token': access_token
        }, 200
        
    except Exception as e:
        return {'error': 'Internal server error'}, 500

@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return {'error': 'User not found'}, 404
        
        return {'user': user.to_dict()}, 200
        
    except Exception as e:
        return {'error': 'Internal server error'}, 500
