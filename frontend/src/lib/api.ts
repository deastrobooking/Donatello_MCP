/**
 * API client for Donatello MCP backend
 */
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8080/api/v1';

// Create axios instance
export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle auth errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Token expired or invalid
      localStorage.removeItem('access_token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authApi = {
  register: (data: { email: string; username: string; password: string; full_name?: string }) =>
    api.post('/auth/register', data),
  
  login: (data: { email: string; password: string }) =>
    api.post('/auth/login', data),
  
  getCurrentUser: () =>
    api.get('/auth/me'),
};

// Dataset API
export const datasetApi = {
  list: (params?: { status?: string; skip?: number; limit?: number }) =>
    api.get('/datasets/', { params }),
  
  get: (id: number) =>
    api.get(`/datasets/${id}`),
  
  create: (data: { name: string; description?: string; dataset_type: string; source_info?: any }) =>
    api.post('/datasets/', data),
  
  update: (id: number, data: { name?: string; description?: string; status?: string }) =>
    api.patch(`/datasets/${id}`, data),
  
  delete: (id: number) =>
    api.delete(`/datasets/${id}`),
  
  addAnnotation: (id: number, data: { item_index: number; tags?: string[]; quality_vote?: number; notes?: string }) =>
    api.post(`/datasets/${id}/annotations`, data),
  
  addComment: (id: number, data: { content: string; item_index?: number; parent_id?: number }) =>
    api.post(`/datasets/${id}/comments`, data),
  
  getComments: (id: number) =>
    api.get(`/datasets/${id}/comments`),
};

// Job API
export const jobApi = {
  list: (params?: { status?: string; skip?: number; limit?: number }) =>
    api.get('/jobs/', { params }),
  
  get: (id: number) =>
    api.get(`/jobs/${id}`),
  
  create: (data: { job_type: string; params: any }) =>
    api.post('/jobs/', data),
  
  cancel: (id: number) =>
    api.post(`/jobs/${id}/cancel`),
};
