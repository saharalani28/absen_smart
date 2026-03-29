"""
utils/auth_utils.py
Utilities untuk JWT authentication
"""

import jwt
from datetime import datetime, timedelta
from functools import wraps
from flask import request, jsonify
from config import JWT_SECRET_KEY, JWT_ACCESS_TOKEN_EXPIRES

def generate_token(user_id, role):
    """
    Generate JWT token
    
    Args:
        user_id: User ID
        role: User role ('mahasiswa' atau 'dosen')
        
    Returns:
        str: JWT token
    """
    payload = {
        'user_id': user_id,
        'role': role,
        'exp': datetime.utcnow() + JWT_ACCESS_TOKEN_EXPIRES,
        'iat': datetime.utcnow()
    }
    
    token = jwt.encode(payload, JWT_SECRET_KEY, algorithm='HS256')
    return token

def decode_token(token):
    """
    Decode JWT token
    
    Args:
        token: JWT token string
        
    Returns:
        dict: Decoded payload atau None jika invalid
    """
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

def token_required(f):
    """
    Decorator untuk protect route dengan JWT
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        # Get token dari header
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(' ')[1]  # Format: "Bearer <token>"
            except IndexError:
                return jsonify({'error': 'Invalid token format'}), 401
        
        if not token:
            return jsonify({'error': 'Token is missing'}), 401
        
        # Decode token
        payload = decode_token(token)
        
        if not payload:
            return jsonify({'error': 'Token is invalid or expired'}), 401
        
        # Pass user info ke function
        return f(current_user=payload, *args, **kwargs)
    
    return decorated

def role_required(required_role):
    """
    Decorator untuk check user role
    
    Args:
        required_role: Role yang dibutuhkan ('mahasiswa', 'dosen', atau ['mahasiswa', 'dosen'])
    """
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            token = None
            
            # Get token dari header
            if 'Authorization' in request.headers:
                auth_header = request.headers['Authorization']
                try:
                    token = auth_header.split(' ')[1]
                except IndexError:
                    return jsonify({'error': 'Invalid token format'}), 401
            
            if not token:
                return jsonify({'error': 'Token is missing'}), 401
            
            # Decode token
            payload = decode_token(token)
            
            if not payload:
                return jsonify({'error': 'Token is invalid or expired'}), 401
            
            # Check role
            user_role = payload.get('role')
            
            if isinstance(required_role, list):
                if user_role not in required_role:
                    return jsonify({'error': f'Access denied. Required role: {required_role}'}), 403
            else:
                if user_role != required_role:
                    return jsonify({'error': f'Access denied. Required role: {required_role}'}), 403
            
            # Pass user info ke function
            return f(current_user=payload, *args, **kwargs)
        
        return decorated
    return decorator
