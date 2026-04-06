/**
 * Camada de serviços — encapsula todas as chamadas à API.
 *
 * Por que ter essa camada?
 * - Componentes React não devem saber detalhes de HTTP
 * - Se a URL mudar, muda em um lugar só
 * - Facilita criar mocks para testes de componentes
 */
import api from "@/lib/api";
import type {
  Morador,
  MoradorCreate,
  Visitante,
  VisitanteCreate,
  AcessoQRCreate,
  AcessoQRResponse,
  LogAcesso,
  TokenResponse,
} from "@/types";

// ─────────────── AUTH ───────────────
export const authService = {
  login: async (email: string, password: string): Promise<TokenResponse> => {
    const { data } = await api.post<TokenResponse>("/auth/login", { email, password });
    return data;
  },
};

// ─────────────── MORADORES ───────────────
export const moradorService = {
  listar: async (params?: { page?: number; busca?: string }): Promise<Morador[]> => {
    const { data } = await api.get<Morador[]>("/moradores", { params });
    return data;
  },

  buscar: async (id: string): Promise<Morador> => {
    const { data } = await api.get<Morador>(`/moradores/${id}`);
    return data;
  },

  criar: async (payload: MoradorCreate): Promise<Morador> => {
    const { data } = await api.post<Morador>("/moradores", payload);
    return data;
  },

  atualizar: async (id: string, payload: Partial<Morador>): Promise<Morador> => {
    const { data } = await api.patch<Morador>(`/moradores/${id}`, payload);
    return data;
  },

  desativar: async (id: string): Promise<void> => {
    await api.delete(`/moradores/${id}`);
  },
};

// ─────────────── VISITANTES ───────────────
export const visitanteService = {
  listar: async (): Promise<Visitante[]> => {
    const { data } = await api.get<Visitante[]>("/visitantes");
    return data;
  },

  criar: async (payload: VisitanteCreate): Promise<Visitante> => {
    const { data } = await api.post<Visitante>("/visitantes", payload);
    return data;
  },

  gerarQRCode: async (
    visitanteId: string,
    payload: AcessoQRCreate
  ): Promise<AcessoQRResponse> => {
    const { data } = await api.post<AcessoQRResponse>(
      `/visitantes/${visitanteId}/qrcode`,
      payload
    );
    return data;
  },

  validarQR: async (codigo: string): Promise<{ valido: boolean; motivo?: string }> => {
    const { data } = await api.post("/visitantes/validar-qr", { codigo });
    return data;
  },
};

// ─────────────── LOGS ───────────────
export const logService = {
  listar: async (): Promise<LogAcesso[]> => {
    const { data } = await api.get<LogAcesso[]>("/logs");
    return data;
  },
};
