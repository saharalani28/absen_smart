"""
models/session.py
Model AttendanceSession - Kontrol sesi absensi kelas
"""

from . import db
from datetime import datetime

class AttendanceSession(db.Model):
    """
    Model Attendance Session
    Untuk kontrol sesi absensi (dosen buka/tutup sesi)
    """
    __tablename__ = 'attendance_sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    mata_kuliah = db.Column(db.String(200), default='Pengolahan Citra Digital')
    dosen_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Session status
    is_active = db.Column(db.Boolean, default=True)
    
    # Waktu
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    ended_at = db.Column(db.DateTime, nullable=True)
    
    # Metadata
    notes = db.Column(db.Text, nullable=True)
    
    # Relationship
    attendances = db.relationship('Attendance', backref='session', lazy=True)
    dosen = db.relationship('User', foreign_keys=[dosen_id])
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'mata_kuliah': self.mata_kuliah,
            'dosen': {
                'id': self.dosen.id,
                'nama': self.dosen.nama
            },
            'is_active': self.is_active,
            'started_at': self.started_at.isoformat(),
            'ended_at': self.ended_at.isoformat() if self.ended_at else None,
            'duration_minutes': self.get_duration_minutes(),
            'total_attendances': len(self.attendances),
            'notes': self.notes
        }
    
    def get_duration_minutes(self):
        """Get session duration in minutes"""
        if self.ended_at:
            delta = self.ended_at - self.started_at
        else:
            delta = datetime.utcnow() - self.started_at
        return round(delta.total_seconds() / 60, 2)
    
    def close_session(self):
        """Close session"""
        self.is_active = False
        self.ended_at = datetime.utcnow()
        db.session.commit()
    
    def __repr__(self):
        status = 'Active' if self.is_active else 'Closed'
        return f'<Session {self.id} - {status}>'
