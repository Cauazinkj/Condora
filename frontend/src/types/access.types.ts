import type { Resident } from "./resident.types";
import type { Visitor } from "./visitor.types";

export interface AccessLog {
  id: string;
  tipo_acesso: "qr_code" | "tag_rfid" | "facial" | "manual";
  direcao: "entrada" | "saida";
  status: "permitido" | "negado";
  observacao?: string;
  data_hora: string;
  morador?: Resident;
  visitante?: Visitor;
}