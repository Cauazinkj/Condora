const VINTE_E_QUATRO_HORAS_MS = 24 * 60 * 60 * 1000;

export function janelaExcede24h(validoDe: string, validoAte: string): boolean {
  const inicio = new Date(validoDe).getTime();
  const fim = new Date(validoAte).getTime();
  if (!Number.isFinite(inicio) || !Number.isFinite(fim)) return true;
  return fim - inicio > VINTE_E_QUATRO_HORAS_MS;
}
