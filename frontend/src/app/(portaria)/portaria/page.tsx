"use client";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { QrCode, CheckCircle2, XCircle, ArrowRight, Loader2 } from "lucide-react";
import { portariaService } from "@/services";

export default function PortariaHomePage() {
  const { data: resumo, isLoading } = useQuery({
    queryKey: ["portaria", "resumo"],
    queryFn: () => portariaService.resumo(),
  });

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Portaria</h1>
        <p className="text-gray-500 text-sm mt-1">Resumo operacional do turno de hoje</p>
      </div>

      {isLoading ? (
        <div className="flex justify-center py-12">
          <Loader2 className="w-6 h-6 animate-spin text-gray-400" />
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-8">
          <div className="card flex items-center gap-4">
            <div className="w-12 h-12 bg-emerald-100 rounded-xl flex items-center justify-center">
              <CheckCircle2 className="w-6 h-6 text-emerald-600" />
            </div>
            <div>
              <p className="text-sm text-gray-500">Entradas permitidas hoje</p>
              <p className="text-3xl font-bold text-gray-900">{resumo?.permitidos_hoje ?? 0}</p>
            </div>
          </div>
          <div className="card flex items-center gap-4">
            <div className="w-12 h-12 bg-red-100 rounded-xl flex items-center justify-center">
              <XCircle className="w-6 h-6 text-red-600" />
            </div>
            <div>
              <p className="text-sm text-gray-500">Acessos negados hoje</p>
              <p className="text-3xl font-bold text-gray-900">{resumo?.negados_hoje ?? 0}</p>
            </div>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <Link
          href="/portaria/validar"
          className="card hover:border-brand-300 hover:shadow-md transition-all group flex items-center justify-between"
        >
          <div className="flex items-center gap-4">
            <div className="w-12 h-12 bg-brand-100 rounded-xl flex items-center justify-center">
              <QrCode className="w-6 h-6 text-brand-600" />
            </div>
            <div>
              <p className="font-semibold text-gray-900">Validar QR Code</p>
              <p className="text-sm text-gray-500">Liberar entrada de visitantes</p>
            </div>
          </div>
          <ArrowRight className="w-5 h-5 text-gray-300 group-hover:text-brand-600 transition-colors" />
        </Link>

        <Link
          href="/portaria/acessos"
          className="card hover:border-brand-300 hover:shadow-md transition-all group flex items-center justify-between"
        >
          <div className="flex items-center gap-4">
            <div className="w-12 h-12 bg-gray-100 rounded-xl flex items-center justify-center">
              <CheckCircle2 className="w-6 h-6 text-gray-600" />
            </div>
            <div>
              <p className="font-semibold text-gray-900">Histórico de acessos</p>
              <p className="text-sm text-gray-500">Ver entradas recentes</p>
            </div>
          </div>
          <ArrowRight className="w-5 h-5 text-gray-300 group-hover:text-brand-600 transition-colors" />
        </Link>
      </div>
    </div>
  );
}
