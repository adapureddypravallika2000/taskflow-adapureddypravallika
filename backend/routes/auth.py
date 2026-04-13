from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
import bcrypt
from database import db
from models import User
import logging
import re

logger = logging.getLogger(__name__)
auth_bp = Blueprint('auth', __name__)

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password):
    """Validate password strength"""
    return len(password) >= 6

@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new user"""
    try:
        data = request.get_json()
        
        # Validation
        errors = {}
        if not data.get('name'):
            errors['name'] = 'is required'
        if not data.get('email'):
            errors['email'] = 'is required'
        elif not validate_email(data['email']):
            errors['email'] = 'is invalid'
        if not data.get('password'):
            errors['password'] = 'is required'
        elif not validate_password(data['password']):
            errors['password'] = 'must be at least 6 characters'
        
        if errors:
            return jsonify({'error': 'validation failed', 'fields': errors}), 400
        
        # Check if user already exists
        existing_user = User.query.filter_by(email=data['email']).first()
        if existing_user:
            return jsonify({'error': 'validation failed', 'fields': {'email': 'already exists'}}), 400
        
        # Hash password with bcrypt (cost 12)
        hashed_password = bcrypt.hashpw(data['password'].encode('utf-8'), bcrypt.gensalt(12))
        
        # Create user
        user = User(
            name=data['name'],
            email=data['email'],
            password=hashed_password.decode('utf-8')
        )
        
        db.session.add(user)
        db.session.commit()
        
        # Create JWT token
        access_token = create_access_token(
            identity=str(user.id),
            additional_claims={'email': user.email}
        )
        
        logger.info(f"User registered successfully: {user.email}")
        
        return jsonify({
            'token': access_token,
            'user': user.to_dict()
        }), 201
        
    except Exception as e:
        logger.error(f"Error during registration: {str(e)}")
        db.session.rollback()
        return jsonify({'error': 'internal server error'}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """Login user"""
    try:
        data = request.get_json()
        
        # Validation
        errors = {}
        if not data.get('email'):
            errors['email'] = 'is required'
        if not data.get('password'):
            errors['password'] = 'is required'
        
        if errors:
            return jsonify({'error': 'validation failed', 'fields': errors}), 400
        
        # Find user
        user = User.query.filter_by(email=data['email']).first()
        
        if not user:
            return jsonify({'error': 'invalid credentials'}), 401
        
        # Verify password
        if not bcrypt.checkpw(data['password'].encode('utf-8'), user.password.encode('utf-8')):
            return jsonify({'error': 'invalid credentials'}), 401
        
        # Create JWT token
        access_token = create_access_token(
            identity=str(user.id),
            additional_claims={'email': user.email}
        )
        
        logger.info(f"User logged in successfully: {user.email}")
        
        return jsonify({
            'token': access_token,
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        logger.error(f"Error during login: {str(e)}")
        return jsonify({'error': 'internal server error'}), 500
