"""
models package
Database models untuk sistem absensi
"""

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# Import models agar bisa diakses dari package
from .user import User
from .mahasiswa import Mahasiswa
from .attendance import Attendance
from .session import AttendanceSession

__all__ = ['db', 'User', 'Mahasiswa', 'Attendance', 'AttendanceSession']
