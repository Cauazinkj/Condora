import api from "@/lib/api";
import type { Veiculo, VeiculoCreate, VeiculoUpdate } from "@/types";

export const veiculosService = {
  list: async (): Promise<Veiculo[]> => {
    const { data } = await api.get<Veiculo[]>("/veiculos");
    return data;
  },

  create: async (payload: VeiculoCreate): Promise<Veiculo> => {
    const { data } = await api.post<Veiculo>("/veiculos", payload);
    return data;
  },

  update: async (publicId: string, payload: VeiculoUpdate): Promise<Veiculo> => {
    const { data } = await api.patch<Veiculo>(`/veiculos/${publicId}`, payload);
    return data;
  },

  deactivate: async (publicId: string): Promise<void> => {
    await api.delete(`/veiculos/${publicId}`);
  },
};
