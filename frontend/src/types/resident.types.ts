export interface Resident {
  public_id: string;
  unidade_public_id?: string | null;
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
  unidade_public_id?: string | null;
  condominio_public_id?: string | null;
  nome: string;
  cpf: string;
  email: string;
  telefone?: string;
  tipo?: string;
  password: string;
}