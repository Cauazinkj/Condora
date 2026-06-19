import api from "@/lib/api";
import type { PortariaAcessoRecente, PortariaResumo, ValidarQRResult } from "@/types";

export const portariaService = {
  resumo: async (): Promise<PortariaResumo> => {
    const { data } = await api.get<PortariaResumo>("/portaria/resumo");
    return data;
  },

  acessosRecentes: async (limit = 20): Promise<PortariaAcessoRecente[]> => {
    const { data } = await api.get<PortariaAcessoRecente[]>("/portaria/acessos-recentes", {
      params: { limit },
    });
    return data;
  },

  validarQR: async (codigo: string): Promise<ValidarQRResult> => {
    const { data } = await api.post<ValidarQRResult>("/visitantes/validar-qr", { codigo: codigo.trim() });
    return data;
  },
};
