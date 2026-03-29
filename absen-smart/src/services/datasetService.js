// src/services/datasetService.js
import api from './api';

export const getStudentList = async () => {
  const response = await api.get('/dataset/list');
  return response.data;
};

export const addStudent = async (nim, nama) => {
  const response = await api.post('/dataset/add-student', {
    nim,
    nama
  });
  return response.data;
};

export const uploadImage = async (studentId, imageBase64) => {
  const response = await api.post('/dataset/upload-image', {
    student_id: studentId,
    image: imageBase64
  });
  return response.data;
};

import { uploadImage } from '../services/datasetService';

const captureAndUpload = async (studentId) => {
  const images = [];
  
  for (let i = 0; i < 30; i++) {
    // Capture image
    const imageSrc = webcamRef.current.getScreenshot();
    
    // Upload
    try {
      await uploadImage(studentId, imageSrc);
      console.log(`Uploaded ${i + 1}/30`);
      
      // Delay sedikit
      await new Promise(resolve => setTimeout(resolve, 200));
    } catch (error) {
      console.error('Upload failed:', error);
    }
  }
  
  alert('30 gambar berhasil diupload!');
};