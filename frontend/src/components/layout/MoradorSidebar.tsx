"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Building2,
  Home,
  UserCheck,
  LogOut,
  Receipt,
  Calendar,
  MessageSquare,
  AlertCircle,
  Car,
} from "lucide-react";
import { clsx } from "clsx";
import { useAuth } from "@/hooks/useAuth";

const navItems = [
  { href: "/minha-unidade", label: "Início", icon: Home, exact: true },
  { href: "/minha-unidade/visitantes", label: "Visitantes", icon: UserCheck },
];

const futureItems = [
  { label: "Boletos", icon: Receipt },
  { label: "Reservas", icon: Calendar },
  { label: "Comunicados", icon: MessageSquare },
  { label: "Ocorrências", icon: AlertCircle },
  { label: "Veículos", icon: Car },
];

export function MoradorSidebar() {
  const pathname = usePathname();
  const { logout, user } = useAuth();

  return (
    <aside className="w-64 bg-white border-r border-gray-200 flex flex-col h-full shrink-0">
      <div className="p-5 border-b border-gray-200 flex items-center gap-3">
        <div className="w-8 h-8 bg-brand-600 rounded-lg flex items-center justify-center">
          <Building2 className="w-4 h-4 text-white" />
        </div>
        <div>
          <span className="font-bold text-gray-900 text-sm block">Condora</span>
          <span className="text-xs text-gray-500">Minha unidade</span>
        </div>
      </div>

      <nav className="flex-1 p-4 space-y-1">
        {navItems.map(({ href, label, icon: Icon, exact }) => {
          const isActive = exact
            ? pathname === href
            : pathname === href || pathname.startsWith(`${href}/`);
          return (
            <Link
              key={href}
              href={href}
              className={clsx(
                "flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors",
                isActive
                  ? "bg-brand-50 text-brand-700"
                  : "text-gray-600 hover:bg-gray-100 hover:text-gray-900"
              )}
            >
              <Icon className={clsx("w-4 h-4", isActive ? "text-brand-600" : "text-gray-400")} />
              {label}
            </Link>
          );
        })}

        <div className="pt-4 mt-4 border-t border-gray-100">
          <p className="px-3 text-xs font-medium text-gray-400 uppercase mb-2">Em breve</p>
          {futureItems.map(({ label, icon: Icon }) => (
            <div
              key={label}
              className="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm text-gray-300 cursor-not-allowed"
            >
              <Icon className="w-4 h-4" />
              {label}
            </div>
          ))}
        </div>
      </nav>

      <div className="p-4 border-t border-gray-200">
        {user && <p className="text-xs text-gray-500 mb-2 truncate px-3">{user.nome}</p>}
        <button
          type="button"
          onClick={() => logout()}
          className="flex items-center gap-3 px-3 py-2.5 w-full rounded-lg text-sm font-medium text-gray-600 hover:bg-red-50 hover:text-red-600 transition-colors"
        >
          <LogOut className="w-4 h-4" />
          Sair
        </button>
      </div>
    </aside>
  );
}
