type ValidationDetail = { msg?: string; message?: string; type?: string; loc?: unknown[] };

function formatValidationItem(item: unknown): string {
  if (typeof item === "string") return item;
  if (item && typeof item === "object") {
    const entry = item as ValidationDetail;
    if (entry.msg) return entry.msg;
    if (entry.message) return entry.message;
  }
  return "Erro de validação";
}

export function formatApiError(error: unknown, fallback: string): string {
  const detail = (error as { response?: { data?: { detail?: unknown } } })?.response?.data?.detail;

  if (typeof detail === "string") return detail;

  if (Array.isArray(detail)) {
    return detail.map(formatValidationItem).join(". ");
  }

  if (detail && typeof detail === "object") {
    return formatValidationItem(detail);
  }

  return fallback;
}
