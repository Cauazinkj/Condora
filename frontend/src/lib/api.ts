/**
 * Cliente HTTP — usa /api/v1 no mesmo host do Next.js (rewrite → backend).
 * Cookies HttpOnly ficam em localhost:3000 e o middleware consegue lê-los.
 */
import axios from "axios";

const api = axios.create({
  baseURL: "/api/v1",
  headers: { "Content-Type": "application/json" },
  withCredentials: true,
});

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;

    if (error.response?.status === 401 && original && !original._retry) {
      original._retry = true;

      if (!original.url?.includes("/auth/login")) {
        try {
          await api.post("/auth/refresh");
          return api(original);
        } catch {
          if (typeof window !== "undefined") {
            window.location.href = "/login";
          }
        }
      }
    }

    return Promise.reject(error);
  }
);

export default api;
