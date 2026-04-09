const VALUES = [
  {
    title: "Segurança em primeiro lugar",
    description: "Controle de acesso inteligente com QR Code, RFID e registro completo de movimentações.",
  },
  {
    title: "Simples para todos os perfis",
    description: "Interface pensada para síndicos, porteiros e moradores — sem treinamento necessário.",
  },
  {
    title: "Escalável com o seu condomínio",
    description: "Do pequeno condomínio ao grande complexo residencial, a plataforma cresce com você.",
  },
] as const;

const MOCK_STATS = [
  { color: "bg-green-400",  label: "Moradores ativos",       value: "142" },
  { color: "bg-blue-400",   label: "Acessos hoje",           value: "38"  },
  { color: "bg-amber-400",  label: "Visitantes aguardando",  value: "4"   },
  { color: "bg-green-400",  label: "Veículos cadastrados",   value: "89"  },
] as const;

export function AboutSection() {
  return (
    <section id="sobre" className="px-6 py-20 bg-gray-50">
      <div className="max-w-7xl mx-auto grid grid-cols-1 md:grid-cols-2 gap-16 items-center">
        {/* Texto */}
        <div>
          <p className="text-xs font-semibold text-blue-600 uppercase tracking-widest mb-2.5">
            Sobre a Condora
          </p>
          <h2 className="text-2xl font-semibold text-gray-900 mb-4 leading-snug">
            Nascemos para simplificar a gestão condominial
          </h2>
          <p className="text-sm text-gray-500 leading-relaxed mb-8">
            Desenvolvida por quem entende os desafios do dia a dia de síndicos
            e administradoras, a Condora une tecnologia e praticidade em uma
            plataforma acessível.
          </p>

          <div className="flex flex-col gap-5">
            {VALUES.map(({ title, description }) => (
              <div key={title} className="flex items-start gap-3.5">
                <span className="w-2 h-2 bg-blue-600 rounded-full mt-1.5 shrink-0" />
                <div>
                  <p className="text-sm font-semibold text-gray-900 mb-1">{title}</p>
                  <p className="text-sm text-gray-500 leading-relaxed">{description}</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Mini dashboard ilustrativo */}
        <div className="bg-[#0D1F5C] rounded-2xl p-7 flex flex-col gap-3">
          {MOCK_STATS.map(({ color, label, value }) => (
            <div
              key={label}
              className="bg-white/[0.07] rounded-lg px-4 py-3.5 flex items-center gap-3"
            >
              <span className={`w-2 h-2 ${color} rounded-full shrink-0`} />
              <span className="text-sm text-white/70 flex-1">{label}</span>
              <span className="text-sm font-semibold text-white">{value}</span>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}