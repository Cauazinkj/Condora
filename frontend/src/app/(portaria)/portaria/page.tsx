"use client";

import { useState } from "react";
import { QrCode, Loader2, CheckCircle2, XCircle } from "lucide-react";
import api from "@/lib/api";

export default function PortariaPage() {
  const [codigo, setCodigo] = useState("");
  const [loading, setLoading] = useState(false);
  const [resultado, setResultado] = useState<{
    valido: boolean;
    motivo?: string;
  } | null>(null);

  const validar = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setResultado(null);
    try {
      const { data } = await api.post("/visitantes/validar-qr", { codigo: codigo.trim() });
      setResultado(data);
    } catch (err: unknown) {
      const detail =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ??
        "Erro ao validar QR";
      setResultado({ valido: false, motivo: String(detail) });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <div className="flex items-center gap-3 mb-6">
        <QrCode className="w-8 h-8 text-indigo-400" />
        <h1 className="text-xl font-semibold">Validar QR Code</h1>
      </div>

      <form onSubmit={validar} className="space-y-4">
        <input
          type="text"
          value={codigo}
          onChange={(e) => setCodigo(e.target.value)}
          placeholder="Cole ou escaneie o código"
          className="w-full h-12 rounded-lg px-4 bg-slate-800 border border-slate-600 text-white placeholder:text-slate-500 outline-none focus:border-indigo-500"
          required
        />
        <button
          type="submit"
          disabled={loading}
          className="w-full h-12 rounded-lg bg-indigo-600 hover:bg-indigo-500 font-medium flex items-center justify-center gap-2 disabled:opacity-60"
        >
          {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : "Validar acesso"}
        </button>
      </form>

      {resultado && (
        <div
          className={`mt-6 rounded-lg p-4 flex items-start gap-3 ${
            resultado.valido ? "bg-emerald-900/40 border border-emerald-700" : "bg-red-900/40 border border-red-700"
          }`}
        >
          {resultado.valido ? (
            <CheckCircle2 className="w-5 h-5 text-emerald-400 shrink-0" />
          ) : (
            <XCircle className="w-5 h-5 text-red-400 shrink-0" />
          )}
          <div>
            <p className="font-medium">
              {resultado.valido ? "Acesso permitido" : "Acesso negado"}
            </p>
            {resultado.motivo && (
              <p className="text-sm text-slate-300 mt-1">{resultado.motivo}</p>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
