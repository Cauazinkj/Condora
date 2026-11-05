import { describe, expect, it } from "vitest";
import { classificarValidacao } from "./validacao-feedback";

describe("classificarValidacao", () => {
  it("separa permitido, já utilizado e expirado", () => {
    expect(classificarValidacao({ valido: true })).toEqual({
      tom: "permitido",
      titulo: "Acesso permitido",
    });
    expect(classificarValidacao({ valido: false, motivo: "QR Code já foi utilizado" })).toEqual({
      tom: "usado",
      titulo: "QR já utilizado",
    });
    expect(classificarValidacao({ valido: false, motivo: "QR Code expirado" })).toEqual({
      tom: "expirado",
      titulo: "QR expirado",
    });
  });

  it("as outras negativas continuam acesso negado", () => {
    expect(classificarValidacao({ valido: false, motivo: "QR Code não encontrado" }).tom).toBe(
      "negado",
    );
    expect(classificarValidacao({ valido: false, motivo: "QR Code ainda não está válido" }).tom).toBe(
      "negado",
    );
    expect(classificarValidacao({ valido: false, motivo: null }).titulo).toBe("Acesso negado");
  });
});
