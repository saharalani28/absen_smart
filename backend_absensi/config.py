"""
config.py
Konfigurasi Backend Flask untuk Sistem Absensi Anti-Spoofing
"""

import os
from datetime import timedelta

# Base Directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ==================== DATABASE CONFIG ====================
SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(BASE_DIR, 'database.db')
SQLALCHEMY_TRACK_MODIFICATIONS = False

# ==================== JWT CONFIG ====================
SECRET_KEY = 'absen-smart-unimed-2026-secret-key-change-in-production'
JWT_SECRET_KEY = SECRET_KEY
JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)

# ==================== PATH CONFIGURATION ====================
DATASET_DIR = os.path.join(BASE_DIR, 'datasets')
MODEL_DIR = os.path.join(BASE_DIR, 'trained_models')
HAARCASCADE_DIR = os.path.join(BASE_DIR, 'haarcascades')
EXPORT_DIR = os.path.join(BASE_DIR, 'exports')

# Haar Cascade files
FACE_CASCADE_PATH = os.path.join(HAARCASCADE_DIR, 'haarcascade_frontalface_default.xml')
EYE_CASCADE_PATH = os.path.join(HAARCASCADE_DIR, 'haarcascade_eye.xml')

# Trained model path
TRAINER_PATH = os.path.join(MODEL_DIR, 'trainer.yml')

# ==================== FACE RECOGNITION CONFIG ====================
# Haar Cascade parameters
SCALE_FACTOR = 1.3
MIN_NEIGHBORS = 5
MIN_FACE_SIZE = (30, 30)

# LBPH parameters
LBPH_RADIUS = 1
LBPH_NEIGHBORS = 8
LBPH_GRID_X = 8
LBPH_GRID_Y = 8
CONFIDENCE_THRESHOLD = 50  # < 50 = recognized

# ==================== ANTI-SPOOFING CONFIG ====================
# Blink Detection (Eye Aspect Ratio)
EAR_THRESHOLD = 0.25
MIN_BLINKS_REQUIRED = 2
BLINK_DETECTION_TIMEOUT = 10  # seconds

# Texture Analysis (LBP Variance)
LBP_VARIANCE_THRESHOLD = 10.0
# < 10 = foto/layar (spoofing)
# > 10 = wajah asli

# ==================== DATASET CONFIG ====================
REQUIRED_IMAGES_PER_STUDENT = 30  # Minimum images for training
MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5MB per image

# ==================== SESSION CONFIG ====================
ATTENDANCE_SESSION_DURATION = 3600  # 1 hour in seconds

# ==================== CORS CONFIG ====================
CORS_ORIGINS = [
    "http://localhost:5173",  # Vite dev server
    "http://localhost:3000",  # Alternatif
    "http://127.0.0.1:5173",
]

# ==================== UPLOAD CONFIG ====================
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max request size
ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg'}

# ==================== DEFAULT USERS ====================
# Default admin/dosen account
DEFAULT_DOSEN = {
    'username': 'dosen',
    'password': 'dosen123',  # Will be hashed
    'nama': 'Dr. Hermawan Syahputra, M.Si',
    'role': 'dosen'
}

# ==================== HELPER FUNCTIONS ====================
def create_directories():
    """Membuat semua direktori yang dibutuhkan"""
    directories = [
        DATASET_DIR,
        MODEL_DIR,
        HAARCASCADE_DIR,
        EXPORT_DIR
    ]
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    print("✓ Direktori backend berhasil dibuat/diverifikasi")

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_IMAGE_EXTENSIONS

# ==================== APP CONFIG ====================
class Config:
    """Flask app configuration"""
    SECRET_KEY = SECRET_KEY
    SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI
    SQLALCHEMY_TRACK_MODIFICATIONS = SQLALCHEMY_TRACK_MODIFICATIONS
    MAX_CONTENT_LENGTH = MAX_CONTENT_LENGTH
    
    # JWT Config
    JWT_SECRET_KEY = JWT_SECRET_KEY
    JWT_ACCESS_TOKEN_EXPIRES = JWT_ACCESS_TOKEN_EXPIRES
    
    # CORS
    CORS_ORIGINS = CORS_ORIGINS

if __name__ == "__main__":
    print("=" * 60)
    print("KONFIGURASI BACKEND ABSENSI SMART")
    print("=" * 60)
    print(f"Base Directory: {BASE_DIR}")
    print(f"Database: {SQLALCHEMY_DATABASE_URI}")
    print(f"Dataset Directory: {DATASET_DIR}")
    print(f"Model Directory: {MODEL_DIR}")
    print("\nMembuat direktori...")
    create_directories()
    print("\n✓ Konfigurasi siap!")
