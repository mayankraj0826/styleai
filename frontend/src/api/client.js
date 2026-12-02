import axios from 'axios';

// Use relative URL so Vite dev server proxy forwards requests to http://127.0.0.1:8000
// This prevents all browser CORS & Network Origin errors.
export const apiClient = axios.create({
  baseURL: '',
  timeout: 60000,
});

export const analyzePhoto = async (imageFile, occasion, budgetMin = 0, budgetMax = 99999) => {
  const formData = new FormData();
  formData.append('image', imageFile);
  formData.append('occasion', occasion);
  formData.append('budget_min', budgetMin);
  formData.append('budget_max', budgetMax);

  const response = await apiClient.post('/api/v1/analyze', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });

  return response.data;
};

export const getOccasions = async () => {
  const response = await apiClient.get('/api/v1/occasions');
  return response.data.occasions;
};
