import api from "@/lib/api";
import type { Resident, ResidentCreate } from "@/types";

export const residentsService = {
  list: async (params?: { page?: number; search?: string }): Promise<Resident[]> => {
    const { data } = await api.get<Resident[]>("/moradores", { params });
    return data;
  },

  getById: async (id: string): Promise<Resident> => {
    const { data } = await api.get<Resident>(`/moradores/${id}`);
    return data;
  },

  create: async (payload: ResidentCreate): Promise<Resident> => {
    const { data } = await api.post<Resident>("/moradores", payload);
    return data;
  },

  update: async (id: string, payload: Partial<Resident>): Promise<Resident> => {
    const { data } = await api.patch<Resident>(`/moradores/${id}`, payload);
    return data;
  },

  deactivate: async (id: string): Promise<void> => {
    await api.delete(`/moradores/${id}`);
  },
};