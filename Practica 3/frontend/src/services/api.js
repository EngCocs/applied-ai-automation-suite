import axios from 'axios';

// Usar la URL configurada en variables de entorno o fallback a la IP pública de la VM
const API_URL = import.meta.env.VITE_API_URL || 'http://100.56.227.169:8000';

const api = axios.create({
  baseURL: API_URL,
});

// Interceptor para inyectar token JWT automáticamente
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Interceptor para manejar errores globales (por ejemplo, desloguear si el token expira)
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      // Podríamos disparar un evento o recargar para redirigir a login
      window.dispatchEvent(new Event('auth-expired'));
    }
    return Promise.reject(error);
  }
);

export const authService = {
  login: async (username, password) => {
    const params = new URLSearchParams();
    params.append('username', username);
    params.append('password', password);

    const response = await api.post('/api/auth/token', params, {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
    });
    return response.data; // { access_token, token_type }
  },

  register: async (username, email, password) => {
    const response = await api.post('/api/auth/register', {
      username,
      email,
      password,
    });
    return response.data;
  },
};

export const invoiceService = {
  getInvoices: async (skip = 0, limit = 100) => {
    const response = await api.get(`/api/invoices/?skip=${skip}&limit=${limit}`);
    return response.data;
  },

  uploadInvoice: async (file) => {
    const formData = new FormData();
    formData.append('file', file);

    const response = await api.post('/api/invoices/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  runRpa: async (invoiceId) => {
    const response = await api.post(`/api/invoices/${invoiceId}/run-rpa`);
    return response.data;
  },

  updateInvoiceStatus: async (invoiceId, status) => {
    const response = await api.patch(`/api/invoices/${invoiceId}/status`, { status });
    return response.data;
  },
};

export const reportService = {
  downloadPdf: async (statusFilter = null) => {
    const url = statusFilter ? `/api/reports/pdf?status=${statusFilter}` : '/api/reports/pdf';
    const response = await api.get(url, { responseType: 'blob' });
    return response.data;
  },

  downloadExcel: async (statusFilter = null) => {
    const url = statusFilter ? `/api/reports/excel?status=${statusFilter}` : '/api/reports/excel';
    const response = await api.get(url, { responseType: 'blob' });
    return response.data;
  },

  downloadCsv: async (statusFilter = null) => {
    const url = statusFilter ? `/api/reports/csv?status=${statusFilter}` : '/api/reports/csv';
    const response = await api.get(url, { responseType: 'blob' });
    return response.data;
  },

  emailReport: async (format, email, statusFilter = null) => {
    let url = `/api/reports/email?format=${format}&email=${email}`;
    if (statusFilter) {
      url += `&status=${statusFilter}`;
    }
    const response = await api.post(url);
    return response.data;
  },
};

export const providerService = {
  getProviders: async (skip = 0, limit = 100) => {
    const response = await api.get(`/api/providers/?skip=${skip}&limit=${limit}`);
    return response.data;
  },

  createProvider: async (name, nit, contactEmail) => {
    const response = await api.post('/api/providers/', {
      name,
      nit,
      contact_email: contactEmail,
    });
    return response.data;
  },

  updateProvider: async (providerId, data) => {
    const response = await api.put(`/api/providers/${providerId}`, data);
    return response.data;
  },

  deleteProvider: async (providerId) => {
    const response = await api.delete(`/api/providers/${providerId}`);
    return response.data;
  },
};

export default api;
