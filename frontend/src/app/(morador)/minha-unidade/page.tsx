"use client";

import { useAuth } from "@/hooks/useAuth";
import { Car, MessageSquare, QrCode, Receipt, Calendar, AlertCircle } from "lucide-react";

const features = [
  { icon: Receipt, label: "Boletos", desc: "Em breve" },
  { icon: QrCode, label: "Visitantes", desc: "Autorizar e gerar QR" },
  { icon: Calendar, label: "Reservas", desc: "Áreas comuns" },
  { icon: MessageSquare, label: "Comunicados", desc: "Avisos do condomínio" },
  { icon: AlertCircle, label: "Ocorrências", desc: "Abrir chamados" },
  { icon: Car, label: "Veículos", desc: "Gerenciar placas" },
];

export default function MinhaUnidadePage() {
  const { user, isChecking } = useAuth();

  if (isChecking) {
    return <p className="text-gray-500 text-sm">Carregando...</p>;
  }

  return (
    <div>
      <h1 className="text-2xl font-semibold text-gray-900 mb-1">Minha unidade</h1>
      <p className="text-gray-500 text-sm mb-8">
        Olá, {user?.nome}. Acesso restrito à sua unidade.
      </p>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        {features.map(({ icon: Icon, label, desc }) => (
          <div
            key={label}
            className="bg-white rounded-xl border border-gray-200 p-5 flex gap-4 items-start opacity-80"
          >
            <div className="w-10 h-10 rounded-lg bg-indigo-50 flex items-center justify-center shrink-0">
              <Icon className="w-5 h-5 text-indigo-600" />
            </div>
            <div>
              <p className="font-medium text-gray-900">{label}</p>
              <p className="text-sm text-gray-500">{desc}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
