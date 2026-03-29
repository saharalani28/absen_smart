"""
services/texture_analyzer.py
Service untuk Texture Analysis menggunakan LBP Variance
Anti-Spoofing Layer 2
"""

import cv2
import numpy as np
from config import LBP_VARIANCE_THRESHOLD

class TextureAnalyzerService:
    """
    Service untuk analisis tekstur wajah (detect foto vs wajah asli)
    """
    
    def __init__(self):
        """Initialize texture analyzer"""
        self.variance_threshold = LBP_VARIANCE_THRESHOLD
        print("✓ Texture Analyzer Service initialized")
    
    def calculate_lbp(self, image, radius=1, n_points=8):
        """
        Hitung Local Binary Pattern
        
        Args:
            image: Grayscale image
            radius: Radius sampling
            n_points: Jumlah sampling points
            
        Returns:
            numpy.ndarray: LBP image
        """
        h, w = image.shape
        lbp_image = np.zeros((h, w), dtype=np.uint8)
        
        for i in range(radius, h - radius):
            for j in range(radius, w - radius):
                center = image[i, j]
                
                # Sample 8 neighbors in circle
                neighbors = []
                for k in range(n_points):
                    angle = 2 * np.pi * k / n_points
                    x = j + radius * np.cos(angle)
                    y = i - radius * np.sin(angle)
                    
                    # Bilinear interpolation
                    x1, y1 = int(x), int(y)
                    x2, y2 = min(x1 + 1, w - 1), min(y1 + 1, h - 1)
                    
                    fx, fy = x - x1, y - y1
                    
                    value = (1 - fx) * (1 - fy) * image[y1, x1] + \
                            fx * (1 - fy) * image[y1, x2] + \
                            (1 - fx) * fy * image[y2, x1] + \
                            fx * fy * image[y2, x2]
                    
                    neighbors.append(1 if value >= center else 0)
                
                # Convert binary to decimal
                lbp_value = sum([neighbors[k] * (2 ** k) for k in range(n_points)])
                lbp_image[i, j] = lbp_value
        
        return lbp_image
    
    def calculate_lbp_variance(self, face_roi):
        """
        Hitung variance dari LBP image
        
        Args:
            face_roi: Face region (grayscale)
            
        Returns:
            float: Variance value
        """
        try:
            if face_roi is None or face_roi.size == 0:
                return 0.0
            
            # Resize untuk konsistensi
            face_resized = cv2.resize(face_roi, (100, 100))
            
            # Hitung LBP
            lbp_image = self.calculate_lbp(face_resized)
            
            # Hitung variance
            variance = np.var(lbp_image)
            
            return float(variance)
            
        except Exception as e:
            print(f"Error calculating LBP variance: {e}")
            return 0.0
    
    def analyze_texture(self, face_roi):
        """
        Analisis tekstur wajah untuk deteksi spoofing
        
        Args:
            face_roi: Face region (grayscale atau BGR)
            
        Returns:
            dict: {
                'is_real': bool,
                'variance': float,
                'confidence': float,
                'reason': str
            }
        """
        try:
            # Convert to grayscale if needed
            if len(face_roi.shape) == 3:
                face_gray = cv2.cvtColor(face_roi, cv2.COLOR_BGR2GRAY)
            else:
                face_gray = face_roi
            
            # Calculate variance
            variance = self.calculate_lbp_variance(face_gray)
            
            # Determine if real face
            is_real = variance > self.variance_threshold
            
            # Calculate confidence
            if is_real:
                # Confidence meningkat dengan variance
                confidence = min(100, (variance / self.variance_threshold) * 50)
                reason = f'Variance {variance:.2f} > threshold {self.variance_threshold}'
            else:
                # Confidence bahwa ini spoofing
                confidence = min(100, ((self.variance_threshold - variance) / self.variance_threshold) * 50)
                reason = f'Variance {variance:.2f} < threshold {self.variance_threshold} (likely photo/screen)'
            
            return {
                'is_real': is_real,
                'variance': variance,
                'confidence': confidence,
                'threshold': self.variance_threshold,
                'reason': reason
            }
            
        except Exception as e:
            print(f"Error in texture analysis: {e}")
            return {
                'is_real': False,
                'variance': 0.0,
                'confidence': 0.0,
                'error': str(e)
            }
    
    def verify_anti_spoofing(self, face_roi):
        """
        Wrapper untuk anti-spoofing verification
        
        Args:
            face_roi: Face region
            
        Returns:
            dict: Verification result
        """
        result = self.analyze_texture(face_roi)
        
        return {
            'verified': result['is_real'],
            'variance': result['variance'],
            'confidence': result['confidence'],
            'method': 'LBP Variance',
            'details': result
        }


# Singleton instance
_texture_analyzer = None

def get_texture_analyzer():
    """Get singleton instance of TextureAnalyzerService"""
    global _texture_analyzer
    if _texture_analyzer is None:
        _texture_analyzer = TextureAnalyzerService()
    return _texture_analyzer
