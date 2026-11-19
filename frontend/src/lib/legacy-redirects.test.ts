import { createRequire } from "node:module";
import { describe, expect, it } from "vitest";
import redirects from "../../legacy-redirects.json";

const require = createRequire(import.meta.url);

const ESPERADO = [
  { source: "/overview", destination: "/painel", permanent: true },
  { source: "/residents", destination: "/moradores", permanent: true },
  { source: "/visitors", destination: "/visitantes", permanent: true },
  { source: "/vehicles", destination: "/veiculos", permanent: true },
  { source: "/access-control", destination: "/acessos", permanent: true },
];

describe("redirects legados", () => {
  it("aponta as cinco URLs antigas para o pt-BR, de forma permanente", () => {
    expect(redirects).toEqual(ESPERADO);
  });

  it("é a mesma lista que o next.config devolve", async () => {
    const nextConfig = require("../../next.config.js");
    expect(await nextConfig.redirects()).toEqual(redirects);
  });
});
