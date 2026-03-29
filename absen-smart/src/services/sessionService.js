// src/services/sessionService.js
import api from './api';

export const startSession = async (mataKuliah) => {
  const response = await api.post('/attendance/session/start', {
    mata_kuliah: mataKuliah
  });
  return response.data;
};

export const closeSession = async () => {
  const response = await api.post('/attendance/session/close');
  return response.data;
};

export const getActiveSession = async () => {
  const response = await api.get('/attendance/session/active');
  return response.data;
};