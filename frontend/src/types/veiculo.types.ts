export interface Veiculo {
  public_id: string;
  morador_public_id: string;
  morador_nome: string;
  unidade_resumo?: string | null;
  placa: string;
  modelo: string;
  cor: string;
  tag_rfid?: string | null;
  ativo: boolean;
  created_at: string;
}

export interface VeiculoCreate {
  morador_public_id: string;
  placa: string;
  modelo: string;
  cor: string;
  tag_rfid?: string | null;
}

export interface VeiculoUpdate {
  placa?: string;
  modelo?: string;
  cor?: string;
  tag_rfid?: string | null;
}
