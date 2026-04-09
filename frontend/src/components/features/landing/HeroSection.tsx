export function HeroSection() {
  return (
    <section
      id="hero"
      className="bg-[#0D1F5C] relative overflow-hidden min-h-[85vh] flex flex-col justify-between"
    >
      {/* Anéis decorativos */}
      <div className="absolute w-[520px] h-[520px] rounded-full border border-white/5 -top-44 -right-20 pointer-events-none" />
      <div className="absolute w-[300px] h-[300px] rounded-full border border-white/[0.03] -bottom-24 right-28 pointer-events-none" />

      {/* Conteúdo principal */}
      <div className="max-w-7xl mx-auto w-full px-8 pt-20 pb-10 relative z-10">
        <div className="max-w-2xl">
          {/* Badge */}
          <div className="inline-flex items-center gap-2 bg-white/[0.07] border border-white/10 text-blue-300 text-xs font-medium px-3.5 py-1.5 rounded-full mb-6">
            <span className="w-1.5 h-1.5 bg-green-400 rounded-full" />
            Plataforma de gestão condominial
          </div>

          {/* Slogan */}
          <div className="flex items-center gap-2 mb-5">
            {["Gestão", "Conexão", "Tranquilidade"].map((word, i) => (
              <span key={word} className="flex items-center gap-2">
                <span className="text-[11px] font-medium text-blue-400 uppercase tracking-widest">
                  {word}
                </span>
                {i < 2 && <span className="w-1 h-1 bg-blue-500 rounded-full" />}
              </span>
            ))}
          </div>

          {/* Título */}
          <h1 className="text-5xl font-semibold text-white leading-tight tracking-tight mb-5">
            Tudo o que seu condomínio
            <br />
            precisa,{" "}
            <em className="not-italic text-blue-300">em um só lugar.</em>
          </h1>

          {/* Subtítulo */}
          <p className="text-white/50 text-base leading-relaxed mb-10 max-w-lg">
            Moradores, visitantes, veículos e acessos — gerenciados com
            segurança, eficiência e simplicidade.
          </p>

          {/* CTA */}
          
          <a 
            href="#contato"
            className="inline-block bg-blue-500 hover:bg-blue-400 text-white text-sm font-medium px-7 py-3.5 rounded-lg transition-colors"
          >
            Solicitar demonstração
          </a>
        </div>
      </div>

      {/* Stats — seção separada na base do hero */}
      <div className="relative z-10 border-t border-white/[0.08]">
        <div className="max-w-7xl mx-auto w-full px-8 py-8 grid grid-cols-2 md:grid-cols-4">
          {[
            { value: "+200",    label: "Condomínios ativos"  },
            { value: "99.9%",   label: "Uptime garantido"    },
            { value: "QR Code", label: "Acesso inteligente"  },
            { value: "24/7",    label: "Monitoramento"       },
          ].map(({ value, label }, i) => (
            <div
              key={label}
              className={`flex flex-col items-center text-center gap-1.5 px-8 py-2 ${
                i !== 0 ? "border-l border-white/[0.08]" : ""
              }`}
            >
              <p className="text-2xl font-semibold text-white">{value}</p>
              <p className="text-xs text-white/40">{label}</p>
            </div>
          ))}
        </div>
      </div>

    </section>
  );
}