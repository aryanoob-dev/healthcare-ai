import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000/api/v1';

// Create axios instance
const apiClient = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Request interceptor to add JWT token
apiClient.interceptors.request.use(
    (config) => {
        const token = localStorage.getItem('access_token');
        if (token) {
            config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
    },
    (error) => {
        return Promise.reject(error);
    }
);

// Response interceptor to handle 401 errors
apiClient.interceptors.response.use(
    (response) => response,
    (error) => {
        if (error.response?.status === 401) {
            // Token expired or invalid
            localStorage.removeItem('access_token');
            localStorage.removeItem('username');
            window.location.href = '/';
        }
        return Promise.reject(error);
    }
);

// API methods
export const api = {
    // Authentication
    register: async (username, email, password) => {
        const response = await apiClient.post('/auth/register', {
            email,
            password,
            full_name: username,
        });
        return response.data;
    },

    login: async (email, password) => {
        const formData = new FormData();
        formData.append('username', email); // OAuth2 uses 'username' field
        formData.append('password', password);

        const response = await apiClient.post('/auth/login', formData, {
            headers: {
                'Content-Type': 'multipart/form-data',
            },
        });

        if (response.data.access_token) {
            localStorage.setItem('access_token', response.data.access_token);
        }

        return response.data;
    },

    // Diagnosis
    submitDiagnosis: async (patientData) => {
        const response = await apiClient.post('/diagnosis/predict', {
            name: patientData.name,
            age: parseInt(patientData.age),
            gender: patientData.gender,
            chief_problem: patientData.mainProblem,
            symptoms: patientData.symptoms || '',
        });
        return response.data;
    },

    // Consultation History
    getHistory: async () => {
        const response = await apiClient.get('/diagnosis/history');
        return response.data;
    },

    getConsultationDetail: async (id) => {
        const response = await apiClient.get(`/diagnosis/history/${id}`);
        return response.data;
    },
};

export default api;
