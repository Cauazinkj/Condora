import { Users, FileText, CheckSquare } from "lucide-react";

const FEATURES = [
  {
    icon: Users,
    title: "Gestão de moradores",
    description: "Cadastro completo com unidade, perfil, veículos e histórico de acessos integrado.",
    highlight: true,
  },
  {
    icon: FileText,
    title: "QR Code de acesso",
    description: "Autorize visitantes com QR Code temporário com validade e permissões controladas.",
    highlight: false,
  },
  {
    icon: CheckSquare,
    title: "Log de acessos",
    description: "Histórico completo de entradas e saídas com data, hora e tipo de acesso.",
    highlight: false,
  },
] as const;

export function FeaturesSection() {
  return (
    <section id="features" className="px-6 py-20 bg-white">
      <div className="max-w-7xl mx-auto">
        <p className="text-xs font-semibold text-blue-600 uppercase tracking-widest mb-2.5">
          Funcionalidades
        </p>
        <h2 className="text-2xl font-semibold text-gray-900 mb-2">
          Gestão completa, do portão ao relatório
        </h2>
        <p className="text-sm text-gray-500 mb-12 max-w-md leading-relaxed">
          Cada recurso foi pensado para resolver problemas reais do dia a dia condominial.
        </p>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {FEATURES.map(({ icon: Icon, title, description, highlight }) => (
            <div
              key={title}
              className={`rounded-xl p-6 border ${
                highlight
                  ? "bg-blue-50 border-blue-200"
                  : "bg-white border-gray-100"
              }`}
            >
              <div
                className={`w-9 h-9 rounded-lg flex items-center justify-center mb-4 ${
                  highlight ? "bg-blue-600" : "bg-gray-100"
                }`}
              >
                <Icon
                  className={`w-4 h-4 ${highlight ? "text-white" : "text-blue-600"}`}
                />
              </div>
              <p className={`text-sm font-semibold mb-2 ${highlight ? "text-blue-900" : "text-gray-900"}`}>
                {title}
              </p>
              <p className={`text-sm leading-relaxed ${highlight ? "text-blue-700" : "text-gray-500"}`}>
                {description}
              </p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}