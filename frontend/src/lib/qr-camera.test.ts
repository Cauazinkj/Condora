import { describe, expect, it } from "vitest";
import { mensagemCamera, tokenDoQr } from "./qr-camera";

const TOKEN = "550e8400-e29b-41d4-a716-446655440000";

describe("tokenDoQr", () => {
  it("devolve o uuid que o QR carrega", () => {
    expect(tokenDoQr(TOKEN)).toBe(TOKEN);
    expect(tokenDoQr(`  ${TOKEN.toUpperCase()}\n`)).toBe(TOKEN);
  });

  it("ignora leitura que não é token de acesso", () => {
    expect(tokenDoQr("")).toBeNull();
    expect(tokenDoQr("https://exemplo.com/nao-e-qr-de-acesso")).toBeNull();
  });
});

describe("mensagemCamera", () => {
  it("pede o campo manual quando a permissão é negada", () => {
    expect(mensagemCamera(new DOMException("denied", "NotAllowedError"))).toBe(
      "Câmera bloqueada. Cole o token no campo abaixo.",
    );
    expect(mensagemCamera("Permission denied")).toBe(
      "Câmera bloqueada. Cole o token no campo abaixo.",
    );
  });

  it("pede o campo manual quando não há câmera", () => {
    expect(mensagemCamera(new DOMException("missing", "NotFoundError"))).toBe(
      "Câmera indisponível. Cole o token no campo abaixo.",
    );
  });
});
