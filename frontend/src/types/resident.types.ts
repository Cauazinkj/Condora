export interface Resident {
  id: string;
  unidade_id?: string | null;
  nome: string;
  cpf: string;
  email: string;
  telefone?: string;
  tipo: "morador" | "gestor" | "sindico" | "porteiro" | "admin";
  foto_url?: string;
  ativo: boolean;
  created_at: string;
}

export interface ResidentCreate {
  unidade_id?: string | null;
  condominio_id?: string | null;
  nome: string;
  cpf: string;
  email: string;
  telefone?: string;
  tipo?: string;
  password: string;
}