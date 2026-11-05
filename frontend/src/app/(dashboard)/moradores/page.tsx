"use client";
import { useMemo, useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { toast } from "sonner";
import { Plus, Search, X, Loader2, UserCircle } from "lucide-react";
import { residentsService, condominiosService } from "@/services";
import { formatApiError } from "@/lib/format-api-error";
import type { ResidentCreate } from "@/types";

type TipoUsuario = "morador" | "sindico" | "porteiro" | "gestor";

const VINCULO_POR_CONDOMINIO: Partial<Record<TipoUsuario, string>> = {
  porteiro: "O porteiro é vinculado ao condomínio (sem apartamento).",
  gestor: "O gestor opera o condomínio e não tem apartamento.",
};

const vinculadoAoCondominio = (tipo: TipoUsuario) => tipo in VINCULO_POR_CONDOMINIO;

const moradorSchema = z
  .object({
    nome: z.string().min(3, "Nome muito curto"),
    cpf: z.string().length(11, "CPF deve ter 11 dígitos").regex(/^\d+$/, "Somente números"),
    email: z.string().email("E-mail inválido"),
    telefone: z.string().optional(),
    password: z.string().min(6, "Mínimo 6 caracteres"),
    unidade_public_id: z.string().optional(),
    condominio_public_id: z.string().optional(),
  })
  .superRefine((data, ctx) => {
    // validação de tipo feita no submit com tipoUsuario
  });

type FormFields = z.infer<typeof moradorSchema>;

function buildMoradorPayload(
  data: FormFields,
  tipo: TipoUsuario,
): ResidentCreate {
  const payload: ResidentCreate = {
    nome: data.nome,
    cpf: data.cpf,
    email: data.email,
    password: data.password,
    tipo,
  };

  if (data.telefone?.trim()) {
    payload.telefone = data.telefone.trim();
  }

  if (vinculadoAoCondominio(tipo)) {
    payload.condominio_public_id = data.condominio_public_id!.trim();
  } else {
    payload.unidade_public_id = data.unidade_public_id!.trim();
  }

  return payload;
}

export default function MoradoresPage() {
  const [showForm, setShowForm] = useState(false);
  const [busca, setBusca] = useState("");
  const [tipoUsuario, setTipoUsuario] = useState<TipoUsuario>("morador");
  const [condominioId, setCondominioId] = useState("");
  const [unidadeId, setUnidadeId] = useState("");
  const queryClient = useQueryClient();

  const { data: moradores = [], isLoading } = useQuery({
    queryKey: ["moradores", busca],
    queryFn: () => residentsService.list({ busca }),
  });

  const { data: unidades = [] } = useQuery({
    queryKey: ["unidades"],
    queryFn: () => condominiosService.listUnidades(),
  });

  const { data: condominios = [], isLoading: loadingCondominios } = useQuery({
    queryKey: ["condominios"],
    queryFn: () => condominiosService.list(),
  });

  const condominioOptions = useMemo(() => {
    if (condominios.length > 0) {
      return condominios.map((c) => ({ id: c.public_id, nome: c.nome }));
    }
    const map = new Map<string, string>();
    unidades.forEach((u) => map.set(u.condominio_public_id, u.condominio_nome));
    return Array.from(map.entries()).map(([id, nome]) => ({ id, nome }));
  }, [condominios, unidades]);

  const abrirFormulario = () => {
    setTipoUsuario("morador");
    setCondominioId(condominioOptions.length === 1 ? condominioOptions[0].id : "");
    setUnidadeId("");
    reset();
    setShowForm(true);
  };

  const fecharFormulario = () => {
    setShowForm(false);
    setTipoUsuario("morador");
    setCondominioId("");
    setUnidadeId("");
    reset();
  };

  const { mutate: criarMorador, isPending } = useMutation({
    mutationFn: (data: ResidentCreate) => residentsService.create(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["moradores"] });
      toast.success("Cadastro realizado com sucesso!");
      fecharFormulario();
    },
    onError: (err: unknown) => {
      toast.error(formatApiError(err, "Erro ao cadastrar morador"));
    },
  });

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<FormFields>({
    resolver: zodResolver(moradorSchema),
  });

  const onSubmit = (data: FormFields) => {
    if (vinculadoAoCondominio(tipoUsuario)) {
      if (!condominioId.trim()) {
        toast.error(`Selecione um condomínio para o ${tipoUsuario}`);
        return;
      }
      criarMorador(buildMoradorPayload({ ...data, condominio_public_id: condominioId }, tipoUsuario));
      return;
    }

    if (!unidadeId.trim()) {
      toast.error("Selecione uma unidade");
      return;
    }
    criarMorador(buildMoradorPayload({ ...data, unidade_public_id: unidadeId }, tipoUsuario));
  };

  const handleTipoChange = (novoTipo: TipoUsuario) => {
    setTipoUsuario(novoTipo);
    if (vinculadoAoCondominio(novoTipo)) {
      setUnidadeId("");
      if (condominioOptions.length === 1) {
        setCondominioId(condominioOptions[0].id);
      } else {
        setCondominioId("");
      }
    } else {
      setCondominioId("");
    }
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Moradores</h1>
          <p className="text-sm text-gray-500 mt-1">{moradores.length} cadastrado(s)</p>
        </div>
        <button type="button" onClick={abrirFormulario} className="btn-primary flex items-center gap-2">
          <Plus className="w-4 h-4" />
          Novo morador
        </button>
      </div>

      <div className="relative mb-5 max-w-sm">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
        <input
          placeholder="Buscar por nome ou CPF..."
          value={busca}
          onChange={(e) => setBusca(e.target.value)}
          className="input pl-9"
        />
      </div>

      <div className="card p-0 overflow-hidden">
        {isLoading ? (
          <div className="flex justify-center py-12">
            <Loader2 className="w-6 h-6 animate-spin text-gray-400" />
          </div>
        ) : moradores.length === 0 ? (
          <div className="text-center py-12 text-gray-400 text-sm">Nenhum morador encontrado.</div>
        ) : (
          <table className="w-full text-sm">
            <thead className="bg-gray-50 border-b border-gray-200">
              <tr>
                <th className="text-left px-6 py-3 text-xs font-medium text-gray-500 uppercase">Nome</th>
                <th className="text-left px-6 py-3 text-xs font-medium text-gray-500 uppercase">CPF</th>
                <th className="text-left px-6 py-3 text-xs font-medium text-gray-500 uppercase">E-mail</th>
                <th className="text-left px-6 py-3 text-xs font-medium text-gray-500 uppercase">Tipo</th>
                <th className="text-left px-6 py-3 text-xs font-medium text-gray-500 uppercase">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {moradores.map((m) => (
                <tr key={m.public_id} className="hover:bg-gray-50 transition-colors">
                  <td className="px-6 py-4">
                    <div className="flex items-center gap-3">
                      <UserCircle className="w-5 h-5 text-gray-300 shrink-0" />
                      <span className="font-medium text-gray-900">{m.nome}</span>
                    </div>
                  </td>
                  <td className="px-6 py-4 text-gray-600 font-mono">{m.cpf}</td>
                  <td className="px-6 py-4 text-gray-600">{m.email}</td>
                  <td className="px-6 py-4">
                    <span className="capitalize bg-brand-50 text-brand-700 text-xs font-medium px-2 py-0.5 rounded-full">
                      {m.tipo}
                    </span>
                  </td>
                  <td className="px-6 py-4">
                    <span
                      className={`text-xs font-medium px-2 py-0.5 rounded-full ${m.ativo ? "bg-green-50 text-green-700" : "bg-red-50 text-red-700"}`}
                    >
                      {m.ativo ? "Ativo" : "Inativo"}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {showForm && (
        <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl w-full max-w-lg shadow-xl max-h-[90vh] overflow-y-auto">
            <div className="flex items-center justify-between p-6 border-b">
              <h2 className="text-lg font-semibold text-gray-900">Cadastrar usuário</h2>
              <button type="button" onClick={fecharFormulario} className="text-gray-400 hover:text-gray-600">
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleSubmit(onSubmit)} className="p-6 space-y-4">
              {/* Tipo — state local, não depende do react-hook-form */}
              <div>
                <label htmlFor="tipo-usuario" className="block text-sm font-medium text-gray-700 mb-1">
                  Tipo de usuário
                </label>
                <select
                  id="tipo-usuario"
                  value={tipoUsuario}
                  onChange={(e) => handleTipoChange(e.target.value as TipoUsuario)}
                  className="input"
                >
                  <option value="morador">Morador</option>
                  <option value="sindico">Síndico</option>
                  <option value="porteiro">Porteiro</option>
                  <option value="gestor">Gestor</option>
                </select>
              </div>

              {/* Vínculo — sempre visível, muda conforme tipo */}
              <div className="rounded-lg border-2 border-indigo-100 bg-indigo-50/50 p-4">
                {vinculadoAoCondominio(tipoUsuario) ? (
                  <div>
                    <label htmlFor="condominio-select" className="block text-sm font-semibold text-gray-900 mb-1">
                      Condomínio
                    </label>
                    <p className="text-xs text-gray-600 mb-3">{VINCULO_POR_CONDOMINIO[tipoUsuario]}</p>
                    {loadingCondominios ? (
                      <p className="text-sm text-gray-500 flex items-center gap-2">
                        <Loader2 className="w-4 h-4 animate-spin" />
                        Carregando condomínios...
                      </p>
                    ) : condominioOptions.length === 0 ? (
                      <p className="text-sm text-amber-700 bg-amber-50 border border-amber-200 rounded-lg p-3">
                        Nenhum condomínio cadastrado. Vá em <strong>Condomínios</strong> no menu e cadastre um primeiro.
                      </p>
                    ) : (
                      <select
                        id="condominio-select"
                        value={condominioId}
                        onChange={(e) => setCondominioId(e.target.value)}
                        className="input bg-white w-full"
                        required
                      >
                        <option value="">— Selecione o condomínio —</option>
                        {condominioOptions.map((c) => (
                          <option key={c.id} value={c.id}>
                            {c.nome}
                          </option>
                        ))}
                      </select>
                    )}
                  </div>
                ) : (
                  <div>
                    <label htmlFor="unidade-select" className="block text-sm font-semibold text-gray-900 mb-1">
                      Unidade / Apartamento
                    </label>
                    {unidades.length === 0 ? (
                      <p className="text-sm text-amber-700 bg-amber-50 border border-amber-200 rounded-lg p-3">
                        Nenhuma unidade cadastrada. Cadastre em <strong>Condomínios</strong> primeiro.
                      </p>
                    ) : (
                      <select
                        id="unidade-select"
                        value={unidadeId}
                        onChange={(e) => setUnidadeId(e.target.value)}
                        className="input bg-white w-full"
                        required
                      >
                        <option value="">— Selecione a unidade —</option>
                        {unidades.map((u) => (
                          <option key={u.public_id} value={u.public_id}>
                            {u.condominio_nome} · {u.bloco_nome} · Apt {u.numero}
                          </option>
                        ))}
                      </select>
                    )}
                  </div>
                )}
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div className="col-span-2">
                  <label className="block text-sm font-medium text-gray-700 mb-1">Nome completo</label>
                  <input {...register("nome")} className="input" placeholder="João da Silva" />
                  {errors.nome && <p className="text-xs text-red-500 mt-1">{errors.nome.message}</p>}
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">CPF</label>
                  <input {...register("cpf")} className="input" placeholder="00000000000" maxLength={11} />
                  {errors.cpf && <p className="text-xs text-red-500 mt-1">{errors.cpf.message}</p>}
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Telefone</label>
                  <input {...register("telefone")} className="input" placeholder="(11) 99999-9999" />
                </div>
                <div className="col-span-2">
                  <label className="block text-sm font-medium text-gray-700 mb-1">E-mail</label>
                  <input {...register("email")} type="email" className="input" placeholder="joao@email.com" />
                  {errors.email && <p className="text-xs text-red-500 mt-1">{errors.email.message}</p>}
                </div>
                <div className="col-span-2">
                  <label className="block text-sm font-medium text-gray-700 mb-1">Senha inicial</label>
                  <input {...register("password")} type="password" className="input" />
                  {errors.password && <p className="text-xs text-red-500 mt-1">{errors.password.message}</p>}
                </div>
              </div>

              <div className="flex gap-3 pt-2">
                <button type="button" onClick={fecharFormulario} className="btn-secondary flex-1">
                  Cancelar
                </button>
                <button
                  type="submit"
                  disabled={isPending}
                  className="btn-primary flex-1 flex items-center justify-center gap-2"
                >
                  {isPending ? <Loader2 className="w-4 h-4 animate-spin" /> : null}
                  {isPending ? "Salvando..." : "Cadastrar"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
