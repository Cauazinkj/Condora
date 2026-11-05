import { describe, expect, it } from "vitest";
import { janelaExcede24h } from "./qr-validade";

describe("janelaExcede24h", () => {
  const de = "2026-11-05T12:00";

  it("aceita 24 horas exatas", () => {
    expect(janelaExcede24h(de, "2026-11-06T12:00")).toBe(false);
  });

  it("recusa um minuto acima de 24 horas", () => {
    expect(janelaExcede24h(de, "2026-11-06T12:01")).toBe(true);
  });

  it("recusa data ilegível", () => {
    expect(janelaExcede24h("nao-e-data", de)).toBe(true);
  });
});
