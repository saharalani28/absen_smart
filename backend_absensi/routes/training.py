"""
routes/training.py
API Routes untuk Training Model LBPH
"""

from flask import Blueprint, request, jsonify
from models import db, Mahasiswa
from utils.auth_utils import role_required
from services.face_recognizer import get_face_recognizer

training_bp = Blueprint('training', __name__, url_prefix='/api/training')

# Training status global (untuk tracking progress)
training_status = {
    'is_training': False,
    'progress': 0,
    'message': '',
    'result': None
}

@training_bp.route('/start', methods=['POST'])
@role_required('dosen')
def start_training(current_user):
    """
    Mulai training model LBPH
    
    POST /api/training/start
    
    Response: {
        "success": true,
        "message": "Training started",
        "result": { training result }
    }
    """
    global training_status
    
    try:
        # Check if already training
        if training_status['is_training']:
            return jsonify({
                'success': False,
                'error': 'Training already in progress'
            }), 400
        
        # Update status
        training_status['is_training'] = True
        training_status['progress'] = 0
        training_status['message'] = 'Starting training...'
        
        # Get recognizer service
        recognizer = get_face_recognizer()
        
        # Start training
        training_status['message'] = 'Training model...'
        training_status['progress'] = 50
        
        result = recognizer.train()
        
        if result['success']:
            # Update mahasiswa trained status
            for student_data in result['students']:
                student_id = student_data['id']
                mahasiswa = Mahasiswa.query.get(student_id)
                if mahasiswa:
                    mahasiswa.is_trained = True
            
            db.session.commit()
            
            training_status['progress'] = 100
            training_status['message'] = 'Training completed successfully'
            training_status['result'] = result
            
            return jsonify({
                'success': True,
                'message': 'Training completed successfully',
                'result': result
            }), 200
        else:
            training_status['message'] = f'Training failed: {result.get("message")}'
            training_status['result'] = result
            
            return jsonify({
                'success': False,
                'error': result.get('message'),
                'result': result
            }), 400
            
    except Exception as e:
        print(f"Error in training: {e}")
        import traceback
        traceback.print_exc()
        
        training_status['message'] = f'Error: {str(e)}'
        
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
        
    finally:
        training_status['is_training'] = False


@training_bp.route('/status', methods=['GET'])
@role_required(['mahasiswa', 'dosen'])
def get_status(current_user):
    """
    Get training status
    
    GET /api/training/status
    """
    try:
        recognizer = get_face_recognizer()
        model_status = recognizer.get_training_status()
        
        return jsonify({
            'success': True,
            'training_status': training_status,
            'model_status': model_status
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
