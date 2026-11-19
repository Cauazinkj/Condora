export interface Visitor {
  public_id: string;
  nome: string;
  cpf?: string;
  telefone?: string;
  foto_url?: string;
  created_at: string;
}

export interface VisitorCreate {
  nome: string;
  cpf: string;
  telefone?: string;
}

export interface QRAccessCreate {
  visitante_public_id: string;
  unidade_destino_public_id?: string;
  valido_de: string;
  valido_ate: string;
  observacao?: string;
}

export interface QRAccessResponse {
  public_id: string;
  token_acesso: string;
  imagem_qr_base64: string;
  valido_de: string;
  valido_ate: string;
  usado: boolean;
  visitante: Visitor;
}