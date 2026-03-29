"""
routes/dataset.py
API Routes untuk Dataset Management (Dosen)
"""

from flask import Blueprint, request, jsonify
from models import db, Mahasiswa, User
from utils.auth_utils import role_required
from config import DATASET_DIR
import os
import cv2
import base64
import numpy as np

dataset_bp = Blueprint('dataset', __name__, url_prefix='/api/dataset')

@dataset_bp.route('/list', methods=['GET'])
@role_required('dosen')
def list_students(current_user):
    """
    List semua mahasiswa dan status dataset mereka
    
    GET /api/dataset/list
    """
    try:
        mahasiswa_list = Mahasiswa.query.all()
        
        result = []
        for mhs in mahasiswa_list:
            # Check folder dataset
            folder_path = os.path.join(DATASET_DIR, f'mahasiswa_{mhs.id}')
            image_count = 0
            
            if os.path.exists(folder_path):
                image_count = len([f for f in os.listdir(folder_path) 
                                 if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
            
            result.append({
                'id': mhs.id,
                'nim': mhs.nim,
                'nama': mhs.nama,
                'dataset_count': image_count,
                'is_trained': mhs.is_trained,
                'dataset_ready': image_count >= 30
            })
        
        return jsonify({
            'success': True,
            'students': result,
            'total': len(result)
        }), 200
        
    except Exception as e:
        print(f"Error listing students: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@dataset_bp.route('/add-student', methods=['POST'])
@role_required('dosen')
def add_student(current_user):
    """
    Tambah mahasiswa baru
    
    POST /api/dataset/add-student
    Body: {
        "nim": "4243250013",
        "nama": "Dinda Syafitri"
    }
    """
    try:
        data = request.get_json()
        
        nim = data.get('nim')
        nama = data.get('nama')
        
        if not nim or not nama:
            return jsonify({
                'success': False,
                'error': 'NIM and nama required'
            }), 400
        
        # Check if already exists
        existing = Mahasiswa.query.filter_by(nim=nim).first()
        if existing:
            return jsonify({
                'success': False,
                'error': 'Mahasiswa with this NIM already exists'
            }), 400
        
        # Create user account
        user = User(
            username=nim,
            nama=nama,
            role='mahasiswa'
        )
        user.set_password(nim)  # Default password = NIM
        
        db.session.add(user)
        db.session.flush()
        
        # Create mahasiswa record
        mahasiswa = Mahasiswa(
            user_id=user.id,
            nim=nim,
            nama=nama
        )
        
        db.session.add(mahasiswa)
        db.session.commit()
        
        # Create dataset folder
        folder_path = os.path.join(DATASET_DIR, f'mahasiswa_{mahasiswa.id}')
        os.makedirs(folder_path, exist_ok=True)
        
        return jsonify({
            'success': True,
            'message': 'Student added successfully',
            'student': mahasiswa.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        print(f"Error adding student: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@dataset_bp.route('/upload-image', methods=['POST'])
@role_required('dosen')
def upload_image(current_user):
    """
    Upload gambar untuk dataset mahasiswa
    
    POST /api/dataset/upload-image
    Body: {
        "student_id": 1,
        "image": "base64_encoded_image"
    }
    """
    try:
        data = request.get_json()
        
        student_id = data.get('student_id')
        image_base64 = data.get('image')
        
        if not student_id or not image_base64:
            return jsonify({
                'success': False,
                'error': 'student_id and image required'
            }), 400
        
        # Get mahasiswa
        mahasiswa = Mahasiswa.query.get(student_id)
        if not mahasiswa:
            return jsonify({
                'success': False,
                'error': 'Student not found'
            }), 404
        
        # Decode base64 image
        try:
            if ',' in image_base64:
                image_base64 = image_base64.split(',')[1]
            
            img_data = base64.b64decode(image_base64)
            nparr = np.frombuffer(img_data, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if img is None:
                raise ValueError("Failed to decode image")
            
        except Exception as e:
            return jsonify({
                'success': False,
                'error': f'Invalid image data: {str(e)}'
            }), 400
        
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Resize to standard size
        gray_resized = cv2.resize(gray, (200, 200))
        
        # Save to dataset folder
        folder_path = os.path.join(DATASET_DIR, f'mahasiswa_{student_id}')
        os.makedirs(folder_path, exist_ok=True)
        
        # Count existing images
        existing_count = len([f for f in os.listdir(folder_path) 
                             if f.lower().endswith('.jpg')])
        
        # Save image
        filename = f'{student_id}_{existing_count}.jpg'
        filepath = os.path.join(folder_path, filename)
        cv2.imwrite(filepath, gray_resized)
        
        # Update dataset count
        mahasiswa.dataset_count = existing_count + 1
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Image uploaded successfully',
            'filename': filename,
            'count': mahasiswa.dataset_count,
            'ready_for_training': mahasiswa.dataset_count >= 30
        }), 200
        
    except Exception as e:
        print(f"Error uploading image: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@dataset_bp.route('/delete-student/<int:student_id>', methods=['DELETE'])
@role_required('dosen')
def delete_student(current_user, student_id):
    """
    Hapus mahasiswa dan dataset nya
    
    DELETE /api/dataset/delete-student/<student_id>
    """
    try:
        mahasiswa = Mahasiswa.query.get(student_id)
        
        if not mahasiswa:
            return jsonify({
                'success': False,
                'error': 'Student not found'
            }), 404
        
        # Delete dataset folder
        folder_path = os.path.join(DATASET_DIR, f'mahasiswa_{student_id}')
        if os.path.exists(folder_path):
            import shutil
            shutil.rmtree(folder_path)
        
        # Delete from database
        user = mahasiswa.user
        db.session.delete(mahasiswa)
        db.session.delete(user)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Student deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        print(f"Error deleting student: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
