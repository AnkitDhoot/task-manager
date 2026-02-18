import axios, { AxiosResponse } from 'axios';

// Type definitions for API responses
interface User {
  id: number;
  username: string;
  email: string;
  created_at: string;
}

interface Task {
  id: number;
  title: string;
  description: string;
  status: 'todo' | 'in_progress' | 'done';
  priority: 'low' | 'medium' | 'high';
  due_date: string | null;
  created_at: string;
  updated_at: string;
}

interface AuthResponse {
  message: string;
  user: User;
  access_token: string;
}

interface TasksResponse {
  tasks: Task[];
  count: number;
}

interface StatsResponse {
  stats: {
    total: number;
    todo: number;
    in_progress: number;
    done: number;
  };
}

// API base URL from environment or default to local development
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';

// Create axios instance with default config
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor: automatically add JWT token to requests
api.interceptors.request.use(
  (config: any) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error: any) => {
    return Promise.reject(error);
  }
);

// Response interceptor: handle 401 errors by redirecting to login
api.interceptors.response.use(
  (response: AxiosResponse) => response,
  (error: any) => {
    // If token is invalid or expired, clear storage and redirect
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Authentication API endpoints
export const authAPI = {
  register: (data: { username: string; email: string; password: string }) => 
    api.post<AuthResponse>('/auth/register', data),
  login: (data: { username: string; password: string }) => 
    api.post<AuthResponse>('/auth/login', data),
  getCurrentUser: () => 
    api.get<{ user: User }>('/auth/me'),
};

// Task management API endpoints
export const tasksAPI = {
  getTasks: (params?: { status?: string; priority?: string; search?: string }) => 
    api.get<TasksResponse>('/tasks', { params }),
  getTask: (id: number) => 
    api.get<{ task: Task }>(`/tasks/${id}`),
  createTask: (data: Partial<Task>) => 
    api.post<{ task: Task }>('/tasks', data),
  updateTask: (id: number, data: Partial<Task>) => 
    api.put<{ task: Task }>(`/tasks/${id}`, data),
  deleteTask: (id: number) => 
    api.delete(`/tasks/${id}`),
  getStats: () => 
    api.get<StatsResponse>('/tasks/stats'),
};

// Export types for use in components
export type { User, Task, AuthResponse, TasksResponse, StatsResponse };

export default api;
