"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { toast } from "sonner";
import { Building2, Plus, Loader2, Home } from "lucide-react";
import { useAuth } from "@/hooks/useAuth";
import { condominiosService } from "@/services";
import type { BlocoWithUnidades, Condominio } from "@/types";

const onboardSchema = z.object({
  nome: z.string().min(3, "Nome muito curto"),
  cnpj: z.string().min(14, "CNPJ inválido"),
  endereco: z.string().min(5, "Endereço obrigatório"),
  cidade: z.string().min(2, "Cidade obrigatória"),
  estado: z.string().length(2, "Use sigla de 2 letras"),
  cep: z.string().min(8, "CEP inválido"),
  bloco_nome: z.string().min(1, "Nome do bloco obrigatório"),
  bloco_andares: z.coerce.number().min(1, "Mínimo 1 andar"),
  unidade_numero: z.string().min(1, "Número da unidade obrigatório"),
  unidade_andar: z.coerce.number().min(0, "Andar inválido"),
});

type OnboardForm = z.infer<typeof onboardSchema>;

const unidadeSchema = z.object({
  numero: z.string().min(1, "Número obrigatório"),
  andar: z.coerce.number().min(0),
  tipo: z.string().default("apartamento"),
});

type UnidadeForm = z.infer<typeof unidadeSchema>;

