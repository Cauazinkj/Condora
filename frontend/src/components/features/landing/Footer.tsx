export function Footer() {
  return (
    <footer className="px-6 py-5 border-t border-gray-100 flex items-center justify-between">
      <div className="flex items-center gap-2">
        <span className="w-2 h-2 bg-[#0D1F5C] rounded-full" />
        <span className="text-sm font-semibold text-[#0D1F5C]">condora</span>
      </div>
      <span className="text-[11px] text-gray-400 uppercase tracking-wider">
        Gestão • Conexão • Tranquilidade
      </span>
      <span className="text-xs text-gray-400">
        © 2026 Condora. Todos os direitos reservados.
      </span>
    </footer>
  );
}