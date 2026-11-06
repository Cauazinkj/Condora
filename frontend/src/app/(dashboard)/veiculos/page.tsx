"use client";

import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Car, Loader2, Pencil, Plus, Trash2, X } from "lucide-react";
import { toast } from "sonner";
import { residentsService, veiculosService } from "@/services";
import { formatApiError } from "@/lib/format-api-error";
import type { Veiculo, VeiculoCreate } from "@/types";

const VAZIO = { morador_public_id: "", placa: "", modelo: "", cor: "", tag_rfid: "" };

export default function VeiculosPage() {
  const [aberto, setAberto] = useState(false);
  const [editando, setEditando] = useState<Veiculo | null>(null);
  const [form, setForm] = useState(VAZIO);
  const queryClient = useQueryClient();

  const { data: veiculos = [], isLoading } = useQuery({
    queryKey: ["veiculos"],
    queryFn: () => veiculosService.list(),
  });

  const { data: moradores = [] } = useQuery({
    queryKey: ["moradores"],
    queryFn: () => residentsService.list(),
    enabled: aberto && !editando,
  });

  const salvar = useMutation({
    mutationFn: async () => {
      const tag = form.tag_rfid.trim();
      const payload: VeiculoCreate = {
        morador_public_id: form.morador_public_id,
        placa: form.placa.trim(),
        modelo: form.modelo.trim(),
        cor: form.cor.trim(),
        tag_rfid: tag || null,
      };
      if (editando) {
        return veiculosService.update(editando.public_id, {
          placa: payload.placa,
          modelo: payload.modelo,
          cor: payload.cor,
          tag_rfid: payload.tag_rfid,
        });
      }
      return veiculosService.create(payload);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["veiculos"] });
      toast.success(editando ? "Veículo atualizado" : "Veículo cadastrado");
      fechar();
    },
    onError: (err: unknown) => {
      toast.error(formatApiError(err, "Erro ao salvar veículo"));
    },
  });

  const desativar = useMutation({
    mutationFn: (publicId: string) => veiculosService.deactivate(publicId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["veiculos"] });
      toast.success("Veículo desativado");
    },
    onError: (err: unknown) => {
      toast.error(formatApiError(err, "Erro ao desativar veículo"));
    },
  });

  const abrirNovo = () => {
    setEditando(null);
    setForm(VAZIO);
    setAberto(true);
  };

  const abrirEdicao = (veiculo: Veiculo) => {
    setEditando(veiculo);
    setForm({
      morador_public_id: veiculo.morador_public_id,
      placa: veiculo.placa,
      modelo: veiculo.modelo,
      cor: veiculo.cor,
      tag_rfid: veiculo.tag_rfid ?? "",
    });
    setAberto(true);
  };

  const fechar = () => {
    setAberto(false);
    setEditando(null);
    setForm(VAZIO);
  };

  const enviar = (event: React.FormEvent) => {
    event.preventDefault();
    if (!editando && !form.morador_public_id) {
      toast.error("Selecione o morador");
      return;
    }
    salvar.mutate();
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Veículos</h1>
          <p className="text-sm text-gray-500 mt-1">{veiculos.length} cadastrado(s)</p>
        </div>
        <button type="button" onClick={abrirNovo} className="btn-primary flex items-center gap-2">
          <Plus className="w-4 h-4" />
          Novo veículo
        </button>
      </div>

      <div className="card p-0 overflow-hidden">
        {isLoading ? (
          <div className="flex justify-center py-12">
            <Loader2 className="w-6 h-6 animate-spin text-gray-400" />
          </div>
        ) : veiculos.length === 0 ? (
          <div className="text-center py-12 text-gray-400 text-sm">Nenhum veículo cadastrado.</div>
        ) : (
          <table className="w-full text-sm">
            <thead className="bg-gray-50 border-b border-gray-200">
              <tr>
                {["Placa", "Modelo", "Cor", "TAG", "Morador", "Unidade", ""].map((coluna) => (
                  <th key={coluna || "acoes"} className="text-left px-6 py-3 text-xs font-medium text-gray-500 uppercase">
                    {coluna}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {veiculos.map((veiculo) => (
                <tr key={veiculo.public_id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 font-mono font-medium text-gray-900">{veiculo.placa}</td>
                  <td className="px-6 py-4 text-gray-700">{veiculo.modelo}</td>
                  <td className="px-6 py-4 text-gray-700">{veiculo.cor}</td>
                  <td className="px-6 py-4 text-gray-600">{veiculo.tag_rfid || "—"}</td>
                  <td className="px-6 py-4 text-gray-700">{veiculo.morador_nome}</td>
                  <td className="px-6 py-4 text-gray-600">{veiculo.unidade_resumo || "—"}</td>
                  <td className="px-6 py-4">
                    <div className="flex justify-end gap-2">
                      <button type="button" className="btn-secondary px-2 py-1" onClick={() => abrirEdicao(veiculo)} title="Editar">
                        <Pencil className="w-4 h-4" />
                      </button>
                      <button
                        type="button"
                        className="btn-secondary px-2 py-1 text-red-600"
                        title="Desativar"
                        onClick={() => {
                          if (window.confirm(`Desativar o veículo ${veiculo.placa}?`)) {
                            desativar.mutate(veiculo.public_id);
                          }
                        }}
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {aberto && (
        <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl w-full max-w-lg shadow-xl">
            <div className="flex items-center justify-between p-6 border-b">
              <h2 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
                <Car className="w-5 h-5" />
                {editando ? "Editar veículo" : "Cadastrar veículo"}
              </h2>
              <button type="button" onClick={fechar} className="text-gray-400 hover:text-gray-600">
                <X className="w-5 h-5" />
              </button>
            </div>
            <form onSubmit={enviar} className="p-6 space-y-4">
              {editando ? (
                <p className="text-sm text-gray-600">
                  Morador: <span className="font-medium text-gray-900">{editando.morador_nome}</span>
                </p>
              ) : (
                <div>
                  <label htmlFor="morador-veiculo" className="block text-sm font-medium text-gray-700 mb-1">
                    Morador
                  </label>
                  <select
                    id="morador-veiculo"
                    className="input"
                    value={form.morador_public_id}
                    onChange={(event) => setForm({ ...form, morador_public_id: event.target.value })}
                    required
                  >
                    <option value="">— Selecione —</option>
                    {moradores.map((morador) => (
                      <option key={morador.public_id} value={morador.public_id}>
                        {morador.nome}
                      </option>
                    ))}
                  </select>
                </div>
              )}
              <div className="grid grid-cols-2 gap-4">
                <Campo label="Placa" value={form.placa} onChange={(placa) => setForm({ ...form, placa })} />
                <Campo label="Cor" value={form.cor} onChange={(cor) => setForm({ ...form, cor })} />
                <Campo label="Modelo" value={form.modelo} onChange={(modelo) => setForm({ ...form, modelo })} />
                <Campo label="TAG" value={form.tag_rfid} onChange={(tag_rfid) => setForm({ ...form, tag_rfid })} opcional />
              </div>
              <div className="flex gap-3 pt-2">
                <button type="button" onClick={fechar} className="btn-secondary flex-1">
                  Cancelar
                </button>
                <button type="submit" disabled={salvar.isPending} className="btn-primary flex-1 flex items-center justify-center gap-2">
                  {salvar.isPending && <Loader2 className="w-4 h-4 animate-spin" />}
                  {salvar.isPending ? "Salvando..." : "Salvar"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

function Campo({
  label,
  value,
  onChange,
  opcional = false,
}: {
  label: string;
  value: string;
  onChange: (valor: string) => void;
  opcional?: boolean;
}) {
  return (
    <div>
      <label className="block text-sm font-medium text-gray-700 mb-1">
        {label}
        {opcional ? " (opcional)" : ""}
      </label>
      <input className="input" value={value} required={!opcional} onChange={(event) => onChange(event.target.value)} />
    </div>
  );
}
