import api from "@/lib/api";
import type { Visitor, VisitorCreate, QRAccessCreate, QRAccessResponse } from "@/types";

export const visitorsService = {
  list: async (): Promise<Visitor[]> => {
    const { data } = await api.get<Visitor[]>("/visitantes");
    return data;
  },

  create: async (payload: VisitorCreate): Promise<Visitor> => {
    const { data } = await api.post<Visitor>("/visitantes", payload);
    return data;
  },

  generateQRCode: async (visitorId: string, payload: QRAccessCreate): Promise<QRAccessResponse> => {
    const { data } = await api.post<QRAccessResponse>(`/visitantes/${visitorId}/qrcode`, payload);
    return data;
  },

  validateQR: async (code: string): Promise<{ valid: boolean; reason?: string }> => {
    const { data } = await api.post("/visitantes/validar-qr", { codigo: code });
    return data;
  },
};