export type UserTipo = "admin" | "gestor" | "sindico" | "porteiro" | "morador";

export const HOME_BY_TIPO: Record<UserTipo, string> = {
  admin: "/admin/condominios",
  gestor: "/overview",
  sindico: "/overview",
  porteiro: "/portaria",
  morador: "/minha-unidade",
};

const GESTAO_ROUTES = [
  "/overview",
  "/residents",
  "/visitors",
  "/vehicles",
  "/access-control",
];

export function isRouteAllowed(pathname: string, tipo: string | undefined): boolean {
  if (!tipo) return false;

  if (pathname.startsWith("/admin")) return tipo === "admin";
  if (pathname === "/portaria" || pathname.startsWith("/portaria/")) return tipo === "porteiro";
  if (pathname === "/minha-unidade" || pathname.startsWith("/minha-unidade/")) {
    return tipo === "morador";
  }
  if (GESTAO_ROUTES.includes(pathname)) {
    return tipo === "gestor" || tipo === "sindico" || tipo === "admin";
  }
  return true;
}

export function homeForTipo(tipo: string | undefined): string {
  if (tipo && tipo in HOME_BY_TIPO) {
    return HOME_BY_TIPO[tipo as UserTipo];
  }
  return "/login";
}
