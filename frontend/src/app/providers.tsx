"use client";
/**
 * TanStack Query Provider.
 *
 * O QueryClient gerencia cache, loading states e revalidação automática.
 * Configurações importantes:
 * - staleTime: por quanto tempo os dados são considerados "frescos" (sem refetch)
 * - retry: quantas vezes tenta novamente em caso de erro
 */
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { useState } from "react";

export function Providers({ children }: { children: React.ReactNode }) {
  // useState garante que o QueryClient não é recriado a cada render
  const [queryClient] = useState(
    () =>
      new QueryClient({
        defaultOptions: {
          queries: {
            staleTime: 1000 * 60,  // 1 minuto: dados são "frescos" por 1 min
            retry: 1,              // Tenta 1 vez antes de mostrar erro
          },
        },
      })
  );

  return <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>;
}
