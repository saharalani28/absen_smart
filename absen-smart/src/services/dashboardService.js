// src/services/dashboardService.js
import api from './api';

export const getDashboardStats = async () => {
  const response = await api.get('/attendance/dashboard-stats');
  return response.data;
};

export const getTodayAttendance = async () => {
  const response = await api.get('/attendance/today');
  return response.data;
};

export const exportToExcel = async (days = 30) => {
  const response = await api.get(`/attendance/export?days=${days}`, {
    responseType: 'blob'
  });
  
  // Download file
  const url = window.URL.createObjectURL(new Blob([response.data]));
  const link = document.createElement('a');
  link.href = url;
  link.setAttribute('download', `attendance_${new Date().toISOString().split('T')[0]}.xlsx`);
  document.body.appendChild(link);
  link.click();
  link.remove();
};