import { Building2 } from "lucide-react";
import { PortariaNav } from "./PortariaNav";

export default function PortariaLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="min-h-screen bg-slate-900 text-white">
      <header className="border-b border-slate-700 px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 bg-indigo-600 rounded-lg flex items-center justify-center">
            <Building2 className="w-4 h-4 text-white" />
          </div>
          <span className="font-semibold text-sm">Condora — Portaria</span>
        </div>
        <PortariaNav />
      </header>
      <main className="max-w-lg mx-auto px-6 py-10">{children}</main>
    </div>
  );
}
