"use client";
import { useState } from "react";
import { Mail, Phone } from "lucide-react";
import { toast } from "sonner";

export function ContactSection() {
  const [form, setForm] = useState({ nome: "", condominio: "", whatsapp: "" });
  const [sending, setSending] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSending(true);
    // Por enquanto simula envio — aqui você integrará com backend depois
    await new Promise((r) => setTimeout(r, 1000));
    toast.success("Solicitação enviada! Entraremos em contato em breve.");
    setForm({ nome: "", condominio: "", whatsapp: "" });
    setSending(false);
  };

  return (
    <section id="contato" className="px-6 py-20 bg-white">
      <div className="max-w-7xl mx-auto grid grid-cols-1 md:grid-cols-2 gap-16 items-start">
        {/* Formulário */}
        <div>
          <p className="text-xs font-semibold text-blue-600 uppercase tracking-widest mb-2.5">
            Contato
          </p>
          <h2 className="text-2xl font-semibold text-gray-900 mb-2">
            Solicite uma demonstração
          </h2>
          <p className="text-sm text-gray-500 leading-relaxed mb-8">
            Preencha o formulário e nossa equipe entrará em contato para
            apresentar a plataforma.
          </p>

          <form onSubmit={handleSubmit} className="flex flex-col gap-4">
            {[
              { field: "nome",       label: "Nome completo",     placeholder: "João da Silva"            },
              { field: "condominio", label: "Condomínio",        placeholder: "Residencial das Flores"   },
              { field: "whatsapp",   label: "WhatsApp",          placeholder: "(11) 99999-9999"          },
            ].map(({ field, label, placeholder }) => (
              <div key={field}>
                <label className="block text-sm text-gray-600 mb-1.5">{label}</label>
                <input
                  value={form[field as keyof typeof form]}
                  onChange={(e) => setForm((f) => ({ ...f, [field]: e.target.value }))}
                  placeholder={placeholder}
                  required
                  className="input"
                />
              </div>
            ))}

            <button
              type="submit"
              disabled={sending}
              className="btn-primary w-full mt-2"
            >
              {sending ? "Enviando..." : "Solicitar demonstração"}
            </button>
          </form>
        </div>

        {/* Informações de contato */}
        <div className="pt-16">
          <h3 className="text-xl font-semibold text-gray-900 mb-2">
            Fale com a nossa equipe
          </h3>
          <p className="text-sm text-gray-500 mb-8">Respondemos em até 24h úteis.</p>

          {[
            { icon: Mail,  title: "E-mail",   value: "software.condora@outlook.com" },
            { icon: Phone, title: "WhatsApp", value: "Disponível em breve"          },
          ].map(({ icon: Icon, title, value }) => (
            <div key={title} className="flex items-start gap-3.5 mb-6">
              <div className="w-9 h-9 bg-blue-50 rounded-lg flex items-center justify-center shrink-0">
                <Icon className="w-4 h-4 text-blue-600" />
              </div>
              <div>
                <p className="text-sm font-semibold text-gray-900 mb-0.5">{title}</p>
                <p className="text-sm text-gray-500">{value}</p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}