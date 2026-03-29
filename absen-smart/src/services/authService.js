// src/services/authService.js
import api from './api';

export const login = async (username, password) => {
  try {
    const response = await api.post('/auth/login', {
      username,
      password
    });
    
    // Save token
    localStorage.setItem('token', response.data.token);
    localStorage.setItem('user', JSON.stringify(response.data.user));
    
    return response.data;
  } catch (error) {
    throw error.response?.data || { error: 'Login failed' };
  }
};

export const logout = () => {
  localStorage.removeItem('token');
  localStorage.removeItem('user');
};

export const getCurrentUser = () => {
  const userStr = localStorage.getItem('user');
  return userStr ? JSON.parse(userStr) : null;
};

import { login } from '../services/authService';

const handleLogin = async (e) => {
  e.preventDefault();
  
  try {
    const result = await login(username, password);
    console.log('Login success:', result);
    
    // Redirect based on role
    if (result.user.role === 'dosen') {
      navigate('/dashboard-dosen');
    } else {
      navigate('/pemindai-wajah');
    }
  } catch (error) {
    alert(error.error || 'Login failed');
  }
};

import { useRef, useState } from 'react';
import Webcam from 'react-webcam';
import { verifyFace } from '../services/faceService';

function PemindaiWajah() {
  const webcamRef = useRef(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleCapture = async () => {
    const imageSrc = webcamRef.current.getScreenshot();
    
    if (!imageSrc) {
      alert('Failed to capture image');
      return;
    }
    
    setLoading(true);
    
    try {
      const result = await verifyFace(imageSrc);
      
      if (result.verified) {
        setResult(result);
        alert(`Absensi berhasil! Selamat datang, ${result.student.nama}`);
      } else {
        alert(result.error || 'Verification failed');
      }
    } catch (error) {
      alert(error.error || 'Error during verification');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <Webcam
        ref={webcamRef}
        audio={false}
        screenshotFormat="image/jpeg"
        width={640}
        height={480}
      />
      
      <button onClick={handleCapture} disabled={loading}>
        {loading ? 'Memproses...' : 'Mulai Presensi'}
      </button>
      
      {result && result.verified && (
        <div>
          <h3>Berhasil Hadir!</h3>
          <p>Nama: {result.student.nama}</p>
          <p>NIM: {result.student.nim}</p>
          <p>Confidence: {result.student.confidence}%</p>
          <p>Waktu: {result.student.timestamp}</p>
        </div>
      )}
    </div>
  );
}