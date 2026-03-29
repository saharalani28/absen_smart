// src/services/trainingService.js
import api from './api';

export const startTraining = async () => {
  const response = await api.post('/training/start');
  return response.data;
};

export const getTrainingStatus = async () => {
  const response = await api.get('/training/status');
  return response.data;
};

import { startTraining, getTrainingStatus } from '../services/trainingService';

const handleTrain = async () => {
  try {
    setTraining(true);
    const result = await startTraining();
    
    if (result.success) {
      alert(`Training berhasil! Total: ${result.result.total_images} gambar`);
    }
  } catch (error) {
    alert('Training gagal: ' + error.error);
  } finally {
    setTraining(false);
  }
};