import axios from 'axios';

// Set the base URL for your backend API
const API_URL = 'http://localhost:8082/api'; // Update this with your actual backend URL

export const api = {
  // Send the fault log to the backend for analysis
  analyzeFaultLog: async (logContent: string) => {
    try {
      const response = await axios.post(`${API_URL}/analyze`, { log: logContent });
      return response.data;
    } catch (error) {
      console.error('Error analyzing fault log:', error);
      throw error;
    }
  }
};