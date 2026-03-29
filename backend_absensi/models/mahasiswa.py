"""
models/mahasiswa.py
Model Mahasiswa - Data mahasiswa yang terdaftar
"""

from . import db
from datetime import datetime

class Mahasiswa(db.Model):
    """
    Model Mahasiswa
    Menyimpan data mahasiswa dan status dataset
    """
    __tablename__ = 'mahasiswa'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    nim = db.Column(db.String(20), unique=True, nullable=False)
    nama = db.Column(db.String(200), nullable=False)
    
    # Dataset status
    dataset_count = db.Column(db.Integer, default=0)  # Jumlah foto yang sudah diupload
    is_trained = db.Column(db.Boolean, default=False)  # Sudah di-training atau belum
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    attendances = db.relationship('Attendance', backref='mahasiswa', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'nim': self.nim,
            'nama': self.nama,
            'dataset_count': self.dataset_count,
            'is_trained': self.is_trained,
            'dataset_ready': self.dataset_count >= 30,  # Minimum 30 images
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
    
    def __repr__(self):
        return f'<Mahasiswa {self.nim} - {self.nama}>'
