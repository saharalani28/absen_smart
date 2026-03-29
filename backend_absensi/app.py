"""
app.py
Main Flask Application untuk Backend Absensi Smart
"""

from flask import Flask, jsonify
from flask_cors import CORS
from models import db, User, Mahasiswa
from config import Config, create_directories, DEFAULT_DOSEN
import os

# Import routes
from routes.auth import auth_bp
from routes.face_verification import face_bp
from routes.dataset import dataset_bp
from routes.training import training_bp
from routes.attendance import attendance_bp

def create_app():
    """Create and configure Flask app"""
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(Config)
    
    # Initialize extensions
    db.init_app(app)
    
    # Enable CORS
    CORS(app, resources={
        r"/api/*": {
            "origins": Config.CORS_ORIGINS,
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"]
        }
    })
    
    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(face_bp)
    app.register_blueprint(dataset_bp)
    app.register_blueprint(training_bp)
    app.register_blueprint(attendance_bp)
    
    # Root route
    @app.route('/')
    def index():
        return jsonify({
            'message': 'Absen Smart API - Backend',
            'version': '1.0.0',
            'status': 'running',
            'endpoints': {
                'auth': '/api/auth/*',
                'face': '/api/face/*',
                'dataset': '/api/dataset/*',
                'training': '/api/training/*',
                'attendance': '/api/attendance/*'
            }
        })
    
    # Health check
    @app.route('/health')
    def health():
        return jsonify({
            'status': 'healthy',
            'database': 'connected' if db.engine else 'disconnected'
        })
    
    # Initialize database
    with app.app_context():
        print("\n" + "=" * 70)
        print("INITIALIZING ABSEN SMART BACKEND")
        print("=" * 70)
        
        # Create directories
        create_directories()
        
        # Create database tables
        print("\nCreating database tables...")
        db.create_all()
        print("✓ Database tables created")
        
        # Check if default dosen exists
        dosen = User.query.filter_by(username=DEFAULT_DOSEN['username']).first()
        if not dosen:
            print("\nCreating default dosen account...")
            dosen = User(
                username=DEFAULT_DOSEN['username'],
                nama=DEFAULT_DOSEN['nama'],
                role=DEFAULT_DOSEN['role']
            )
            dosen.set_password(DEFAULT_DOSEN['password'])
            db.session.add(dosen)
            db.session.commit()
            print(f"✓ Default dosen created:")
            print(f"  Username: {DEFAULT_DOSEN['username']}")
            print(f"  Password: {DEFAULT_DOSEN['password']}")
        
        # Check mahasiswa count
        mahasiswa_count = Mahasiswa.query.count()
        print(f"\n✓ Total mahasiswa: {mahasiswa_count}")
        
        # Copy Haar Cascade files if not exists
        print("\nChecking Haar Cascade files...")
        from config import FACE_CASCADE_PATH, EYE_CASCADE_PATH, HAARCASCADE_DIR
        import cv2
        import shutil
        
        opencv_data = cv2.data.haarcascades
        face_cascade_src = os.path.join(opencv_data, 'haarcascade_frontalface_default.xml')
        eye_cascade_src = os.path.join(opencv_data, 'haarcascade_eye.xml')
        
        if not os.path.exists(FACE_CASCADE_PATH):
            shutil.copy(face_cascade_src, FACE_CASCADE_PATH)
            print("✓ Face cascade copied")
        
        if not os.path.exists(EYE_CASCADE_PATH):
            shutil.copy(eye_cascade_src, EYE_CASCADE_PATH)
            print("✓ Eye cascade copied")
        
        print("\n" + "=" * 70)
        print("BACKEND READY!")
        print("=" * 70)
        print("\n📌 API Endpoints:")
        print("  • POST   /api/auth/login")
        print("  • POST   /api/auth/register-mahasiswa")
        print("  • POST   /api/face/verify")
        print("  • GET    /api/face/check-model")
        print("  • GET    /api/dataset/list")
        print("  • POST   /api/dataset/add-student")
        print("  • POST   /api/dataset/upload-image")
        print("  • POST   /api/training/start")
        print("  • GET    /api/training/status")
        print("  • GET    /api/attendance/today")
        print("  • GET    /api/attendance/export")
        print("  • GET    /api/attendance/dashboard-stats")
        print("  • POST   /api/attendance/session/start")
        print("  • POST   /api/attendance/session/close")
        print("\n📘 Documentation:")
        print("  • GET    / (API info)")
        print("  • GET    /health (health check)")
        print("\n🔐 Default Login (Dosen):")
        print(f"  Username: {DEFAULT_DOSEN['username']}")
        print(f"  Password: {DEFAULT_DOSEN['password']}")
        print("\n" + "=" * 70 + "\n")
    
    return app


if __name__ == '__main__':
    app = create_app()
    
    # Run Flask app
    print("🚀 Starting Flask server...")
    print("📍 Server will run at: http://localhost:5000")
    print("💡 Frontend (React) should connect to: http://localhost:5000/api")
    print("\n⌨️  Press CTRL+C to stop the server\n")
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        threaded=True
    )
