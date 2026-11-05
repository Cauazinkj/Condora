export interface PortariaResumo {
  permitidos_hoje: number;
  negados_hoje: number;
}

export interface PortariaAcessoRecente {
  public_id: string;
  data_hora: string;
  status: string;
  observacao?: string | null;
  visitante_nome?: string | null;
  tipo_acesso: string;
}

export interface ValidarQRVisitante {
  public_id: string;
  nome: string;
  cpf?: string | null;
}

export interface ValidarQRUnidade {
  numero: string;
  bloco: string;
}

export interface ValidarQRResult {
  valido: boolean;
  motivo?: string | null;
  visitante?: ValidarQRVisitante | null;
  unidade?: ValidarQRUnidade | null;
}