function CondominioDetalhes({ condominio }: { condominio: Condominio }) {
  const queryClient = useQueryClient();
  const [addingToBloco, setAddingToBloco] = useState<string | null>(null);

  const { data: blocos = [], isLoading } = useQuery({
    queryKey: ["blocos", condominio.public_id],
    queryFn: () => condominiosService.listBlocos(condominio.public_id),
  });

  const { mutate: criarUnidade, isPending } = useMutation({
    mutationFn: ({ blocoId, data }: { blocoId: string; data: UnidadeForm }) =>
      condominiosService.createUnidade(blocoId, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["blocos", condominio.public_id] });
      queryClient.invalidateQueries({ queryKey: ["unidades"] });
      toast.success("Unidade cadastrada!");
      setAddingToBloco(null);
      reset();
    },
    onError: (err: { response?: { data?: { detail?: string } } }) => {
      toast.error(err?.response?.data?.detail ?? "Erro ao cadastrar unidade");
    },
  });

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<UnidadeForm>({
    resolver: zodResolver(unidadeSchema),
    defaultValues: { tipo: "apartamento", andar: 1 },
  });

  return (
    <div className="border-t border-gray-100 px-6 py-4 bg-gray-50/50">
      {isLoading ? (
        <div className="flex justify-center py-4">
          <Loader2 className="w-5 h-5 animate-spin text-gray-400" />
        </div>
      ) : blocos.length === 0 ? (
        <p className="text-sm text-gray-500">Nenhum bloco cadastrado.</p>
      ) : (
        <div className="space-y-4">
          {blocos.map((bloco: BlocoWithUnidades) => (
            <div key={bloco.public_id} className="bg-white rounded-lg border border-gray-200 p-4">
              <div className="flex items-center justify-between mb-3">
                <h4 className="font-medium text-gray-900">{bloco.nome}</h4>
                <button
                  type="button"
                  onClick={() => setAddingToBloco(addingToBloco === bloco.public_id ? null : bloco.public_id)}
                  className="text-xs text-indigo-600 hover:text-indigo-800 flex items-center gap-1"
                >
                  <Plus className="w-3 h-3" />
                  Nova unidade
                </button>
              </div>

              {bloco.unidades.length === 0 ? (
                <p className="text-xs text-gray-400">Sem unidades</p>
              ) : (
                <ul className="flex flex-wrap gap-2">
                  {bloco.unidades.map((u) => (
                    <li
                      key={u.public_id}
                      className="text-xs bg-gray-100 text-gray-700 px-2 py-1 rounded-md flex items-center gap-1"
                    >
                      <Home className="w-3 h-3" />
                      {u.numero} · {u.andar}º andar
                    </li>
                  ))}
                </ul>
              )}

              {addingToBloco === bloco.public_id && (
                <form
                  onSubmit={handleSubmit((d) => criarUnidade({ blocoId: bloco.public_id, data: d }))}
                  className="mt-4 pt-4 border-t border-gray-100 grid grid-cols-3 gap-3 items-end"
                >
                  <div>
                    <label className="block text-xs font-medium text-gray-600 mb-1">Número</label>
                    <input {...register("numero")} className="input text-sm" placeholder="102" />
                    {errors.numero && (
                      <p className="text-xs text-red-500 mt-1">{errors.numero.message}</p>
                    )}
                  </div>
                  <div>
                    <label className="block text-xs font-medium text-gray-600 mb-1">Andar</label>
                    <input {...register("andar")} type="number" className="input text-sm" />
                  </div>
                  <button
                    type="submit"
                    disabled={isPending}
                    className="btn-primary text-sm py-2 flex items-center justify-center gap-2"
                  >
                    {isPending ? <Loader2 className="w-4 h-4 animate-spin" /> : "Adicionar"}
                  </button>
                </form>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default function AdminCondominiosPage() {
  const { user, isChecking } = useAuth();
  const queryClient = useQueryClient();
  const [expandedId, setExpandedId] = useState<string | null>(null);
  const [showOnboard, setShowOnboard] = useState(false);

  const { data: condominios = [], isLoading, isError, error } = useQuery({
    queryKey: ["condominios"],
    queryFn: () => condominiosService.list(),
  });

  const { mutate: onboard, isPending } = useMutation({
    mutationFn: (data: OnboardForm) =>
      condominiosService.onboard({
        condominio: {
          nome: data.nome,
          cnpj: data.cnpj,
          endereco: data.endereco,
          cidade: data.cidade,
          estado: data.estado.toUpperCase(),
          cep: data.cep,
        },
        bloco_nome: data.bloco_nome,
        bloco_andares: data.bloco_andares,
        unidade_numero: data.unidade_numero,
        unidade_andar: data.unidade_andar,
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["condominios"] });
      queryClient.invalidateQueries({ queryKey: ["unidades"] });
      toast.success("Condomínio cadastrado com sucesso!");
      setShowOnboard(false);
      reset();
    },
    onError: (err: { response?: { data?: { detail?: string } } }) => {
      toast.error(err?.response?.data?.detail ?? "Erro ao cadastrar condomínio");
    },
  });

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<OnboardForm>({
    resolver: zodResolver(onboardSchema),
    defaultValues: {
      bloco_nome: "Bloco A",
      bloco_andares: 1,
      unidade_andar: 1,
    },
  });

  return (
    <div>
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between mb-6">
        <div className="flex items-center gap-3">
          <Building2 className="w-7 h-7 text-indigo-600" />
          <div>
            <h1 className="text-2xl font-semibold text-gray-900">Condomínios</h1>
            <p className="text-gray-500 text-sm">
              {isChecking ? "Carregando..." : `Painel administrativo — ${user?.nome ?? "Admin"}`}
            </p>
          </div>
        </div>
        <button
          type="button"
          onClick={() => setShowOnboard(true)}
          className="btn-primary flex items-center justify-center gap-2 shrink-0 w-full sm:w-auto"
        >
          <Plus className="w-4 h-4" />
          Novo condomínio
        </button>
      </div>

      <div className="card p-0 overflow-hidden">
        {isLoading || isChecking ? (
          <div className="flex justify-center py-12">
            <Loader2 className="w-6 h-6 animate-spin text-gray-400" />
          </div>
        ) : isError ? (
          <div className="text-center py-12 px-6">
            <p className="text-red-600 text-sm">Erro ao carregar condomínios.</p>
            <p className="text-gray-400 text-xs mt-1">
              {(error as { response?: { data?: { detail?: string } } })?.response?.data?.detail ??
                "Verifique se o backend está rodando."}
            </p>
          </div>
        ) : condominios.length === 0 ? (
          <div className="text-center py-12 px-6">
            <p className="text-gray-600 text-sm">Nenhum condomínio cadastrado.</p>
            <p className="text-gray-400 text-sm mt-1">
              Cadastre o primeiro condomínio com bloco e apartamento inicial.
            </p>
            <button
              type="button"
              onClick={() => setShowOnboard(true)}
              className="btn-primary inline-flex items-center gap-2 mt-6"
            >
              <Plus className="w-4 h-4" />
              Cadastrar condomínio
            </button>
          </div>
        ) : (
          <ul className="divide-y divide-gray-100">
            {condominios.map((c) => (
              <li key={c.public_id}>
                <button
                  type="button"
                  onClick={() => setExpandedId(expandedId === c.public_id ? null : c.public_id)}
                  className="w-full text-left px-6 py-4 hover:bg-gray-50 transition-colors flex items-center justify-between"
                >
                  <div>
                    <p className="font-medium text-gray-900">{c.nome}</p>
                    <p className="text-xs text-gray-500 mt-0.5">
                      {c.cidade}/{c.estado} · CNPJ {c.cnpj}
                    </p>
                  </div>
                  <span className="text-xs text-gray-400">
                    {expandedId === c.public_id ? "Recolher" : "Ver blocos"}
                  </span>
                </button>
                {expandedId === c.public_id && <CondominioDetalhes condominio={c} />}
              </li>
            ))}
          </ul>
        )}
      </div>

      {showOnboard && (
        <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl w-full max-w-lg shadow-xl max-h-[90vh] overflow-y-auto">
            <div className="p-6 border-b">
              <h2 className="text-lg font-semibold text-gray-900">Cadastrar condomínio</h2>
              <p className="text-sm text-gray-500 mt-1">
                Cria condomínio, bloco inicial e primeira unidade (apartamento).
              </p>
            </div>

            <form onSubmit={handleSubmit((d) => onboard(d))} className="p-6 space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div className="col-span-2">
                  <label className="block text-sm font-medium text-gray-700 mb-1">Nome</label>
                  <input {...register("nome")} className="input" placeholder="Residencial Condora" />
                  {errors.nome && <p className="text-xs text-red-500 mt-1">{errors.nome.message}</p>}
                </div>
                <div className="col-span-2">
                  <label className="block text-sm font-medium text-gray-700 mb-1">CNPJ</label>
                  <input {...register("cnpj")} className="input" placeholder="00.000.000/0001-00" />
                  {errors.cnpj && <p className="text-xs text-red-500 mt-1">{errors.cnpj.message}</p>}
                </div>
                <div className="col-span-2">
                  <label className="block text-sm font-medium text-gray-700 mb-1">Endereço</label>
                  <input {...register("endereco")} className="input" placeholder="Rua Exemplo, 100" />
                  {errors.endereco && (
                    <p className="text-xs text-red-500 mt-1">{errors.endereco.message}</p>
                  )}
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Cidade</label>
                  <input {...register("cidade")} className="input" />
                  {errors.cidade && <p className="text-xs text-red-500 mt-1">{errors.cidade.message}</p>}
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Estado</label>
                  <input {...register("estado")} className="input" placeholder="SP" maxLength={2} />
                  {errors.estado && <p className="text-xs text-red-500 mt-1">{errors.estado.message}</p>}
                </div>
                <div className="col-span-2">
                  <label className="block text-sm font-medium text-gray-700 mb-1">CEP</label>
                  <input {...register("cep")} className="input" placeholder="00000-000" />
                  {errors.cep && <p className="text-xs text-red-500 mt-1">{errors.cep.message}</p>}
                </div>
              </div>

              <div className="border-t pt-4">
                <p className="text-sm font-medium text-gray-700 mb-3">Bloco e primeira unidade</p>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Bloco</label>
                    <input {...register("bloco_nome")} className="input" />
                    {errors.bloco_nome && (
                      <p className="text-xs text-red-500 mt-1">{errors.bloco_nome.message}</p>
                    )}
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Total de andares</label>
                    <input {...register("bloco_andares")} type="number" className="input" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Nº apartamento</label>
                    <input {...register("unidade_numero")} className="input" placeholder="101" />
                    {errors.unidade_numero && (
                      <p className="text-xs text-red-500 mt-1">{errors.unidade_numero.message}</p>
                    )}
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Andar</label>
                    <input {...register("unidade_andar")} type="number" className="input" />
                  </div>
                </div>
              </div>

              <div className="flex gap-3 pt-2">
                <button
                  type="button"
                  onClick={() => setShowOnboard(false)}
                  className="btn-secondary flex-1"
                >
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
