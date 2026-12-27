import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000",
  headers: {
    "Content-Type": "application/json",
  },
  timeout: 10000,
});

// Submit transaction
export const submitTransaction = async (payload) => {
  const response = await api.post("/transactions/", payload);
  return response.data;
};

// Get transaction prediction/status
export const getTransactionStatus = async (eventId) => {
  const response = await api.get(`/transactions/${eventId}`);
  return response.data;
};

export default api;
