"""
models/user.py
Model User untuk authentication (Mahasiswa & Dosen)
"""

from . import db
from datetime import datetime
import bcrypt

class User(db.Model):
    """
    User model untuk login system
    Role: 'mahasiswa' atau 'dosen'
    """
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)  # NIM untuk mahasiswa
    password_hash = db.Column(db.String(255), nullable=False)
    nama = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'mahasiswa' atau 'dosen'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship
    mahasiswa = db.relationship('Mahasiswa', backref='user', uselist=False, cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash password menggunakan bcrypt"""
        self.password_hash = bcrypt.hashpw(
            password.encode('utf-8'), 
            bcrypt.gensalt()
        ).decode('utf-8')
    
    def check_password(self, password):
        """Verify password"""
        return bcrypt.checkpw(
            password.encode('utf-8'), 
            self.password_hash.encode('utf-8')
        )
    
    def to_dict(self):
        """Convert to dictionary"""
        data = {
            'id': self.id,
            'username': self.username,
            'nama': self.nama,
            'role': self.role,
            'created_at': self.created_at.isoformat()
        }
        
        # Tambahkan data mahasiswa jika role = mahasiswa
        if self.role == 'mahasiswa' and self.mahasiswa:
            data['mahasiswa'] = self.mahasiswa.to_dict()
        
        return data
    
    def __repr__(self):
        return f'<User {self.username} ({self.role})>'
