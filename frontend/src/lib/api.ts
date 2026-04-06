/**
 * Cliente HTTP centralizado com Axios.
 *
 * Por que centralizar aqui?
 * - Um único lugar para configurar base URL, headers e interceptors
 * - Qualquer mudança (ex: novo header) afeta todos os requests automaticamente
 * - Tratamento de erro e renovação de token em um único ponto
 */
import axios from "axios";

const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL + "/api/v1",
  headers: { "Content-Type": "application/json" },
});

// Interceptor de REQUEST: injeta o token JWT em cada requisição
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Interceptor de RESPONSE: trata erros globalmente
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;

    // Se 401 (token expirado) e ainda não tentou renovar
    if (error.response?.status === 401 && !original._retry) {
      original._retry = true;
      const refreshToken = localStorage.getItem("refresh_token");

      if (refreshToken) {
        try {
          const { data } = await api.post("/auth/refresh", { refresh_token: refreshToken });
          localStorage.setItem("access_token", data.access_token);
          original.headers.Authorization = `Bearer ${data.access_token}`;
          return api(original); // Retenta o request original com novo token
        } catch {
          // Refresh falhou: redireciona para login
          localStorage.clear();
          window.location.href = "/login";
        }
      }
    }

    return Promise.reject(error);
  }
);

export default api;
