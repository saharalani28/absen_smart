"""
services/face_recognizer.py
Service untuk Face Recognition menggunakan LBPH
"""

import cv2
import numpy as np
import os
from config import *

class FaceRecognizerService:
    """
    Service untuk Face Recognition dengan LBPH
    """
    
    def __init__(self):
        """Initialize LBPH Face Recognizer"""
        self.recognizer = cv2.face.LBPHFaceRecognizer_create(
            radius=LBPH_RADIUS,
            neighbors=LBPH_NEIGHBORS,
            grid_x=LBPH_GRID_X,
            grid_y=LBPH_GRID_Y
        )
        
        self.is_trained = False
        self.trained_students = []
        
        # Load model if exists
        if os.path.exists(TRAINER_PATH):
            try:
                self.recognizer.read(TRAINER_PATH)
                self.is_trained = True
                print("✓ LBPH model loaded from file")
            except Exception as e:
                print(f"⚠ Could not load existing model: {e}")
        
        print("✓ Face Recognizer Service initialized")
    
    def train(self, dataset_path=DATASET_DIR):
        """
        Training LBPH model dari dataset
        
        Args:
            dataset_path: Path ke folder dataset
            
        Returns:
            dict: {
                'success': bool,
                'total_images': int,
                'students': list,
                'message': str
            }
        """
        try:
            faces = []
            labels = []
            student_data = []
            
            print("Loading dataset for training...")
            
            # Loop semua folder mahasiswa
            for folder_name in os.listdir(dataset_path):
                folder_path = os.path.join(dataset_path, folder_name)
                
                if not os.path.isdir(folder_path):
                    continue
                
                # Extract student ID dari folder name (format: user_1, mahasiswa_1, etc)
                try:
                    if '_' in folder_name:
                        student_id = int(folder_name.split('_')[-1])
                    else:
                        student_id = int(folder_name)
                except:
                    print(f"⚠ Skipping folder: {folder_name}")
                    continue
                
                # Load semua gambar dalam folder
                image_count = 0
                for image_name in os.listdir(folder_path):
                    if not image_name.lower().endswith(('.jpg', '.jpeg', '.png')):
                        continue
                    
                    image_path = os.path.join(folder_path, image_name)
                    
                    # Read image sebagai grayscale
                    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
                    
                    if img is None:
                        continue
                    
                    faces.append(img)
                    labels.append(student_id)
                    image_count += 1
                
                if image_count > 0:
                    student_data.append({
                        'id': student_id,
                        'folder': folder_name,
                        'images': image_count
                    })
                    print(f"  Loaded student ID {student_id}: {image_count} images")
            
            if len(faces) == 0:
                return {
                    'success': False,
                    'message': 'No training data found',
                    'total_images': 0,
                    'students': []
                }
            
            # Train model
            print(f"Training with {len(faces)} images from {len(student_data)} students...")
            self.recognizer.train(faces, np.array(labels))
            
            # Save model
            os.makedirs(MODEL_DIR, exist_ok=True)
            self.recognizer.save(TRAINER_PATH)
            
            self.is_trained = True
            self.trained_students = student_data
            
            print(f"✓ Training completed! Model saved to {TRAINER_PATH}")
            
            return {
                'success': True,
                'total_images': len(faces),
                'students': student_data,
                'model_path': TRAINER_PATH,
                'message': f'Successfully trained with {len(faces)} images'
            }
            
        except Exception as e:
            print(f"✗ Error during training: {e}")
            import traceback
            traceback.print_exc()
            return {
                'success': False,
                'message': f'Training failed: {str(e)}',
                'error': str(e)
            }
    
    def predict(self, face_roi):
        """
        Prediksi identitas dari face ROI
        
        Args:
            face_roi: Face region (grayscale, 200x200)
            
        Returns:
            dict: {
                'recognized': bool,
                'student_id': int,
                'confidence': float,
                'distance': float
            }
        """
        try:
            if not self.is_trained:
                return {
                    'recognized': False,
                    'message': 'Model not trained yet',
                    'student_id': None,
                    'confidence': 0.0
                }
            
            # Ensure grayscale
            if len(face_roi.shape) == 3:
                face_roi = cv2.cvtColor(face_roi, cv2.COLOR_BGR2GRAY)
            
            # Resize untuk consistency
            face_resized = cv2.resize(face_roi, (200, 200))
            
            # Predict
            student_id, distance = self.recognizer.predict(face_resized)
            
            # Convert distance to confidence
            # Distance 0 = perfect match (100% confidence)
            # Distance 100+ = no match (0% confidence)
            confidence = max(0, 100 - distance)
            
            # Check threshold
            recognized = distance < CONFIDENCE_THRESHOLD
            
            return {
                'recognized': recognized,
                'student_id': int(student_id) if recognized else None,
                'confidence': float(confidence),
                'distance': float(distance),
                'threshold': CONFIDENCE_THRESHOLD
            }
            
        except Exception as e:
            print(f"Error in prediction: {e}")
            return {
                'recognized': False,
                'error': str(e),
                'student_id': None,
                'confidence': 0.0
            }
    
    def get_training_status(self):
        """
        Get status training model
        
        Returns:
            dict: Training status information
        """
        return {
            'is_trained': self.is_trained,
            'model_exists': os.path.exists(TRAINER_PATH),
            'model_path': TRAINER_PATH,
            'students': self.trained_students
        }


# Singleton instance
_face_recognizer = None

def get_face_recognizer():
    """Get singleton instance of FaceRecognizerService"""
    global _face_recognizer
    if _face_recognizer is None:
        _face_recognizer = FaceRecognizerService()
    return _face_recognizer
