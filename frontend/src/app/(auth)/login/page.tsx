"use client";

import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useAuth } from "@/hooks/useAuth";
import {
  Building2,
  Loader2,
  Eye,
  EyeOff,
  AlertCircle,
  QrCode,
  Users,
  Car,
  BarChart2,
  CheckCircle2,
} from "lucide-react";

// ─── Schema de validação ───────────────────────────────────────────────────────
const loginSchema = z.object({
  email: z
    .string()
    .min(1, "E-mail é obrigatório")
    .email("Formato de e-mail inválido"),
  password: z
    .string()
    .min(1, "Senha é obrigatória")
    .min(6, "Mínimo 6 caracteres"),
});

type LoginForm = z.infer<typeof loginSchema>;

// ─── Features do painel esquerdo ──────────────────────────────────────────────
const features = [
  { icon: QrCode,    label: "Controle de acesso por QR Code" },
  { icon: Users,     label: "Moradores e visitantes" },
  { icon: Car,       label: "Veículos e TAG RFID" },
  { icon: BarChart2, label: "Log de acessos em tempo real" },
];

// ─── Componente de campo com feedback visual ───────────────────────────────────
interface FieldProps {
  label: string;
  hint?: string;
  error?: string;
  isValid?: boolean;
  children: React.ReactNode;
  rightLabel?: React.ReactNode;
}

function Field({ label, hint, error, isValid, children, rightLabel }: FieldProps) {
  return (
    <div className="flex flex-col gap-1">
      <div className="flex items-center justify-between">
        <label className="text-[10px] font-bold tracking-widest text-gray-400 uppercase">
          {label}
        </label>
        {rightLabel}
      </div>

      {children}

      <div className="min-h-[16px]">
        {error ? (
          <p className="text-[11px] text-red-500 flex items-center gap-1 animate-in fade-in slide-in-from-top-1 duration-200">
            <AlertCircle className="w-3 h-3 flex-shrink-0" />
            {error}
          </p>
        ) : isValid && hint ? (
          <p className="text-[11px] text-emerald-500 flex items-center gap-1 animate-in fade-in duration-200">
            <CheckCircle2 className="w-3 h-3 flex-shrink-0" />
            {hint}
          </p>
        ) : null}
      </div>
    </div>
  );
}

