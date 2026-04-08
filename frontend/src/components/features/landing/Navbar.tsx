"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { Building2 } from "lucide-react";

export function Navbar() {
  const [scrolled, setScrolled] = useState(false);

  // Adiciona sombra na navbar ao rolar — melhora UX
  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 10);
    window.addEventListener("scroll", onScroll);
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  const scrollTo = (id: string) => {
    document.getElementById(id)?.scrollIntoView({ behavior: "smooth" });
  };

  return (
    <header
      className={`sticky top-0 z-50 bg-white transition-shadow ${
        scrolled ? "shadow-sm" : "border-b border-gray-100"
      }`}
    >
      <nav className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
        {/* Logo */}
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 bg-[#0D1F5C] rounded-lg flex items-center justify-center">
            <Building2 className="w-4 h-4 text-blue-200" />
          </div>
          <span className="text-[#0D1F5C] font-semibold text-base tracking-tight">
            condora
          </span>
        </div>

        {/* Links âncora */}
        <ul className="hidden md:flex items-center gap-8 list-none">
          {[
            { label: "Funcionalidades", id: "features" },
            { label: "Sobre",           id: "sobre"    },
            { label: "Contato",         id: "contato"  },
          ].map(({ label, id }) => (
            <li key={id}>
              <button
                onClick={() => scrollTo(id)}
                className="text-sm text-gray-500 hover:text-gray-900 transition-colors bg-transparent border-none cursor-pointer"
              >
                {label}
              </button>
            </li>
          ))}
        </ul>

        {/* CTA */}
        <Link
          href="/login"
          className="bg-[#0D1F5C] text-blue-100 text-sm font-medium px-5 py-2 rounded-lg hover:bg-[#1B3A8C] transition-colors"
        >
          Entrar
        </Link>
      </nav>
    </header>
  );
}