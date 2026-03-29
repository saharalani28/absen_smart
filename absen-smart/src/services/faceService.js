import api from './api';

export const verifyFace = async (imageBase64) => {
  try {
    const response = await api.post('/face/verify', {
      image: imageBase64
    });

    return response.data;
  } catch (error) {
    throw error.response?.data || { error: 'Verification failed' };
  }
};
