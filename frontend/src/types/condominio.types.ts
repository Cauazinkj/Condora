export interface Condominio {
  public_id: string;
  nome: string;
  cnpj: string;
  endereco: string;
  cidade: string;
  estado: string;
  cep: string;
  ativo: boolean;
  created_at: string;
}

export interface Bloco {
  public_id: string;
  condominio_public_id: string;
  nome: string;
  total_andares: number;
}

export interface UnidadeBrief {
  public_id: string;
  numero: string;
  andar: number;
  tipo: string;
}

export interface BlocoWithUnidades extends Bloco {
  unidades: UnidadeBrief[];
}

export interface UnidadeListItem {
  public_id: string;
  numero: string;
  andar: number;
  tipo: string;
  bloco_public_id: string;
  bloco_nome: string;
  condominio_public_id: string;
  condominio_nome: string;
}

export interface CondominioOnboardPayload {
  condominio: {
    nome: string;
    cnpj: string;
    endereco: string;
    cidade: string;
    estado: string;
    cep: string;
  };
  bloco_nome?: string;
  bloco_andares?: number;
  unidade_numero: string;
  unidade_andar?: number;
  unidade_tipo?: string;
}

export interface UnidadeCreatePayload {
  numero: string;
  tipo?: string;
  andar?: number;
}

export interface CondominioOnboardResult {
  condominio: Condominio;
  bloco: Bloco;
  unidade: UnidadeBrief;
}