// ─── Página principal ──────────────────────────────────────────────────────────
export default function LoginPage() {
  const { login, isLoading } = useAuth();
  const [showPassword, setShowPassword] = useState(false);
  const [loginError, setLoginError] = useState<string | null>(null);
  const [loginSuccess, setLoginSuccess] = useState(false);

  const {
    register,
    handleSubmit,
    watch,
    formState: { errors, touchedFields, dirtyFields },
  } = useForm<LoginForm>({
    resolver: zodResolver(loginSchema),
    mode: "onChange",
  });

  const emailValue    = watch("email");
  const passwordValue = watch("password");

  const isEmailValid    = !errors.email && dirtyFields.email && emailValue?.length > 0;
  const isPasswordValid = !errors.password && dirtyFields.password && passwordValue?.length >= 6;

  const onSubmit = async (data: LoginForm) => {
    setLoginError(null);
    try {
      await login(data.email, data.password);
      setLoginSuccess(true);
    } catch (err: any) {
      const message =
        err?.response?.data?.detail ?? "E-mail ou senha incorretos. Tente novamente.";
      setLoginError(message);
    }
  };

  return (
    // h-screen + overflow-hidden garante que o split ocupa exatamente a tela
    // Sem classes dark: aqui — o fundo branco é fixo independente do tema do SO
    <div className="h-screen flex overflow-hidden">

      {/* ── Painel esquerdo — largura fixa, apenas desktop ── */}
      <aside
        className="hidden lg:flex w-[420px] xl:w-[460px] flex-shrink-0 flex-col justify-between px-10 py-10"
        style={{ backgroundColor: "#0d0f1e" }}
      >
        {/* Logo */}
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 bg-indigo-600 rounded-lg flex items-center justify-center flex-shrink-0">
            <Building2 className="w-4 h-4 text-white" />
          </div>
          <div>
            <p className="text-white text-sm font-semibold leading-none">
              Condomínio Digital
            </p>
            <p className="text-xs mt-0.5" style={{ color: "#6b7280" }}>
              Sistema de gestão
            </p>
          </div>
        </div>

        {/* Headline + features — centralizados verticalmente */}
        <div>
          <h1 className="text-white text-[26px] font-semibold leading-tight mb-2">
            Gestão condominial<br />
            <span className="text-indigo-400">simples e segura.</span>
          </h1>
          <p className="text-sm leading-relaxed mb-8" style={{ color: "#6b7280" }}>
            Controle acessos, moradores e finanças<br />em um único lugar.
          </p>

          <ul className="flex flex-col gap-3">
            {features.map(({ icon: Icon, label }) => (
              <li key={label} className="flex items-center gap-3">
                <div
                  className="w-7 h-7 rounded-lg flex items-center justify-center flex-shrink-0"
                  style={{
                    backgroundColor: "rgba(79,70,229,0.1)",
                    border: "1px solid rgba(99,102,241,0.2)",
                  }}
                >
                  <Icon className="w-3.5 h-3.5 text-indigo-400" />
                </div>
                <span className="text-sm" style={{ color: "#9ca3af" }}>
                  {label}
                </span>
              </li>
            ))}
          </ul>
        </div>

        <p className="text-xs" style={{ color: "#374151" }}>
          v1.0 MVP — Acesso restrito
        </p>
      </aside>

      {/* ── Painel direito — fundo cinza claro FIXO (sem dark mode) ── */}
      <main
        className="flex-1 flex items-center justify-center px-6 py-12 overflow-y-auto"
        style={{ backgroundColor: "#f9fafb" }}
      >
        <div className="w-full max-w-[360px]">

          {/* Logo no mobile (substitui o painel esquerdo) */}
          <div className="flex items-center gap-3 mb-8 lg:hidden">
            <div className="w-9 h-9 bg-indigo-600 rounded-xl flex items-center justify-center">
              <Building2 className="w-4 h-4 text-white" />
            </div>
            <div>
              <p className="text-gray-900 text-sm font-semibold">Condomínio Digital</p>
              <p className="text-gray-400 text-xs">Sistema de gestão</p>
            </div>
          </div>

          {/* Card branco que envolve o formulário */}
          <div
            className="rounded-2xl p-8"
            style={{
              backgroundColor: "#ffffff",
              border: "1px solid #e5e7eb",
              boxShadow: "0 1px 3px rgba(0,0,0,0.06)",
            }}
          >
            {/* Cabeçalho */}
            <div className="mb-6">
              <h2 className="text-xl font-semibold text-gray-900 mb-1">
                Bem-vindo de volta
              </h2>
              <p className="text-sm text-gray-400">
                Acesse o painel do seu condomínio
              </p>
            </div>

            {/* Erro global de login */}
            {loginError && (
              <div
                role="alert"
                className="flex items-start gap-2.5 rounded-lg px-3.5 py-3 mb-5 animate-in fade-in slide-in-from-top-2 duration-200"
                style={{
                  backgroundColor: "#fef2f2",
                  border: "1px solid #fecaca",
                }}
              >
                <AlertCircle className="w-4 h-4 text-red-500 flex-shrink-0 mt-px" />
                <p className="text-sm text-red-600">{loginError}</p>
              </div>
            )}

            {/* Sucesso */}
            {loginSuccess && (
              <div
                role="status"
                className="flex items-center gap-2.5 rounded-lg px-3.5 py-3 mb-5 animate-in fade-in slide-in-from-top-2 duration-200"
                style={{
                  backgroundColor: "#f0fdf4",
                  border: "1px solid #bbf7d0",
                }}
              >
                <CheckCircle2 className="w-4 h-4 text-emerald-500 flex-shrink-0" />
                <p className="text-sm text-emerald-600">
                  Acesso autorizado! Redirecionando...
                </p>
              </div>
            )}

            <form onSubmit={handleSubmit(onSubmit)} noValidate className="flex flex-col gap-4">

              {/* E-mail */}
              <Field
                label="E-mail"
                error={touchedFields.email ? errors.email?.message : undefined}
                isValid={isEmailValid}
                hint="E-mail válido"
              >
                <input
                  {...register("email")}
                  type="email"
                  placeholder="seu@email.com"
                  autoComplete="email"
                  disabled={isLoading || loginSuccess}
                  className="w-full h-10 rounded-lg px-3 text-sm outline-none transition-all duration-150 disabled:opacity-50 disabled:cursor-not-allowed text-gray-900 placeholder:text-gray-300"
                  style={{
                    backgroundColor: "#ffffff",
                    border: `1px solid ${
                      touchedFields.email && errors.email
                        ? "#f87171"
                        : isEmailValid
                        ? "#34d399"
                        : "#e5e7eb"
                    }`,
                    boxShadow:
                      touchedFields.email && errors.email
                        ? "0 0 0 3px rgba(248,113,113,0.12)"
                        : isEmailValid
                        ? "0 0 0 3px rgba(52,211,153,0.12)"
                        : "none",
                  }}
                />
              </Field>

              {/* Senha */}
              <Field
                label="Senha"
                error={touchedFields.password ? errors.password?.message : undefined}
                isValid={isPasswordValid}
                hint="Senha OK"
                rightLabel={
                  <button
                    type="button"
                    onClick={() => setLoginError(null)}
                    className="text-[11px] text-indigo-500 hover:text-indigo-600 transition-colors"
                  >
                    Esqueci minha senha
                  </button>
                }
              >
                <div className="relative">
                  <input
                    {...register("password")}
                    type={showPassword ? "text" : "password"}
                    placeholder="••••••••"
                    autoComplete="current-password"
                    disabled={isLoading || loginSuccess}
                    className="w-full h-10 rounded-lg px-3 pr-10 text-sm outline-none transition-all duration-150 disabled:opacity-50 disabled:cursor-not-allowed text-gray-900 placeholder:text-gray-300"
                    style={{
                      backgroundColor: "#ffffff",
                      border: `1px solid ${
                        touchedFields.password && errors.password
                          ? "#f87171"
                          : isPasswordValid
                          ? "#34d399"
                          : "#e5e7eb"
                      }`,
                      boxShadow:
                        touchedFields.password && errors.password
                          ? "0 0 0 3px rgba(248,113,113,0.12)"
                          : isPasswordValid
                          ? "0 0 0 3px rgba(52,211,153,0.12)"
                          : "none",
                    }}
                  />
                  <button
                    type="button"
                    onClick={() => setShowPassword((v) => !v)}
                    disabled={isLoading || loginSuccess}
                    aria-label={showPassword ? "Ocultar senha" : "Mostrar senha"}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600 transition-colors disabled:opacity-50"
                  >
                    {showPassword
                      ? <EyeOff className="w-4 h-4" />
                      : <Eye className="w-4 h-4" />
                    }
                  </button>
                </div>
              </Field>

              {/* Botão submit */}
              <button
                type="submit"
                disabled={isLoading || loginSuccess}
                className="w-full h-10 rounded-lg text-sm font-medium mt-1 flex items-center justify-center gap-2 transition-all duration-150 active:scale-[.98] text-white disabled:opacity-70 disabled:cursor-not-allowed"
                style={{
                  backgroundColor: loginSuccess ? "#16a34a" : "#4f46e5",
                }}
                onMouseEnter={(e) => {
                  if (!loginSuccess)
                    (e.currentTarget as HTMLButtonElement).style.backgroundColor = "#4338ca";
                }}
                onMouseLeave={(e) => {
                  if (!loginSuccess)
                    (e.currentTarget as HTMLButtonElement).style.backgroundColor = "#4f46e5";
                }}
              >
                {isLoading ? (
                  <>
                    <Loader2 className="w-4 h-4 animate-spin" />
                    Verificando...
                  </>
                ) : loginSuccess ? (
                  <>
                    <CheckCircle2 className="w-4 h-4" />
                    Acesso autorizado
                  </>
                ) : (
                  "Entrar no sistema"
                )}
              </button>
            </form>

            {/* Divisor */}
            <div className="flex items-center gap-3 mt-6">
              <div className="flex-1 h-px" style={{ backgroundColor: "#f3f4f6" }} />
              <span className="text-[11px] text-gray-300 whitespace-nowrap">
                acesso restrito ao condomínio
              </span>
              <div className="flex-1 h-px" style={{ backgroundColor: "#f3f4f6" }} />
            </div>
          </div>

          {/* Rodapé fora do card */}
          <p className="text-center text-xs text-gray-400 mt-5">
            Problemas para acessar?{" "}
            <span className="text-indigo-500 cursor-pointer hover:underline">
              Fale com o administrador
            </span>
          </p>
        </div>
      </main>
    </div>
  );
}