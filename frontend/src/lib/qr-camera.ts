const UUID_DE_ACESSO =
  /[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/i;

export function tokenDoQr(texto: string): string | null {
  const achado = texto.match(UUID_DE_ACESSO);
  return achado ? achado[0].toLowerCase() : null;
}

export function mensagemCamera(erro: unknown): string {
  const texto = textoDoErro(erro).toLowerCase();
  if (texto.includes("notallowed") || texto.includes("permission")) {
    return "Câmera bloqueada. Cole o token no campo abaixo.";
  }
  return "Câmera indisponível. Cole o token no campo abaixo.";
}

function textoDoErro(erro: unknown): string {
  if (typeof erro === "string") return erro;
  if (erro instanceof Error) return `${erro.name} ${erro.message}`;
  return "";
}
