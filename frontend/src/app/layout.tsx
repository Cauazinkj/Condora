import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import { Providers } from "./providers";
import { Toaster } from "sonner";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "Condomínio Digital - MVP",
  description: "Sistema de Gestão Condominial",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="pt-BR" suppressHydrationWarning>
      <body className={inter.className}>
        <Providers>
          {children}
          {/* Toaster: notificações globais de sucesso/erro */}
          <Toaster position="top-right" richColors />
        </Providers>
      </body>
    </html>
  );
}
