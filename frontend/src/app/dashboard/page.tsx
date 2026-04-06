"use client";
import { useQuery } from "@tanstack/react-query";
import { Users, UserCheck, Car, QrCode } from "lucide-react";
import { moradorService, visitanteService } from "@/services";

// Componente de card de métrica reutilizável
function MetricCard({
  title,
  value,
  icon: Icon,
  color,
}: {
  title: string;
  value: number | string;
  icon: React.ElementType;
  color: string;
}) {
  return (
    <div className="card flex items-center gap-4">
      <div className={`w-12 h-12 ${color} rounded-xl flex items-center justify-center shrink-0`}>
        <Icon className="w-5 h-5 text-white" />
      </div>
      <div>
        <p className="text-sm text-gray-500">{title}</p>
        <p className="text-2xl font-bold text-gray-900">{value}</p>
      </div>
    </div>
  );
}

export default function DashboardPage() {
  const { data: moradores = [] } = useQuery({
    queryKey: ["moradores"],
    queryFn: () => moradorService.listar(),
  });

  const { data: visitantes = [] } = useQuery({
    queryKey: ["visitantes"],
    queryFn: () => visitanteService.listar(),
  });

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Visão Geral</h1>
        <p className="text-gray-500 text-sm mt-1">Resumo do condomínio hoje</p>
      </div>

      {/* Cards de métricas */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <MetricCard
          title="Moradores ativos"
          value={moradores.length}
          icon={Users}
          color="bg-brand-600"
        />
        <MetricCard
          title="Visitantes cadastrados"
          value={visitantes.length}
          icon={UserCheck}
          color="bg-emerald-500"
        />
        <MetricCard title="Veículos" value="—" icon={Car} color="bg-amber-500" />
        <MetricCard title="Acessos hoje" value="—" icon={QrCode} color="bg-purple-500" />
      </div>

      {/* Acessos recentes (placeholder) */}
      <div className="card">
        <h2 className="text-base font-semibold text-gray-900 mb-4">Últimos acessos</h2>
        <div className="text-sm text-gray-400 text-center py-10">
          Nenhum acesso registrado ainda.
        </div>
      </div>
    </div>
  );
}
