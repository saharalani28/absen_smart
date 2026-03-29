"""
routes/auth.py
API Routes untuk Authentication
"""

from flask import Blueprint, request, jsonify
from models import db, User, Mahasiswa
from utils.auth_utils import generate_token

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

@auth_bp.route('/login', methods=['POST'])
def login():
    """
    Login endpoint
    
    POST /api/auth/login
    Body: {
        "username": "NIM atau username dosen",
        "password": "password"
    }
    
    Response: {
        "success": true,
        "token": "jwt_token",
        "user": { user data }
    }
    """
    try:
        data = request.get_json()
        
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({
                'success': False,
                'error': 'Username and password required'
            }), 400
        
        # Find user
        user = User.query.filter_by(username=username).first()
        
        if not user:
            return jsonify({
                'success': False,
                'error': 'Invalid username or password'
            }), 401
        
        # Check password
        if not user.check_password(password):
            return jsonify({
                'success': False,
                'error': 'Invalid username or password'
            }), 401
        
        # Generate token
        token = generate_token(user.id, user.role)
        
        # Return user data
        user_data = user.to_dict()
        
        return jsonify({
            'success': True,
            'token': token,
            'user': user_data,
            'message': f'Welcome, {user.nama}!'
        }), 200
        
    except Exception as e:
        print(f"Error in login: {e}")
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


@auth_bp.route('/register-mahasiswa', methods=['POST'])
def register_mahasiswa():
    """
    Register mahasiswa baru
    
    POST /api/auth/register-mahasiswa
    Body: {
        "nim": "4243250013",
        "nama": "Dinda Syafitri",
        "password": "password123"
    }
    """
    try:
        data = request.get_json()
        
        nim = data.get('nim')
        nama = data.get('nama')
        password = data.get('password')
        
        if not nim or not nama or not password:
            return jsonify({
                'success': False,
                'error': 'NIM, nama, and password required'
            }), 400
        
        # Check if user already exists
        existing_user = User.query.filter_by(username=nim).first()
        if existing_user:
            return jsonify({
                'success': False,
                'error': 'NIM already registered'
            }), 400
        
        # Create user
        user = User(
            username=nim,
            nama=nama,
            role='mahasiswa'
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.flush()  # Get user.id
        
        # Create mahasiswa record
        mahasiswa = Mahasiswa(
            user_id=user.id,
            nim=nim,
            nama=nama
        )
        
        db.session.add(mahasiswa)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Mahasiswa registered successfully',
            'user': user.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        print(f"Error in register: {e}")
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500
