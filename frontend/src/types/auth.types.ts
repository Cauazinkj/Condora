export type UserTipo = "admin" | "gestor" | "sindico" | "porteiro" | "morador";

export interface LoginResponse {
  tipo: UserTipo;
}

export interface MoradorMe {
  id: string;
  nome: string;
  cpf: string;
  email: string;
  telefone?: string | null;
  tipo: UserTipo;
  unidade_id?: string | null;
  foto_url?: string | null;
  ativo: boolean;
  created_at: string;
}

export interface ApiError {
  detail: string;
}
