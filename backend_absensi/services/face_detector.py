"""
services/face_detector.py
Service untuk deteksi wajah menggunakan Haar Cascade
"""

import cv2
import numpy as np
import base64
from config import *

class FaceDetectorService:
    """
    Service untuk Face Detection dengan Haar Cascade
    """
    
    def __init__(self):
        """Initialize Haar Cascade classifiers"""
        try:
            self.face_cascade = cv2.CascadeClassifier(FACE_CASCADE_PATH)
            self.eye_cascade = cv2.CascadeClassifier(EYE_CASCADE_PATH)
            
            if self.face_cascade.empty() or self.eye_cascade.empty():
                raise Exception("Failed to load Haar Cascade files")
            
            print("✓ Face Detector Service initialized")
            
        except Exception as e:
            print(f"✗ Error initializing Face Detector: {e}")
            raise
    
    def base64_to_image(self, base64_string):
        """
        Convert base64 string to OpenCV image
        
        Args:
            base64_string: Base64 encoded image string
            
        Returns:
            numpy.ndarray: OpenCV image (BGR)
        """
        try:
            # Remove header if present (data:image/png;base64,)
            if ',' in base64_string:
                base64_string = base64_string.split(',')[1]
            
            # Decode base64
            img_data = base64.b64decode(base64_string)
            
            # Convert to numpy array
            nparr = np.frombuffer(img_data, np.uint8)
            
            # Decode image
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            return img
            
        except Exception as e:
            print(f"Error decoding base64 image: {e}")
            return None
    
    def detect_face(self, image):
        """
        Deteksi wajah dalam image
        
        Args:
            image: OpenCV image (BGR) atau base64 string
            
        Returns:
            dict: {
                'success': bool,
                'faces': list of (x, y, w, h),
                'gray': grayscale image,
                'face_count': int
            }
        """
        try:
            # Convert base64 to image if needed
            if isinstance(image, str):
                image = self.base64_to_image(image)
                if image is None:
                    return {
                        'success': False,
                        'error': 'Failed to decode image',
                        'faces': [],
                        'face_count': 0
                    }
            
            # Convert to grayscale
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces = self.face_cascade.detectMultiScale(
                gray,
                scaleFactor=SCALE_FACTOR,
                minNeighbors=MIN_NEIGHBORS,
                minSize=MIN_FACE_SIZE
            )
            
            return {
                'success': True,
                'faces': faces.tolist() if len(faces) > 0 else [],
                'gray': gray,
                'face_count': len(faces)
            }
            
        except Exception as e:
            print(f"Error in face detection: {e}")
            return {
                'success': False,
                'error': str(e),
                'faces': [],
                'face_count': 0
            }
    
    def detect_eyes(self, face_roi):
        """
        Deteksi mata dalam region wajah
        
        Args:
            face_roi: Cropped face region (grayscale)
            
        Returns:
            list: List of (x, y, w, h) for detected eyes
        """
        try:
            eyes = self.eye_cascade.detectMultiScale(
                face_roi,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(20, 20)
            )
            
            return eyes.tolist() if len(eyes) > 0 else []
            
        except Exception as e:
            print(f"Error in eye detection: {e}")
            return []
    
    def get_face_roi(self, gray, face_coords):
        """
        Get face region of interest
        
        Args:
            gray: Grayscale image
            face_coords: (x, y, w, h) tuple
            
        Returns:
            numpy.ndarray: Cropped face region
        """
        x, y, w, h = face_coords
        return gray[y:y+h, x:x+w]
    
    def process_for_recognition(self, image):
        """
        Process image untuk face recognition
        Detect face, extract ROI, resize
        
        Args:
            image: OpenCV image atau base64 string
            
        Returns:
            dict: {
                'success': bool,
                'face_roi': resized face ROI (200x200),
                'eyes': list of eye coordinates,
                'face_coords': (x, y, w, h)
            }
        """
        try:
            # Detect face
            result = self.detect_face(image)
            
            if not result['success'] or result['face_count'] == 0:
                return {
                    'success': False,
                    'error': 'No face detected',
                    'face_roi': None
                }
            
            # Get first face
            face_coords = result['faces'][0]
            gray = result['gray']
            
            # Get face ROI
            face_roi = self.get_face_roi(gray, face_coords)
            
            # Detect eyes
            eyes = self.detect_eyes(face_roi)
            
            # Resize untuk consistency
            face_resized = cv2.resize(face_roi, (200, 200))
            
            return {
                'success': True,
                'face_roi': face_resized,
                'face_roi_original': face_roi,
                'eyes': eyes,
                'face_coords': face_coords,
                'eye_count': len(eyes)
            }
            
        except Exception as e:
            print(f"Error processing for recognition: {e}")
            return {
                'success': False,
                'error': str(e),
                'face_roi': None
            }


# Singleton instance
_face_detector = None

def get_face_detector():
    """Get singleton instance of FaceDetectorService"""
    global _face_detector
    if _face_detector is None:
        _face_detector = FaceDetectorService()
    return _face_detector
