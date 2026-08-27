import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: { 'Content-Type': 'application/json' },
});

// Request interceptor — attach JWT
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('ks_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor — handle 401
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('ks_token');
      localStorage.removeItem('ks_user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// ===================== AUTH =====================
export const authAPI = {
  login: (email, password) => api.post('/api/auth/login', { email, password }),
  getMe: () => api.get('/api/auth/me'),
  getUsers: (params) => api.get('/api/auth/users', { params }),
  createUser: (data) => api.post('/api/auth/users', data),
  updateUser: (id, data) => api.patch(`/api/auth/users/${id}`, data),
};

// ===================== DASHBOARD =====================
export const dashboardAPI = {
  getState: () => api.get('/api/dashboard/state'),
  getDistrict: () => api.get('/api/dashboard/district'),
  getTrainer: () => api.get('/api/dashboard/trainer'),
  getEmployer: () => api.get('/api/dashboard/employer'),
};

// ===================== TRAINEES =====================
export const traineesAPI = {
  list: (params) => api.get('/api/trainees', { params }),
  get: (id) => api.get(`/api/trainees/${id}`),
  getTimeline: (id) => api.get(`/api/trainees/${id}/timeline`),
  update: (id, data) => api.patch(`/api/trainees/${id}`, data),
  recordAttendance: (id, data) => api.post(`/api/trainees/${id}/attendance`, data),
  recordAssessment: (id, data) => api.post(`/api/trainees/${id}/assessments`, data),
};

// ===================== PROGRAMMES =====================
export const programmesAPI = {
  list: (params) => api.get('/api/programmes', { params }),
  get: (id) => api.get(`/api/programmes/${id}`),
  getAnalytics: (id) => api.get(`/api/programmes/${id}/analytics`),
};

// ===================== EMPLOYMENT =====================
export const employmentAPI = {
  list: (params) => api.get('/api/employment', { params }),
  create: (data) => api.post('/api/employment', data),
  update: (id, data) => api.patch(`/api/employment/${id}`, data),
  getFollowups: (params) => api.get('/api/employment/followups', { params }),
  createFollowup: (data) => api.post('/api/employment/followups', data),
  getFeedback: (params) => api.get('/api/employment/feedback', { params }),
  createFeedback: (data) => api.post('/api/employment/feedback', data),
};

// ===================== SKILLS =====================
export const skillsAPI = {
  list: (params) => api.get('/api/skills', { params }),
  create: (data) => api.post('/api/skills', data),
  getGaps: (params) => api.get('/api/skills/gaps', { params }),
  match: (params) => api.get('/api/skills/match', { params }),
  getLabourDemand: (params) => api.get('/api/skills/labour-market', { params }),
};

// ===================== ANALYTICS =====================
export const analyticsAPI = {
  getState: () => api.get('/api/analytics/state'),
  getDistrict: (id) => api.get(`/api/analytics/district/${id}`),
  getProgramme: (id) => api.get(`/api/analytics/programmes/${id}`),
};

// ===================== ALERTS =====================
export const alertsAPI = {
  list: (params) => api.get('/api/alerts', { params }),
  getRecommendations: (params) => api.get('/api/alerts/recommendations', { params }),
};

// ===================== ML =====================
export const mlAPI = {
  predictEmployment: (data) => api.post('/api/ml/predict/employment', data),
  predictRetention: (data) => api.post('/api/ml/predict/retention', data),
};

// ===================== NOTIFICATIONS =====================
export const notificationsAPI = {
  list: (params) => api.get('/api/notifications', { params }),
  markRead: (id) => api.patch(`/api/notifications/${id}/read`),
};

// ===================== HEALTH =====================
export const healthAPI = {
  check: () => api.get('/health'),
};

export default api;

// ===================== TRAINER FEEDBACK REQUESTS =====================
export const trainerAPI = {
  getFeedbackRequests: (params) => api.get('/api/trainer/feedback-requests', { params }),
  createFeedbackRequest: (data) => api.post('/api/trainer/feedback-requests', data),
  cancelFeedbackRequest: (id) => api.delete(`/api/trainer/feedback-requests/${id}`),
  createTrainee: (data) => api.post('/api/trainer/trainees', data),
  listMyTrainees: (params) => api.get('/api/trainer/trainees', { params }),
  updateTraining: (traineeId, data) => api.post(`/api/trainer/trainees/${traineeId}/update-training`, data),
};

// ===================== EMPLOYER FEEDBACK =====================
export const employerAPI = {
  getFeedbackRequests: (params) => api.get('/api/employer/feedback-requests', { params }),
  getFeedbackRequest: (id) => api.get(`/api/employer/feedback-requests/${id}`),
  submitFeedback: (requestId, data) => api.post(`/api/employer/feedback`, data, { params: { request_id: requestId } }),
};
