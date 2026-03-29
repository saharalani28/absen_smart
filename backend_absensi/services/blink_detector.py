"""
services/blink_detector.py
Service untuk Blink Detection menggunakan Eye Aspect Ratio (EAR)
Anti-Spoofing Layer 1
"""

import cv2
import numpy as np
from config import EAR_THRESHOLD

class BlinkDetectorService:
    """
    Service untuk deteksi kedipan mata (liveness detection)
    """
    
    def __init__(self):
        """Initialize blink detector"""
        self.ear_threshold = EAR_THRESHOLD
        print("✓ Blink Detector Service initialized")
    
    def calculate_ear_simple(self, eye_roi):
        """
        Hitung Eye Aspect Ratio versi sederhana
        Menggunakan height/width ratio
        
        Args:
            eye_roi: Region mata (grayscale)
            
        Returns:
            float: EAR value
        """
        if eye_roi is None or eye_roi.size == 0:
            return 0.3  # Default untuk mata terbuka
        
        h, w = eye_roi.shape
        
        # Simple ratio: height / width
        ear = h / (w + 1e-6)  # Epsilon untuk avoid division by zero
        
        return ear
    
    def detect_blink_from_eyes(self, eyes, face_roi):
        """
        Deteksi kedipan dari koordinat mata
        
        Args:
            eyes: List of (x, y, w, h) untuk mata
            face_roi: Grayscale ROI wajah
            
        Returns:
            dict: {
                'blink_detected': bool,
                'ear_avg': float,
                'eye_count': int
            }
        """
        try:
            if len(eyes) < 2:
                return {
                    'blink_detected': False,
                    'ear_avg': 0.0,
                    'eye_count': len(eyes),
                    'message': 'Need at least 2 eyes detected'
                }
            
            # Hitung EAR untuk kedua mata
            eye_ears = []
            for (ex, ey, ew, eh) in eyes[:2]:  # Ambil 2 mata pertama
                eye_roi = face_roi[ey:ey+eh, ex:ex+ew]
                ear = self.calculate_ear_simple(eye_roi)
                eye_ears.append(ear)
            
            # Average EAR
            ear_avg = np.mean(eye_ears)
            
            # Deteksi kedipan
            # Jika EAR < threshold, kemungkinan mata tertutup (kedip)
            blink_detected = ear_avg < self.ear_threshold
            
            return {
                'blink_detected': blink_detected,
                'ear_avg': float(ear_avg),
                'eye_count': len(eyes),
                'message': 'Blink detected' if blink_detected else 'Eyes open'
            }
            
        except Exception as e:
            print(f"Error in blink detection: {e}")
            return {
                'blink_detected': False,
                'ear_avg': 0.0,
                'eye_count': 0,
                'error': str(e)
            }
    
    def verify_liveness_simple(self, eyes, face_roi):
        """
        Verifikasi liveness dengan deteksi sederhana
        Untuk single frame verification
        
        Args:
            eyes: List of detected eyes
            face_roi: Face region
            
        Returns:
            dict: {
                'verified': bool,
                'confidence': float,
                'reason': str
            }
        """
        try:
            # Minimal harus ada 2 mata
            if len(eyes) < 2:
                return {
                    'verified': False,
                    'confidence': 0.0,
                    'reason': f'Only {len(eyes)} eye(s) detected, need 2'
                }
            
            # Hitung EAR
            blink_result = self.detect_blink_from_eyes(eyes, face_roi)
            ear_avg = blink_result['ear_avg']
            
            # Verifikasi:
            # - Jika EAR dalam range normal (0.2 - 0.35), kemungkinan wajah asli
            # - Terlalu tinggi atau terlalu rendah bisa jadi foto/masalah
            
            if 0.15 < ear_avg < 0.4:
                # Range normal untuk mata manusia
                confidence = min(100, (ear_avg / 0.3) * 80)
                return {
                    'verified': True,
                    'confidence': confidence,
                    'ear_avg': ear_avg,
                    'reason': 'Eyes in normal range'
                }
            else:
                return {
                    'verified': False,
                    'confidence': 20.0,
                    'ear_avg': ear_avg,
                    'reason': f'EAR {ear_avg:.3f} outside normal range'
                }
                
        except Exception as e:
            return {
                'verified': False,
                'confidence': 0.0,
                'error': str(e)
            }


# Singleton instance
_blink_detector = None

def get_blink_detector():
    """Get singleton instance of BlinkDetectorService"""
    global _blink_detector
    if _blink_detector is None:
        _blink_detector = BlinkDetectorService()
    return _blink_detector
