"use client";

import { useMemo, useState } from "react";
import Link from "next/link";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { toast } from "sonner";
import {
  Plus,
  X,
  Loader2,
  UserCheck,
  QrCode,
  Copy,
  ArrowLeft,
} from "lucide-react";
import { visitorsService, condominiosService } from "@/services";
import { formatApiError } from "@/lib/format-api-error";
import { janelaExcede24h } from "@/lib/qr-validade";
import { useAuth } from "@/hooks/useAuth";
import type { QRAccessResponse, Visitor } from "@/types";

const visitanteSchema = z.object({
  nome: z.string().min(2, "Nome muito curto"),
  cpf: z.string().length(11, "CPF deve ter 11 dígitos").regex(/^\d+$/, "Somente números"),
  telefone: z.string().optional(),
});

type VisitanteForm = z.infer<typeof visitanteSchema>;

function defaultValidade() {
  const de = new Date();
  const ate = new Date(de.getTime() + 24 * 60 * 60 * 1000);
  return {
    valido_de: de.toISOString().slice(0, 16),
    valido_ate: ate.toISOString().slice(0, 16),
  };
}

interface VisitantesPageProps {
  backHref?: string;
}

export function VisitantesPage({ backHref }: VisitantesPageProps) {
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const [showForm, setShowForm] = useState(false);
  const [qrVisitante, setQrVisitante] = useState<Visitor | null>(null);
  const [unidadeId, setUnidadeId] = useState("");
  const [validade, setValidade] = useState(defaultValidade);
  const [qrResult, setQrResult] = useState<QRAccessResponse | null>(null);

  const precisaSelecionarUnidade = !user?.unidade_public_id;
  const podeGerarQr = !!user && user.tipo !== "porteiro";

  const { data: visitantes = [], isLoading } = useQuery({
    queryKey: ["visitantes"],
    queryFn: () => visitorsService.list(),
  });

  const { data: unidades = [] } = useQuery({
    queryKey: ["unidades"],
    queryFn: () => condominiosService.listUnidades(),
    enabled: precisaSelecionarUnidade,
  });

  const unidadeDestinoId = unidadeId.trim();

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<VisitanteForm>({
    resolver: zodResolver(visitanteSchema),
  });

  const { mutate: criarVisitante, isPending: criando } = useMutation({
    mutationFn: visitorsService.create,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["visitantes"] });
      toast.success("Visitante cadastrado");
      reset();
      setShowForm(false);
    },
    onError: (err: unknown) => {
      toast.error(formatApiError(err, "Erro ao cadastrar visitante"));
    },
  });

  const { mutate: gerarQr, isPending: gerandoQr } = useMutation({
    mutationFn: (visitante: Visitor) =>
      visitorsService.generateQRCode(visitante.public_id, {
        visitante_public_id: visitante.public_id,
        ...(unidadeDestinoId ? { unidade_destino_public_id: unidadeDestinoId } : {}),
        valido_de: new Date(validade.valido_de).toISOString(),
        valido_ate: new Date(validade.valido_ate).toISOString(),
      }),
    onSuccess: (data) => {
      setQrResult(data);
      toast.success("QR Code gerado");
    },
    onError: (err: unknown) => {
      toast.error(formatApiError(err, "Erro ao gerar QR Code"));
    },
  });

  const abrirQr = (visitante: Visitor) => {
    setQrVisitante(visitante);
    setQrResult(null);
    setValidade(defaultValidade());
    if (!user?.unidade_public_id && unidades.length === 1) {
      setUnidadeId(unidades[0].public_id);
    }
  };

  const fecharQr = () => {
    setQrVisitante(null);
    setQrResult(null);
  };

  const copiarToken = async () => {
    if (!qrResult?.token_acesso) return;
    await navigator.clipboard.writeText(qrResult.token_acesso);
    toast.success("Token copiado");
  };

  const onSubmit = (data: VisitanteForm) => {
    criarVisitante({
      nome: data.nome,
      cpf: data.cpf,
      telefone: data.telefone || undefined,
    });
  };

  const titulo = useMemo(
    () => (user?.tipo === "morador" ? "Autorizar visitantes" : "Visitantes"),
    [user?.tipo]
  );

  return (
    <div>
      {backHref && (
        <Link
          href={backHref}
          className="inline-flex items-center gap-1.5 text-sm text-gray-500 hover:text-gray-800 mb-4"
        >
          <ArrowLeft className="w-4 h-4" />
          Voltar
        </Link>
      )}

      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">{titulo}</h1>
          <p className="text-sm text-gray-500 mt-1">
            Cadastre visitantes e gere QR Codes de acesso temporário
          </p>
        </div>
        <button
          type="button"
          onClick={() => setShowForm(true)}
          className="btn-primary flex items-center gap-2"
        >
          <Plus className="w-4 h-4" />
          Novo visitante
        </button>
      </div>

      <div className="card p-0 overflow-hidden">
        {isLoading ? (
          <div className="flex justify-center py-12">
            <Loader2 className="w-6 h-6 animate-spin text-gray-400" />
          </div>
        ) : visitantes.length === 0 ? (
          <div className="text-center py-12 text-gray-400 text-sm">
            Nenhum visitante cadastrado. Clique em &quot;Novo visitante&quot; para começar.
          </div>
        ) : (
          <table className="w-full text-sm">
            <thead className="bg-gray-50 border-b border-gray-200">
              <tr>
                <th className="text-left px-6 py-3 text-xs font-medium text-gray-500 uppercase">
                  Nome
                </th>
                <th className="text-left px-6 py-3 text-xs font-medium text-gray-500 uppercase">
                  CPF
                </th>
                <th className="text-left px-6 py-3 text-xs font-medium text-gray-500 uppercase">
                  Telefone
                </th>
                <th className="text-right px-6 py-3 text-xs font-medium text-gray-500 uppercase">
                  Ações
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {visitantes.map((v) => (
                <tr key={v.public_id} className="hover:bg-gray-50 transition-colors">
                  <td className="px-6 py-4">
                    <div className="flex items-center gap-3">
                      <UserCheck className="w-5 h-5 text-gray-300 shrink-0" />
                      <span className="font-medium text-gray-900">{v.nome}</span>
                    </div>
                  </td>
                  <td className="px-6 py-4 text-gray-600 font-mono">{v.cpf ?? "—"}</td>
                  <td className="px-6 py-4 text-gray-600">{v.telefone ?? "—"}</td>
                  <td className="px-6 py-4 text-right">
                    <button
                      type="button"
                      onClick={() => abrirQr(v)}
                      disabled={!podeGerarQr}
                      className="inline-flex items-center gap-1.5 text-sm font-medium text-brand-600 hover:text-brand-800 disabled:opacity-40 disabled:cursor-not-allowed"
                    >
                      <QrCode className="w-4 h-4" />
                      Gerar QR
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {showForm && (
        <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl w-full max-w-md shadow-xl">
            <div className="flex items-center justify-between p-6 border-b">
              <h2 className="text-lg font-semibold text-gray-900">Novo visitante</h2>
              <button
                type="button"
                onClick={() => {
                  setShowForm(false);
                  reset();
                }}
                className="text-gray-400 hover:text-gray-600"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
            <form onSubmit={handleSubmit(onSubmit)} className="p-6 space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Nome</label>
                <input {...register("nome")} className="input" placeholder="Nome completo" />
                {errors.nome && (
                  <p className="text-xs text-red-500 mt-1">{errors.nome.message}</p>
                )}
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  CPF
                </label>
                <input
                  {...register("cpf")}
                  className="input font-mono"
                  placeholder="00000000000"
                  maxLength={11}
                />
                {errors.cpf && (
                  <p className="text-xs text-red-500 mt-1">{errors.cpf.message}</p>
                )}
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Telefone (opcional)
                </label>
                <input {...register("telefone")} className="input" placeholder="(11) 99999-9999" />
              </div>
              <div className="flex gap-3 pt-2">
                <button
                  type="button"
                  onClick={() => {
                    setShowForm(false);
                    reset();
                  }}
                  className="btn-secondary flex-1"
                >
                  Cancelar
                </button>
                <button
                  type="submit"
                  disabled={criando}
                  className="btn-primary flex-1 flex items-center justify-center gap-2"
                >
                  {criando ? <Loader2 className="w-4 h-4 animate-spin" /> : null}
                  {criando ? "Salvando..." : "Cadastrar"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {qrVisitante && (
        <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl w-full max-w-md shadow-xl max-h-[90vh] overflow-y-auto">
            <div className="flex items-center justify-between p-6 border-b">
              <div>
                <h2 className="text-lg font-semibold text-gray-900">QR de acesso</h2>
                <p className="text-sm text-gray-500">{qrVisitante.nome}</p>
              </div>
              <button type="button" onClick={fecharQr} className="text-gray-400 hover:text-gray-600">
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="p-6 space-y-4">
              {!qrResult ? (
                <>
                  {precisaSelecionarUnidade && (
                    <div>
                      <label htmlFor="unidade-qr" className="block text-sm font-medium text-gray-700 mb-1">
                        Unidade de destino (opcional)
                      </label>
                      <select
                        id="unidade-qr"
                        value={unidadeId}
                        onChange={(e) => setUnidadeId(e.target.value)}
                        className="input w-full"
                      >
                        <option value="">— Sem unidade —</option>
                        {unidades.map((u) => (
                          <option key={u.public_id} value={u.public_id}>
                            {u.bloco_nome} · Apt {u.numero}
                          </option>
                        ))}
                      </select>
                    </div>
                  )}
                  <div className="grid grid-cols-2 gap-3">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">Válido de</label>
                      <input
                        type="datetime-local"
                        value={validade.valido_de}
                        onChange={(e) =>
                          setValidade((v) => ({ ...v, valido_de: e.target.value }))
                        }
                        className="input"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">Válido até</label>
                      <input
                        type="datetime-local"
                        value={validade.valido_ate}
                        onChange={(e) =>
                          setValidade((v) => ({ ...v, valido_ate: e.target.value }))
                        }
                        className="input"
                      />
                    </div>
                  </div>
                  <button
                    type="button"
                    onClick={() => {
                      if (janelaExcede24h(validade.valido_de, validade.valido_ate)) {
                        toast.error("A validade do QR não pode passar de 24 horas");
                        return;
                      }
                      gerarQr(qrVisitante);
                    }}
                    disabled={gerandoQr}
                    className="btn-primary w-full flex items-center justify-center gap-2"
                  >
                    {gerandoQr ? <Loader2 className="w-4 h-4 animate-spin" /> : <QrCode className="w-4 h-4" />}
                    {gerandoQr ? "Gerando..." : "Gerar QR Code"}
                  </button>
                </>
              ) : (
                <div className="space-y-4 text-center">
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img
                    src={`data:image/png;base64,${qrResult.imagem_qr_base64}`}
                    alt={`QR Code para ${qrVisitante.nome}`}
                    className="mx-auto w-48 h-48 rounded-lg border border-gray-200"
                  />
                  <p className="text-sm text-gray-600">
                    Mostre este QR na portaria ou envie o token abaixo.
                  </p>
                  <div className="flex items-center gap-2 rounded-lg bg-gray-50 border border-gray-200 p-3">
                    <code className="flex-1 text-xs font-mono text-gray-700 truncate text-left">
                      {qrResult.token_acesso}
                    </code>
                    <button
                      type="button"
                      onClick={copiarToken}
                      className="shrink-0 p-2 text-gray-500 hover:text-brand-600"
                      title="Copiar token"
                    >
                      <Copy className="w-4 h-4" />
                    </button>
                  </div>
                  <button type="button" onClick={fecharQr} className="btn-secondary w-full">
                    Fechar
                  </button>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
