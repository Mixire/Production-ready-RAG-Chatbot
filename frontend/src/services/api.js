import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: `${API_BASE_URL}/api/v1`,
});

export const queryApi = async (query, sessionId, sourceFilename = null) => {
  const response = await api.post('/query', {
    query,
    session_id: sessionId,
    source_filename: sourceFilename,
  });
  return response.data;
};

export const ingestApi = async (file) => {
  const formData = new FormData();
  formData.append('file', file);
  const response = await api.post('/ingest', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

export const listDocumentsApi = async () => {
  const response = await api.get('/documents');
  return response.data;
};

export const deleteDocumentApi = async (filename) => {
  const response = await api.delete(`/documents/${filename}`);
  return response.data;
};

export const checkHealthApi = async () => {
  const response = await api.get('/health');
  return response.data;
};

export default api;
