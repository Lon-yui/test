import axios from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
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
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  login: (credentials: { username: string; password: string }) =>
    api.post('/auth/login', credentials),
  register: (userData: any) => api.post('/auth/register', userData),
  getCurrentUser: () => api.get('/auth/me'),
  refreshToken: () => api.post('/auth/refresh'),
};

// Questions API
export const questionsAPI = {
  getQuestions: (params?: any) => api.get('/questions/', { params }),
  getQuestion: (id: number) => api.get(`/questions/${id}`),
  createQuestion: (data: any) => api.post('/questions/', data),
  updateQuestion: (id: number, data: any) => api.put(`/questions/${id}`, data),
  deleteQuestion: (id: number) => api.delete(`/questions/${id}`),
  generateQuestions: (request: any) => api.post('/questions/generate', request),
};

// Attempts API
export const attemptsAPI = {
  submitAttempt: (data: any) => api.post('/attempts/', data),
  getMyAttempts: (params?: any) => api.get('/attempts/me', { params }),
  getAttempt: (id: number) => api.get(`/attempts/${id}`),
  getAttemptFeedback: (id: number) => api.get(`/attempts/${id}/feedback`),
  getStatistics: () => api.get('/attempts/statistics/overall'),
};

// Homework API
export const homeworkAPI = {
  getAssignments: (params?: any) => api.get('/homework/', { params }),
  getAssignment: (id: number) => api.get(`/homework/${id}`),
  createAssignment: (data: any) => api.post('/homework/', data),
  updateAssignment: (id: number, data: any) => api.put(`/homework/${id}`, data),
  deleteAssignment: (id: number) => api.delete(`/homework/${id}`),
  submitAssignment: (id: number, data: any) => api.post(`/homework/${id}/submit`, data),
  getSubmissions: (id: number) => api.get(`/homework/${id}/submissions`),
};

// Analytics API
export const analyticsAPI = {
  getStudentAnalytics: () => api.get('/analytics/student/me'),
  getTeacherAnalytics: () => api.get('/analytics/teacher/me'),
  getProgressAnalytics: (userId: number, params?: any) => 
    api.get(`/analytics/progress/${userId}`, { params }),
  getClassComparison: (params?: any) => api.get('/analytics/comparison', { params }),
  getWeaknessAnalysis: (userId?: number) => 
    api.get('/analytics/weakness-analysis', { params: { user_id: userId } }),
  getPerformanceTrend: (userId?: number, days?: number) => 
    api.get('/analytics/performance-trend', { 
      params: { user_id: userId, days: days || 30 } 
    }),
};

// Users API
export const usersAPI = {
  getCurrentUser: () => api.get('/users/me'),
  updateCurrentUser: (data: any) => api.put('/users/me', data),
  getMyProgress: () => api.get('/users/me/progress'),
  getMyAnalytics: () => api.get('/users/me/analytics'),
  getStudent: (id: number) => api.get(`/users/students/${id}`),
  getTeacherClasses: () => api.get('/users/teachers/classes'),
};
