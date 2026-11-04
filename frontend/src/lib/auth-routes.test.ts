import { describe, expect, it } from "vitest";
import { HOME_BY_TIPO, homeForTipo, isRouteAllowed } from "./auth-routes";

const ROTAS_DE_GESTAO = ["/overview", "/residents", "/visitors", "/vehicles", "/access-control"];

describe("homeForTipo", () => {
  it.each(Object.entries(HOME_BY_TIPO))("leva %s para %s", (tipo, home) => {
    expect(homeForTipo(tipo)).toBe(home);
  });

  it.each([undefined, "", "zelador"])("manda tipo desconhecido (%s) para /login", (tipo) => {
    expect(homeForTipo(tipo)).toBe("/login");
  });
});

describe("isRouteAllowed", () => {
  it("nega qualquer rota sem tipo", () => {
    expect(isRouteAllowed("/overview", undefined)).toBe(false);
  });

  it.each(ROTAS_DE_GESTAO)("libera %s para sindico e admin", (rota) => {
    expect(isRouteAllowed(rota, "sindico")).toBe(true);
    expect(isRouteAllowed(rota, "admin")).toBe(true);
  });

  it.each(ROTAS_DE_GESTAO)("bloqueia %s para porteiro e morador", (rota) => {
    expect(isRouteAllowed(rota, "porteiro")).toBe(false);
    expect(isRouteAllowed(rota, "morador")).toBe(false);
  });

  it.each([
    ["/admin/condominios", "admin"],
    ["/portaria", "porteiro"],
    ["/portaria/validar", "porteiro"],
    ["/minha-unidade", "morador"],
  ])("%s é exclusiva de %s", (rota, dono) => {
    for (const tipo of Object.keys(HOME_BY_TIPO)) {
      expect(isRouteAllowed(rota, tipo)).toBe(tipo === dono);
    }
  });

  it("toda home é acessível pelo próprio papel", () => {
    for (const [tipo, home] of Object.entries(HOME_BY_TIPO)) {
      expect(isRouteAllowed(home, tipo)).toBe(true);
    }
  });
});
