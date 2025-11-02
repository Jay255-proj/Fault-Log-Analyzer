import axios from 'axios';

// Set the base URL for your backend API
const API_URL = 'http://localhost:8082/api'; // Update this with your actual backend URL

// Create axios instance with default config
const apiClient = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 10000,
});

// Add request interceptor to include auth token if available
apiClient.interceptors.request.use(
  (config) => {
    const apiKey = localStorage.getItem('api_key');
    if (apiKey) {
      config.headers.Authorization = `Bearer ${apiKey}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

export const api = {
  // Send the fault log to the backend for analysis
  analyzeFaultLog: async (logContent: string) => {
    try {
      const response = await apiClient.post('/analyze', { log: logContent });
      return response.data;
    } catch (error) {
      console.error('Error analyzing fault log:', error);
      throw error;
    }
  },

  // Authentication
  login: async (username: string, password: string) => {
    try {
      const response = await apiClient.post('/login', { username, password });
      localStorage.setItem('api_key', response.data.api_key);
      return response.data;
    } catch (error) {
      console.error('Login error:', error);
      throw error;
    }
  },

  logout: () => {
    localStorage.removeItem('api_key');
  },

  // Chat functionality
  sendMessage: async (sessionId: string, userInput: string) => {
    try {
      const response = await apiClient.post('/chat', { 
        session_id: sessionId, 
        user_input: userInput 
      });
      return response.data;
    } catch (error) {
      console.error('Error sending message:', error);
      throw error;
    }
  },

  getChatHistory: async (sessionId: string) => {
    try {
      const response = await apiClient.get(`/history?session_id=${sessionId}`);
      return response.data;
    } catch (error) {
      console.error('Error getting chat history:', error);
      throw error;
    }
  },

  clearChatHistory: async (sessionId: string) => {
    try {
      const response = await apiClient.delete(`/history?session_id=${sessionId}`);
      return response.data;
    } catch (error) {
      console.error('Error clearing chat history:', error);
      throw error;
    }
  }
};