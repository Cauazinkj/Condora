import api from "@/lib/api";
import type {
  BlocoWithUnidades,
  Condominio,
  CondominioOnboardPayload,
  CondominioOnboardResult,
  UnidadeCreatePayload,
  UnidadeBrief,
  UnidadeListItem,
} from "@/types";

export const condominiosService = {
  list: async (): Promise<Condominio[]> => {
    const { data } = await api.get<Condominio[]>("/condominios");
    return data;
  },

  onboard: async (payload: CondominioOnboardPayload): Promise<CondominioOnboardResult> => {
    const { data } = await api.post<CondominioOnboardResult>("/condominios/onboard", payload);
    return data;
  },

  listBlocos: async (condominioId: string): Promise<BlocoWithUnidades[]> => {
    const { data } = await api.get<BlocoWithUnidades[]>(`/condominios/${condominioId}/blocos`);
    return data;
  },

  createUnidade: async (blocoId: string, payload: UnidadeCreatePayload): Promise<UnidadeBrief> => {
    const { data } = await api.post<UnidadeBrief>(`/blocos/${blocoId}/unidades`, payload);
    return data;
  },

  listUnidades: async (condominioId?: string): Promise<UnidadeListItem[]> => {
    const { data } = await api.get<UnidadeListItem[]>("/unidades", {
      params: condominioId ? { condominio_public_id: condominioId } : undefined,
    });
    return data;
  },
};
