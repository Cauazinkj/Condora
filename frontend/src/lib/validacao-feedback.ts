export type TomValidacao = "permitido" | "usado" | "expirado" | "negado";

export function classificarValidacao(resultado: {
  valido: boolean;
  motivo?: string | null;
}): { tom: TomValidacao; titulo: string } {
  if (resultado.valido) {
    return { tom: "permitido", titulo: "Acesso permitido" };
  }
  const motivo = (resultado.motivo ?? "").toLowerCase();
  if (motivo.includes("utilizado")) {
    return { tom: "usado", titulo: "QR já utilizado" };
  }
  if (motivo.includes("expirado")) {
    return { tom: "expirado", titulo: "QR expirado" };
  }
  return { tom: "negado", titulo: "Acesso negado" };
}
