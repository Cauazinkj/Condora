"use client";

import { useAuth } from "@/hooks/useAuth";
import { Building2 } from "lucide-react";

export default function AdminCondominiosPage() {
  const { user, isChecking } = useAuth();

  if (isChecking) {
    return <p className="text-gray-500 text-sm">Carregando...</p>;
  }

  return (
    <div>
      <div className="flex items-center gap-3 mb-6">
        <Building2 className="w-7 h-7 text-indigo-600" />
        <div>
          <h1 className="text-2xl font-semibold text-gray-900">Condomínios</h1>
          <p className="text-gray-500 text-sm">
            Painel administrativo — {user?.nome}
          </p>
        </div>
      </div>

      <div className="bg-white rounded-xl border border-gray-200 p-8 text-center text-gray-500">
        <p className="text-sm">
          Gestão de condomínios e onboarding será implementada no próximo passo do MVP.
        </p>
      </div>
    </div>
  );
}
