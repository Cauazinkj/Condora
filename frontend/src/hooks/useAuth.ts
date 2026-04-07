"use client";
/**
 * Hook de autenticação — gerencia login, logout e estado do usuário.
 *
 * Por que usar um hook customizado?
 * - Centraliza a lógica de auth que múltiplos componentes precisam
 * - Evita prop drilling (passar props por vários níveis de componentes)
 * - Fácil de testar e substituir depois por um Context mais robusto
 */
import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { authService } from "@/services";

export function useAuth() {
  const router = useRouter();
  const [isLoading, setIsLoading] = useState(false);
  const [isAuthenticated, setIsAuthenticated] = useState(false);

  useEffect(() => {
    // Verifica se há token salvo ao montar o componente
    const token = localStorage.getItem("access_token");
    setIsAuthenticated(!!token);
  }, []);

const login = async (email: string, password: string) => {
  setIsLoading(true);
  try {
    const tokens = await authService.login(email, password);

    // Salva no localStorage (para o cliente) e cookie (para o middleware)
    localStorage.setItem("access_token", tokens.access_token);
    localStorage.setItem("refresh_token", tokens.refresh_token);
    document.cookie = `access_token=${tokens.access_token}; path=/; samesite=strict`;

    setIsAuthenticated(true);
    router.push("/overview");
  } finally {
    setIsLoading(false);
  }
};

const logout = () => {
  localStorage.removeItem("access_token");
  localStorage.removeItem("refresh_token");
  // Remove o cookie também
  document.cookie = "access_token=; path=/; max-age=0";
  setIsAuthenticated(false);
  router.push("/login");
};

  return { login, logout, isLoading, isAuthenticated };
}
