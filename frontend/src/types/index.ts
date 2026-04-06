/**
 * Tipos TypeScript — espelham os schemas Pydantic do backend.
 *
 * Manter esses tipos sincronizados com o backend evita bugs em runtime.
 * Em projetos maiores, use openapi-typescript para gerar automaticamente.
 */

export interface Morador {
  id: string;
  unidade_id: string;
  nome: string;
  cpf: string;
  email: string;
  telefone?: string;
  tipo: "morador" | "sindico" | "porteiro" | "admin";
  foto_url?: string;
  ativo: boolean;
  created_at: string;
}

export interface MoradorCreate {
  unidade_id: string;
  nome: string;
  cpf: string;
  email: string;
  telefone?: string;
  tipo?: string;
  password: string;
}

export interface Visitante {
  id: string;
  nome: string;
  cpf?: string;
  telefone?: string;
  foto_url?: string;
  created_at: string;
}

export interface VisitanteCreate {
  nome: string;
  cpf?: string;
  telefone?: string;
}

export interface AcessoQRCreate {
  visitante_id: string;
  unidade_destino_id: string;
  valido_de: string;
  valido_ate: string;
  observacao?: string;
}

export interface AcessoQRResponse {
  id: string;
  codigo_qr: string; // base64 da imagem PNG
  valido_de: string;
  valido_ate: string;
  usado: boolean;
  visitante: Visitante;
}

export interface LogAcesso {
  id: string;
  tipo_acesso: "qr_code" | "tag_rfid" | "facial" | "manual";
  direcao: "entrada" | "saida";
  status: "permitido" | "negado";
  observacao?: string;
  data_hora: string;
  morador?: Morador;
  visitante?: Visitante;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface ApiError {
  detail: string;
}
