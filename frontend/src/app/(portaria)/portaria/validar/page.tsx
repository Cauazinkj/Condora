"use client";

import { useEffect, useRef, useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { QrCode, Loader2, CheckCircle2, XCircle, RotateCcw } from "lucide-react";
import { toast } from "sonner";
import { portariaService } from "@/services";
import { formatApiError } from "@/lib/format-api-error";
import { QrScanner } from "@/components/features/portaria/QrScanner";
import type { ValidarQRResult } from "@/types";

export default function ValidarQRPage() {
  const inputRef = useRef<HTMLInputElement>(null);
  const [codigo, setCodigo] = useState("");
  const [resultado, setResultado] = useState<ValidarQRResult | null>(null);
  const queryClient = useQueryClient();

  const { mutate: validar, isPending } = useMutation({
    mutationFn: (token: string) => portariaService.validarQR(token),
    onSuccess: (data) => {
      setResultado(data);
      queryClient.invalidateQueries({ queryKey: ["portaria"] });
      if (data.valido) {
        toast.success("Acesso permitido");
        setTimeout(() => {
          setCodigo("");
          setResultado(null);
          inputRef.current?.focus();
        }, 3500);
      }
    },
    onError: (err: unknown) => {
      toast.error(formatApiError(err, "Erro ao validar QR"));
    },
  });

  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!codigo.trim()) return;
    setResultado(null);
    validar(codigo.trim());
  };

  const limpar = () => {
    setCodigo("");
    setResultado(null);
    inputRef.current?.focus();
  };

  const aoEscanear = (token: string) => {
    setCodigo(token);
    setResultado(null);
    validar(token);
  };

  return (
    <div>
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Validar QR Code</h1>
        <p className="text-gray-500 text-sm mt-1">
          Aponte a câmera para o QR. Se ela não abrir, cole o token no campo.
        </p>
      </div>

      <div className="card mb-6">
        <QrScanner ativo={!isPending} onScan={aoEscanear} />
      </div>

      <div className="card mb-6">
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label htmlFor="codigo-qr" className="block text-sm font-medium text-gray-700 mb-2">
              Código de acesso
            </label>
            <input
              ref={inputRef}
              id="codigo-qr"
              type="text"
              value={codigo}
              onChange={(e) => setCodigo(e.target.value)}
              placeholder="Cole ou escaneie o código UUID..."
              className="input text-lg py-3 font-mono"
              autoComplete="off"
              disabled={isPending}
            />
          </div>
          <div className="flex gap-3">
            <button
              type="submit"
              disabled={isPending || !codigo.trim()}
              className="btn-primary flex-1 flex items-center justify-center gap-2 py-3"
            >
              {isPending ? (
                <Loader2 className="w-5 h-5 animate-spin" />
              ) : (
                <QrCode className="w-5 h-5" />
              )}
              {isPending ? "Validando..." : "Validar acesso"}
            </button>
            <button type="button" onClick={limpar} className="btn-secondary px-4" title="Limpar">
              <RotateCcw className="w-5 h-5" />
            </button>
          </div>
        </form>
      </div>

      {resultado && (
        <div
          className={`card border-2 ${
            resultado.valido ? "border-emerald-200 bg-emerald-50/50" : "border-red-200 bg-red-50/50"
          }`}
        >
          <div className="flex items-start gap-4">
            {resultado.valido ? (
              <CheckCircle2 className="w-10 h-10 text-emerald-600 shrink-0" />
            ) : (
              <XCircle className="w-10 h-10 text-red-600 shrink-0" />
            )}
            <div className="flex-1">
              <p className={`text-xl font-bold ${resultado.valido ? "text-emerald-800" : "text-red-800"}`}>
                {resultado.valido ? "Acesso permitido" : "Acesso negado"}
              </p>

              {resultado.motivo && !resultado.valido && (
                <p className="text-red-700 mt-1">{resultado.motivo}</p>
              )}

              {resultado.valido && resultado.visitante && (
                <div className="mt-4 space-y-2 text-gray-800">
                  <p>
                    <span className="text-gray-500 text-sm">Visitante</span>
                    <br />
                    <span className="font-semibold text-lg">{resultado.visitante.nome}</span>
                  </p>
                  {resultado.unidade && (
                    <p>
                      <span className="text-gray-500 text-sm">Destino</span>
                      <br />
                      <span className="font-medium">
                        {resultado.unidade.bloco} · Apt {resultado.unidade.numero}
                      </span>
                    </p>
                  )}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
