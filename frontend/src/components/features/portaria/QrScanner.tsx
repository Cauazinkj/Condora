"use client";

import { useEffect, useRef, useState } from "react";
import { mensagemCamera, tokenDoQr } from "@/lib/qr-camera";

const ELEMENTO_ID = "qr-scanner-video";
const ESCANEANDO = 2;
const PAUSADO = 3;

type Leitor = {
  isScanning: boolean;
  getState: () => number;
  start: (
    camera: MediaTrackConstraints,
    config: { fps: number; qrbox: { width: number; height: number } },
    onScan: (texto: string) => void,
    onErro: () => void,
  ) => Promise<unknown>;
  pause: (pausarVideo?: boolean) => void;
  resume: () => void;
  stop: () => Promise<void>;
};

let fila: Promise<void> = Promise.resolve();

function emFila(acao: () => Promise<void>): Promise<void> {
  const proxima = fila.then(acao, acao);
  fila = proxima.then(
    () => undefined,
    () => undefined,
  );
  return proxima;
}

type QrScannerProps = {
  ativo?: boolean;
  onScan: (token: string) => void;
};

export function QrScanner({ ativo = true, onScan }: QrScannerProps) {
  const [aviso, setAviso] = useState<string | null>(null);
  const onScanRef = useRef(onScan);
  const ativoRef = useRef(ativo);
  const ultimoRef = useRef<string | null>(null);
  const leitorRef = useRef<Leitor | null>(null);

  onScanRef.current = onScan;
  ativoRef.current = ativo;

  useEffect(() => {
    let vivo = true;

    emFila(async () => {
      const { Html5Qrcode } = await import("html5-qrcode");
      if (!vivo) return;
      const leitor = new Html5Qrcode(ELEMENTO_ID, { verbose: false }) as Leitor;
      leitorRef.current = leitor;
      try {
        await leitor.start(
          { facingMode: "environment" },
          { fps: 8, qrbox: { width: 220, height: 220 } },
          (texto) => {
            if (!ativoRef.current) return;
            const token = tokenDoQr(texto);
            if (!token || token === ultimoRef.current) return;
            ultimoRef.current = token;
            onScanRef.current(token);
          },
          () => undefined,
        );
        if (!vivo) {
          if (leitor.isScanning) await leitor.stop();
          return;
        }
        if (!ativoRef.current && leitor.getState() === ESCANEANDO) leitor.pause(true);
      } catch (erro) {
        if (vivo) setAviso(mensagemCamera(erro));
      }
    });

    return () => {
      vivo = false;
      const leitor = leitorRef.current;
      leitorRef.current = null;
      emFila(async () => {
        if (leitor?.isScanning) await leitor.stop();
      });
    };
  }, []);

  useEffect(() => {
    const leitor = leitorRef.current;
    if (!leitor || aviso) return;
    try {
      const estado = leitor.getState();
      if (ativo && estado === PAUSADO) leitor.resume();
      if (!ativo && estado === ESCANEANDO) leitor.pause(true);
    } catch {
      // A câmera ainda está abrindo.
    }
  }, [ativo, aviso]);

  return (
    <div className="space-y-2">
      <div className={`overflow-hidden rounded-xl bg-gray-900 ${aviso ? "hidden" : ""}`}>
        <div id={ELEMENTO_ID} />
      </div>
      {aviso && (
        <p className="text-sm text-amber-800 bg-amber-50 border border-amber-200 rounded-lg px-3 py-2">
          {aviso}
        </p>
      )}
    </div>
  );
}
