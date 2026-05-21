"use client";

import { useAuth } from "@/hooks/useAuth";
import { LogOut } from "lucide-react";

export function PortariaNav() {
  const { logout, user } = useAuth();

  return (
    <div className="flex items-center gap-4">
      {user && <span className="text-sm text-slate-400">{user.nome}</span>}
      <button
        type="button"
        onClick={() => logout()}
        className="flex items-center gap-2 text-sm text-slate-400 hover:text-white transition-colors"
      >
        <LogOut className="w-4 h-4" />
        Sair
      </button>
    </div>
  );
}
