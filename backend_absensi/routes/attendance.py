"""
routes/attendance.py
API Routes untuk Attendance & Dashboard
"""

from flask import Blueprint, request, jsonify, send_file
from models import db, Attendance, Mahasiswa, AttendanceSession, User
from utils.auth_utils import token_required, role_required
from datetime import datetime, date, timedelta
import pandas as pd
import os
from config import EXPORT_DIR

attendance_bp = Blueprint('attendance', __name__, url_prefix='/api/attendance')

@attendance_bp.route('/today', methods=['GET'])
@role_required(['mahasiswa', 'dosen'])
def get_today_attendance(current_user):
    """
    Get attendance data hari ini
    
    GET /api/attendance/today
    """
    try:
        today = date.today()
        
        attendances = Attendance.query.filter_by(tanggal=today).all()
        
        result = [att.to_dict() for att in attendances]
        
        return jsonify({
            'success': True,
            'date': today.isoformat(),
            'total': len(result),
            'attendances': result
        }), 200
        
    except Exception as e:
        print(f"Error getting today attendance: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@attendance_bp.route('/history', methods=['GET'])
@role_required(['mahasiswa', 'dosen'])
def get_attendance_history(current_user):
    """
    Get attendance history
    
    GET /api/attendance/history?days=7
    """
    try:
        days = request.args.get('days', 7, type=int)
        
        start_date = date.today() - timedelta(days=days)
        
        attendances = Attendance.query.filter(
            Attendance.tanggal >= start_date
        ).order_by(Attendance.waktu_scan.desc()).all()
        
        result = [att.to_dict() for att in attendances]
        
        return jsonify({
            'success': True,
            'start_date': start_date.isoformat(),
            'end_date': date.today().isoformat(),
            'total': len(result),
            'attendances': result
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@attendance_bp.route('/export', methods=['GET'])
@role_required('dosen')
def export_to_excel(current_user):
    """
    Export attendance data ke Excel
    
    GET /api/attendance/export?days=7
    """
    try:
        days = request.args.get('days', 30, type=int)
        
        start_date = date.today() - timedelta(days=days)
        
        attendances = Attendance.query.filter(
            Attendance.tanggal >= start_date
        ).order_by(Attendance.tanggal.desc(), Attendance.waktu_scan.desc()).all()
        
        if not attendances:
            return jsonify({
                'success': False,
                'error': 'No attendance data to export'
            }), 404
        
        # Convert to Excel format
        data = [att.to_excel_dict() for att in attendances]
        df = pd.DataFrame(data)
        
        # Create export folder
        os.makedirs(EXPORT_DIR, exist_ok=True)
        
        # Generate filename
        filename = f'attendance_{date.today().isoformat()}.xlsx'
        filepath = os.path.join(EXPORT_DIR, filename)
        
        # Save to Excel
        df.to_excel(filepath, index=False, engine='openpyxl')
        
        # Send file
        return send_file(
            filepath,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=filename
        )
        
    except Exception as e:
        print(f"Error exporting to Excel: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@attendance_bp.route('/dashboard-stats', methods=['GET'])
@role_required('dosen')
def get_dashboard_stats(current_user):
    """
    Get dashboard statistics
    
    GET /api/dashboard-stats
    """
    try:
        # Total mahasiswa
        total_mahasiswa = Mahasiswa.query.count()
        
        # Hadir hari ini
        today = date.today()
        hadir_hari_ini = Attendance.query.filter_by(tanggal=today).count()
        
        # Session aktif
        active_session = AttendanceSession.query.filter_by(is_active=True).first()
        session_active = active_session is not None
        
        # Recent attendances (5 terakhir)
        recent_attendances = Attendance.query.filter_by(tanggal=today)\
            .order_by(Attendance.waktu_scan.desc())\
            .limit(5)\
            .all()
        
        return jsonify({
            'success': True,
            'stats': {
                'total_mahasiswa': total_mahasiswa,
                'hadir_hari_ini': hadir_hari_ini,
                'session_active': session_active,
                'session_info': active_session.to_dict() if active_session else None,
                'attendance_percentage': round((hadir_hari_ini / total_mahasiswa * 100), 1) if total_mahasiswa > 0 else 0
            },
            'recent_attendances': [att.to_dict() for att in recent_attendances]
        }), 200
        
    except Exception as e:
        print(f"Error getting dashboard stats: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# Session Management Routes
@attendance_bp.route('/session/start', methods=['POST'])
@role_required('dosen')
def start_session(current_user):
    """
    Start attendance session
    
    POST /api/attendance/session/start
    Body: {
        "mata_kuliah": "Pengolahan Citra Digital",
        "notes": "optional notes"
    }
    """
    try:
        data = request.get_json()
        
        # Close any existing active session
        active_sessions = AttendanceSession.query.filter_by(is_active=True).all()
        for sess in active_sessions:
            sess.close_session()
        
        # Create new session
        session = AttendanceSession(
            mata_kuliah=data.get('mata_kuliah', 'Pengolahan Citra Digital'),
            dosen_id=current_user['user_id'],
            notes=data.get('notes')
        )
        
        db.session.add(session)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Session started',
            'session': session.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@attendance_bp.route('/session/close', methods=['POST'])
@role_required('dosen')
def close_session(current_user):
    """
    Close active session
    
    POST /api/attendance/session/close
    """
    try:
        active_session = AttendanceSession.query.filter_by(is_active=True).first()
        
        if not active_session:
            return jsonify({
                'success': False,
                'error': 'No active session'
            }), 404
        
        active_session.close_session()
        
        return jsonify({
            'success': True,
            'message': 'Session closed',
            'session': active_session.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@attendance_bp.route('/session/active', methods=['GET'])
@role_required(['mahasiswa', 'dosen'])
def get_active_session(current_user):
    """
    Get active session info
    
    GET /api/attendance/session/active
    """
    try:
        active_session = AttendanceSession.query.filter_by(is_active=True).first()
        
        if not active_session:
            return jsonify({
                'success': True,
                'active': False,
                'session': None
            }), 200
        
        return jsonify({
            'success': True,
            'active': True,
            'session': active_session.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
