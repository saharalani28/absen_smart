"""
models/attendance.py
Model Attendance - Data kehadiran mahasiswa
"""

from . import db
from datetime import datetime

class Attendance(db.Model):
    """
    Model Attendance
    Menyimpan record kehadiran mahasiswa
    """
    __tablename__ = 'attendance'
    
    id = db.Column(db.Integer, primary_key=True)
    mahasiswa_id = db.Column(db.Integer, db.ForeignKey('mahasiswa.id'), nullable=False)
    session_id = db.Column(db.Integer, db.ForeignKey('attendance_sessions.id'), nullable=True)
    
    # Waktu absensi
    waktu_scan = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    tanggal = db.Column(db.Date, default=datetime.utcnow().date, nullable=False)
    
    # Face recognition details
    confidence = db.Column(db.Float, nullable=False)  # LBPH confidence score
    metode = db.Column(db.String(50), default='Face Recognition')
    
    # Anti-spoofing verification
    blink_verified = db.Column(db.Boolean, default=False)
    texture_verified = db.Column(db.Boolean, default=False)
    lbp_variance = db.Column(db.Float, nullable=True)
    
    # Status
    status = db.Column(db.String(20), default='Hadir')  # Hadir, Izin, Sakit, Alpha
    
    # Metadata
    ip_address = db.Column(db.String(50), nullable=True)
    user_agent = db.Column(db.String(255), nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'mahasiswa': {
                'id': self.mahasiswa.id,
                'nim': self.mahasiswa.nim,
                'nama': self.mahasiswa.nama
            },
            'waktu_scan': self.waktu_scan.strftime('%H:%M:%S'),
            'tanggal': self.tanggal.isoformat(),
            'confidence': round(self.confidence, 2),
            'metode': self.metode,
            'anti_spoofing': {
                'blink_verified': self.blink_verified,
                'texture_verified': self.texture_verified,
                'lbp_variance': round(self.lbp_variance, 2) if self.lbp_variance else None
            },
            'status': self.status,
            'created_at': self.created_at.isoformat()
        }
    
    def to_excel_dict(self):
        """Format untuk export Excel"""
        return {
            'Waktu Scan': self.waktu_scan.strftime('%H:%M:%S'),
            'NIM': self.mahasiswa.nim,
            'Nama Mahasiswa': self.mahasiswa.nama,
            'Metode': self.metode,
            'Status': self.status,
            'Confidence': f"{self.confidence:.2f}%",
            'Blink Verified': 'Ya' if self.blink_verified else 'Tidak',
            'Texture Verified': 'Ya' if self.texture_verified else 'Tidak'
        }
    
    def __repr__(self):
        return f'<Attendance {self.mahasiswa.nama} - {self.tanggal}>'
