"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Building2, Users, UserCheck, Car, QrCode, BarChart2, LogOut } from "lucide-react";
import { useAuth } from "@/hooks/useAuth";
import { clsx } from "clsx";

const navItems = [
  { href: "/dashboard", label: "Visão geral", icon: BarChart2 },
  { href: "/dashboard/moradores", label: "Moradores", icon: Users },
  { href: "/dashboard/visitantes", label: "Visitantes", icon: UserCheck },
  { href: "/dashboard/veiculos", label: "Veículos", icon: Car },
  { href: "/dashboard/acessos", label: "Controle de Acesso", icon: QrCode },
];

export function Sidebar() {
  const pathname = usePathname();
  const { logout } = useAuth();

  return (
    <aside className="w-64 bg-white border-r border-gray-200 flex flex-col h-full shrink-0">
      {/* Logo */}
      <div className="p-5 border-b border-gray-200 flex items-center gap-3">
        <div className="w-8 h-8 bg-brand-600 rounded-lg flex items-center justify-center">
          <Building2 className="w-4 h-4 text-white" />
        </div>
        <span className="font-bold text-gray-900 text-sm">Condomínio Digital</span>
      </div>

      {/* Navegação */}
      <nav className="flex-1 p-4 space-y-1">
        {navItems.map(({ href, label, icon: Icon }) => {
          const isActive = pathname === href;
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
      </nav>

      {/* Logout */}
      <div className="p-4 border-t border-gray-200">
        <button
          onClick={logout}
          className="flex items-center gap-3 px-3 py-2.5 w-full rounded-lg text-sm font-medium text-gray-600 hover:bg-red-50 hover:text-red-600 transition-colors"
        >
          <LogOut className="w-4 h-4" />
          Sair
        </button>
      </div>
    </aside>
  );
}
