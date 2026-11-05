"use client";

import { useQuery } from "@tanstack/react-query";
import { Loader2, CheckCircle2, XCircle } from "lucide-react";
import { portariaService } from "@/services";

function formatDateTime(iso: string) {
  return new Date(iso).toLocaleString("pt-BR", {
    day: "2-digit",
    month: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export default function PortariaAcessosPage() {
  const { data: acessos = [], isLoading } = useQuery({
    queryKey: ["portaria", "acessos-recentes"],
    queryFn: () => portariaService.acessosRecentes(),
  });

  return (
    <div>
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Acessos recentes</h1>
        <p className="text-gray-500 text-sm mt-1">Últimas entradas registradas na portaria</p>
      </div>

      <div className="card p-0 overflow-hidden">
        {isLoading ? (
          <div className="flex justify-center py-12">
            <Loader2 className="w-6 h-6 animate-spin text-gray-400" />
          </div>
        ) : acessos.length === 0 ? (
          <p className="text-center py-12 text-gray-400 text-sm">Nenhum acesso registrado ainda.</p>
        ) : (
          <ul className="divide-y divide-gray-100">
            {acessos.map((a) => (
              <li key={a.public_id} className="px-6 py-4 flex items-center gap-4">
                {a.status === "permitido" ? (
                  <CheckCircle2 className="w-5 h-5 text-emerald-500 shrink-0" />
                ) : (
                  <XCircle className="w-5 h-5 text-red-500 shrink-0" />
                )}
                <div className="flex-1 min-w-0">
                  <p className="font-medium text-gray-900 truncate">
                    {a.visitante_nome ?? "Visitante não identificado"}
                  </p>
                  <p className="text-xs text-gray-500 mt-0.5">
                    {formatDateTime(a.data_hora)} · {a.tipo_acesso}
                    {a.observacao ? ` · ${a.observacao}` : ""}
                  </p>
                </div>
                <span
                  className={`text-xs font-medium px-2 py-0.5 rounded-full shrink-0 ${
                    a.status === "permitido"
                      ? "bg-emerald-50 text-emerald-700"
                      : "bg-red-50 text-red-700"
                  }`}
                >
                  {a.status === "permitido" ? "Permitido" : "Negado"}
                </span>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
