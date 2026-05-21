import api from "@/lib/api";
import type { LoginResponse, MoradorMe } from "@/types/auth.types";

export const authService = {
  login: async (email: string, password: string): Promise<LoginResponse> => {
    const { data } = await api.post<LoginResponse>("/auth/login", { email, password });
    return data;
  },

  me: async (): Promise<MoradorMe> => {
    const { data } = await api.get<MoradorMe>("/auth/me");
    return data;
  },

  logout: async (): Promise<void> => {
    await api.post("/auth/logout");
  },

  refresh: async (): Promise<void> => {
    await api.post("/auth/refresh");
  },
};
