import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: parseInt(process.env.REACT_APP_API_TIMEOUT || '30000', 10),
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const CancerAPI = {
  getCancerTypes: () => apiClient.get('/cancer-types'),
  getCancerType: (name) => apiClient.get(`/cancer-types/${name}`),
  createCancerType: (data) => apiClient.post('/cancer-types', data),

  getPatients: (cancerType) =>
    apiClient.get('/patients', { params: { cancer_type: cancerType } }),
  createPatient: (data) => apiClient.post('/patients', data),

  getModels: (cancerType) =>
    apiClient.get('/models', { params: { cancer_type: cancerType } }),
  getModelsByCancer: (cancerType) => apiClient.get(`/models/${cancerType}`),

  makePrediction: (data) => apiClient.post('/predictions', data),
  getPatientPredictions: (patientId) =>
    apiClient.get(`/predictions/patient/${patientId}`),

  trainModels: () => apiClient.post('/train'),
  getTrainingStatus: (jobId) => apiClient.get(`/train/${jobId}`),

  getAblationStudies: () => apiClient.get('/ablation-studies'),
  getAblationStudy: (cancerType) =>
    apiClient.get(`/ablation-studies/${cancerType}`),

  getStatistics: () => apiClient.get('/stats'),
};

export default apiClient;
