"use client";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { useAuth } from "@/hooks/useAuth";
import { QrCode, UserCheck, ArrowRight, Loader2 } from "lucide-react";
import { visitorsService } from "@/services";

export default function MinhaUnidadePage() {
  const { user, isChecking } = useAuth();

  const { data: visitantes = [], isLoading } = useQuery({
    queryKey: ["visitantes"],
    queryFn: () => visitorsService.list(),
  });

  if (isChecking) {
    return (
      <div className="flex justify-center py-12">
        <Loader2 className="w-6 h-6 animate-spin text-gray-400" />
      </div>
    );
  }

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Minha unidade</h1>
        <p className="text-gray-500 text-sm mt-1">
          Olá, {user?.nome}. Gerencie visitantes e acessos da sua unidade.
        </p>
      </div>

      {isLoading ? (
        <div className="flex justify-center py-12">
          <Loader2 className="w-6 h-6 animate-spin text-gray-400" />
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-8">
          <div className="card flex items-center gap-4">
            <div className="w-12 h-12 bg-brand-100 rounded-xl flex items-center justify-center">
              <UserCheck className="w-6 h-6 text-brand-600" />
            </div>
            <div>
              <p className="text-sm text-gray-500">Visitantes cadastrados</p>
              <p className="text-3xl font-bold text-gray-900">{visitantes.length}</p>
            </div>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <Link
          href="/minha-unidade/visitantes"
          className="card hover:border-brand-300 hover:shadow-md transition-all group flex items-center justify-between"
        >
          <div className="flex items-center gap-4">
            <div className="w-12 h-12 bg-brand-100 rounded-xl flex items-center justify-center">
              <QrCode className="w-6 h-6 text-brand-600" />
            </div>
            <div>
              <p className="font-semibold text-gray-900">Autorizar visitantes</p>
              <p className="text-sm text-gray-500">Cadastrar e gerar QR Code de acesso</p>
            </div>
          </div>
          <ArrowRight className="w-5 h-5 text-gray-300 group-hover:text-brand-600 transition-colors" />
        </Link>
      </div>

      {!user?.unidade_public_id && (
        <div className="mt-6 rounded-lg border border-amber-200 bg-amber-50 p-4 text-sm text-amber-800">
          Sua conta ainda não está vinculada a um apartamento. Peça ao síndico para associar sua
          unidade antes de autorizar visitas.
        </div>
      )}
    </div>
  );
}
