"use client";
import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { toast } from "sonner";
import { Plus, Search, X, Loader2, UserCircle } from "lucide-react";
import { residentsService } from "@/services";
import type { ResidentCreate } from "@/types";

const moradorSchema = z.object({
  nome: z.string().min(3, "Nome muito curto"),
  cpf: z.string().length(11, "CPF deve ter 11 dígitos").regex(/^\d+$/, "Somente números"),
  email: z.string().email("E-mail inválido"),
  telefone: z.string().optional(),
  password: z.string().min(6, "Mínimo 6 caracteres"),
  unidade_id: z.string().uuid("ID de unidade inválido"),
  tipo: z.enum(["morador", "sindico", "porteiro"]),
});

type FormData = z.infer<typeof moradorSchema>;

export default function MoradoresPage() {
  const [showForm, setShowForm] = useState(false);
  const [busca, setBusca] = useState("");
  const queryClient = useQueryClient();

  const { data: moradores = [], isLoading } = useQuery({
    queryKey: ["moradores", busca],
    queryFn: () => residentsService.list({ busca }),
  });

  const { mutate: criarMorador, isPending } = useMutation({
    mutationFn: (data: ResidentCreate) => residentsService.create(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["moradores"] });
      toast.success("Morador cadastrado com sucesso!");
      setShowForm(false);
      reset();
    },
    onError: (err: any) => {
      toast.error(err?.response?.data?.detail ?? "Erro ao cadastrar morador");
    },
  });

  const { register, handleSubmit, reset, formState: { errors } } = useForm<FormData>({
    resolver: zodResolver(moradorSchema),
    defaultValues: { tipo: "morador" },
  });

  return (
    <div>
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Moradores</h1>
          <p className="text-sm text-gray-500 mt-1">{moradores.length} cadastrado(s)</p>
        </div>
        <button onClick={() => setShowForm(true)} className="btn-primary flex items-center gap-2">
          <Plus className="w-4 h-4" />
          Novo morador
        </button>
      </div>

      {/* Busca */}
      <div className="relative mb-5 max-w-sm">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
        <input
          placeholder="Buscar por nome ou CPF..."
          value={busca}
          onChange={(e) => setBusca(e.target.value)}
          className="input pl-9"
        />
      </div>

      {/* Lista */}
      <div className="card p-0 overflow-hidden">
        {isLoading ? (
          <div className="flex justify-center py-12">
            <Loader2 className="w-6 h-6 animate-spin text-gray-400" />
          </div>
        ) : moradores.length === 0 ? (
          <div className="text-center py-12 text-gray-400 text-sm">
            Nenhum morador encontrado.
          </div>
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
                <tr key={m.id} className="hover:bg-gray-50 transition-colors">
                  <td className="px-6 py-4 flex items-center gap-3">
                    <UserCircle className="w-5 h-5 text-gray-300 shrink-0" />
                    <span className="font-medium text-gray-900">{m.nome}</span>
                  </td>
                  <td className="px-6 py-4 text-gray-600 font-mono">{m.cpf}</td>
                  <td className="px-6 py-4 text-gray-600">{m.email}</td>
                  <td className="px-6 py-4">
                    <span className="capitalize bg-brand-50 text-brand-700 text-xs font-medium px-2 py-0.5 rounded-full">
                      {m.tipo}
                    </span>
                  </td>
                  <td className="px-6 py-4">
                    <span className={`text-xs font-medium px-2 py-0.5 rounded-full ${m.ativo ? "bg-green-50 text-green-700" : "bg-red-50 text-red-700"}`}>
                      {m.ativo ? "Ativo" : "Inativo"}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {/* Modal de cadastro */}
      {showForm && (
        <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl w-full max-w-lg shadow-xl">
            <div className="flex items-center justify-between p-6 border-b">
              <h2 className="text-lg font-semibold text-gray-900">Cadastrar morador</h2>
              <button onClick={() => setShowForm(false)} className="text-gray-400 hover:text-gray-600">
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleSubmit((d) => criarMorador(d))} className="p-6 space-y-4">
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
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Senha inicial</label>
                  <input {...register("password")} type="password" className="input" />
                  {errors.password && <p className="text-xs text-red-500 mt-1">{errors.password.message}</p>}
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Tipo</label>
                  <select {...register("tipo")} className="input">
                    <option value="morador">Morador</option>
                    <option value="sindico">Síndico</option>
                    <option value="porteiro">Porteiro</option>
                  </select>
                </div>
                <div className="col-span-2">
                  <label className="block text-sm font-medium text-gray-700 mb-1">ID da Unidade</label>
                  <input {...register("unidade_id")} className="input" placeholder="UUID da unidade" />
                  {errors.unidade_id && <p className="text-xs text-red-500 mt-1">{errors.unidade_id.message}</p>}
                </div>
              </div>

              <div className="flex gap-3 pt-2">
                <button type="button" onClick={() => setShowForm(false)} className="btn-secondary flex-1">
                  Cancelar
                </button>
                <button type="submit" disabled={isPending} className="btn-primary flex-1 flex items-center justify-center gap-2">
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
