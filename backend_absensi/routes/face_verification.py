"""
routes/face_verification.py
API Routes untuk Face Verification & Attendance
"""

from flask import Blueprint, request, jsonify
from models import db, Mahasiswa, Attendance, AttendanceSession
from utils.auth_utils import token_required, role_required
from services.face_detector import get_face_detector
from services.blink_detector import get_blink_detector
from services.texture_analyzer import get_texture_analyzer
from services.face_recognizer import get_face_recognizer
from datetime import datetime, date

face_bp = Blueprint('face', __name__, url_prefix='/api/face')

@face_bp.route('/verify', methods=['POST'])
@token_required
def verify_face(current_user):
    """
    Verify face dengan anti-spoofing untuk absensi
    
    POST /api/face/verify
    Headers: Authorization: Bearer <token>
    Body: {
        "image": "base64_encoded_image"
    }
    
    Response: {
        "success": true,
        "verified": true,
        "student": { ... },
        "anti_spoofing": { ... },
        "attendance_saved": true
    }
    """
    try:
        data = request.get_json()
        image_base64 = data.get('image')
        
        if not image_base64:
            return jsonify({
                'success': False,
                'error': 'Image data required'
            }), 400
        
        # Initialize services
        face_detector = get_face_detector()
        blink_detector = get_blink_detector()
        texture_analyzer = get_texture_analyzer()
        face_recognizer = get_face_recognizer()
        
        # STEP 1: Process image for recognition
        print("STEP 1: Processing image...")
        process_result = face_detector.process_for_recognition(image_base64)
        
        if not process_result['success']:
            return jsonify({
                'success': False,
                'error': 'No face detected',
                'details': process_result
            }), 400
        
        face_roi = process_result['face_roi']
        face_roi_original = process_result['face_roi_original']
        eyes = process_result['eyes']
        
        # STEP 2: Anti-Spoofing - Blink Detection
        print("STEP 2: Blink detection...")
        blink_result = blink_detector.verify_liveness_simple(eyes, face_roi_original)
        
        blink_verified = blink_result['verified']
        
        # STEP 3: Anti-Spoofing - Texture Analysis
        print("STEP 3: Texture analysis...")
        texture_result = texture_analyzer.verify_anti_spoofing(face_roi_original)
        
        texture_verified = texture_result['verified']
        lbp_variance = texture_result['variance']
        
        # Check anti-spoofing
        if not blink_verified:
            return jsonify({
                'success': False,
                'verified': False,
                'error': 'Liveness check failed - Blink not detected',
                'anti_spoofing': {
                    'blink_verified': False,
                    'blink_details': blink_result,
                    'texture_verified': False,
                    'message': 'Please blink or move your face'
                }
            }), 400
        
        if not texture_verified:
            return jsonify({
                'success': False,
                'verified': False,
                'error': 'Spoofing detected - Please use real face',
                'anti_spoofing': {
                    'blink_verified': True,
                    'texture_verified': False,
                    'texture_details': texture_result,
                    'message': f'LBP Variance too low: {lbp_variance:.2f}'
                }
            }), 400
        
        # STEP 4: Face Recognition
        print("STEP 4: Face recognition...")
        recognition_result = face_recognizer.predict(face_roi)
        
        if not recognition_result['recognized']:
            return jsonify({
                'success': False,
                'verified': False,
                'error': 'Face not recognized',
                'anti_spoofing': {
                    'blink_verified': True,
                    'texture_verified': True,
                    'lbp_variance': lbp_variance
                },
                'recognition': {
                    'recognized': False,
                    'confidence': recognition_result['confidence'],
                    'message': 'Face not in database'
                }
            }), 400
        
        student_id = recognition_result['student_id']
        confidence = recognition_result['confidence']
        
        # Get mahasiswa data
        mahasiswa = Mahasiswa.query.get(student_id)
        
        if not mahasiswa:
            return jsonify({
                'success': False,
                'error': 'Student not found in database'
            }), 404
        
        # STEP 5: Check duplicate attendance (sudah absen hari ini?)
        today = date.today()
        existing_attendance = Attendance.query.filter_by(
            mahasiswa_id=mahasiswa.id,
            tanggal=today
        ).first()
        
        if existing_attendance:
            return jsonify({
                'success': True,
                'verified': True,
                'already_present': True,
                'student': mahasiswa.to_dict(),
                'attendance': existing_attendance.to_dict(),
                'message': f'{mahasiswa.nama} sudah absen hari ini'
            }), 200
        
        # STEP 6: Save attendance
        print("STEP 5: Saving attendance...")
        
        # Get active session
        active_session = AttendanceSession.query.filter_by(is_active=True).first()
        
        attendance = Attendance(
            mahasiswa_id=mahasiswa.id,
            session_id=active_session.id if active_session else None,
            confidence=confidence,
            blink_verified=True,
            texture_verified=True,
            lbp_variance=lbp_variance,
            status='Hadir',
            ip_address=request.remote_addr,
            user_agent=request.headers.get('User-Agent')
        )
        
        db.session.add(attendance)
        db.session.commit()
        
        # SUCCESS!
        return jsonify({
            'success': True,
            'verified': True,
            'attendance_saved': True,
            'student': {
                'id': mahasiswa.id,
                'nim': mahasiswa.nim,
                'nama': mahasiswa.nama,
                'confidence': round(confidence, 2),
                'timestamp': attendance.waktu_scan.isoformat()
            },
            'anti_spoofing': {
                'blink_verified': True,
                'texture_verified': True,
                'lbp_variance': round(lbp_variance, 2)
            },
            'attendance': attendance.to_dict(),
            'message': f'Absensi berhasil! Selamat datang, {mahasiswa.nama}'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        print(f"Error in face verification: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': 'Internal server error',
            'details': str(e)
        }), 500


@face_bp.route('/check-model', methods=['GET'])
def check_model():
    """
    Check apakah model sudah trained
    
    GET /api/face/check-model
    """
    try:
        recognizer = get_face_recognizer()
        status = recognizer.get_training_status()
        
        return jsonify({
            'success': True,
            'status': status
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
