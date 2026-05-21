"use client";

import { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { homeForTipo } from "@/lib/auth-routes";
import { authService } from "@/services";
import type { MoradorMe, UserTipo } from "@/types/auth.types";

export function useAuth() {
  const router = useRouter();
  const [isLoading, setIsLoading] = useState(false);
  const [user, setUser] = useState<MoradorMe | null>(null);
  const [isChecking, setIsChecking] = useState(true);

  const loadUser = useCallback(async () => {
    try {
      const me = await authService.me();
      setUser(me);
      return me;
    } catch {
      setUser(null);
      return null;
    }
  }, []);

  useEffect(() => {
    loadUser().finally(() => setIsChecking(false));
  }, [loadUser]);

  const login = async (email: string, password: string) => {
    setIsLoading(true);
    try {
      const { tipo } = await authService.login(email, password);
      await loadUser();
      router.push(homeForTipo(tipo as UserTipo));
    } finally {
      setIsLoading(false);
    }
  };

  const logout = async () => {
    try {
      await authService.logout();
    } finally {
      setUser(null);
      router.push("/login");
    }
  };

  return {
    login,
    logout,
    loadUser,
    user,
    isLoading,
    isChecking,
    isAuthenticated: !!user,
  };
}
